"""
去重模块
实现逻辑去重和语义去重
"""

import logging
from typing import List, Dict
from datetime import datetime, timedelta
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class Deduplicator:
    """去重器"""
    
    def __init__(self, db_manager, config: Dict):
        self.db = db_manager
        self.time_window = config['deduplication']['time_window']
        self.similarity_threshold = config['deduplication']['similarity_threshold']
        
        # 加载语义模型（可选，用于语义去重）
        try:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            self.enable_semantic = True
            logger.info("语义去重模型加载成功")
        except Exception as e:
            logger.warning(f"语义去重模型加载失败: {str(e)}, 将仅使用逻辑去重")
            self.enable_semantic = False
            self.model = None
    
    def is_duplicate(self, processed_item: Dict) -> tuple[bool, str]:
        """
        检查是否重复
        返回: (是否重复, 重复原因)
        """
        
        # 1. 逻辑去重（基于 subject + action + object）
        logic_signature = processed_item.get('logic_signature', '')
        
        if self.db.check_duplicate(logic_signature, self.time_window):
            return True, "逻辑重复"
        
        # 2. 语义去重（可选）
        if self.enable_semantic:
            brief_cn = processed_item.get('brief_cn', '')
            if self._is_semantically_duplicate(brief_cn):
                return True, "语义重复"
        
        return False, ""
    
    def _is_semantically_duplicate(self, text: str) -> bool:
        """
        语义去重
        与最近1小时的快讯进行相似度对比
        """
        if not text or not self.model:
            return False
        
        try:
            # 获取最近1小时的已发送快讯
            recent_briefs = self._get_recent_briefs()
            
            if not recent_briefs:
                return False
            
            # 计算当前文本的向量
            current_embedding = self.model.encode([text])
            
            # 计算与历史快讯的相似度
            for brief in recent_briefs:
                if not brief:
                    continue
                
                brief_embedding = self.model.encode([brief])
                similarity = cosine_similarity(current_embedding, brief_embedding)[0][0]
                
                if similarity > self.similarity_threshold:
                    logger.debug(f"语义相似度 {similarity:.3f} > {self.similarity_threshold}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"语义去重失败: {str(e)}")
            return False
    
    def _get_recent_briefs(self) -> List[str]:
        """获取最近的快讯文本（用于语义对比）"""
        session = self.db.get_session()
        try:
            cutoff_time = datetime.utcnow() - timedelta(seconds=self.time_window)
            
            from database import NewsItem
            recent_news = session.query(NewsItem).filter(
                NewsItem.sent_to_telegram == True,
                NewsItem.fetched_time >= cutoff_time
            ).all()
            
            return [n.generated_brief_cn for n in recent_news if n.generated_brief_cn]
            
        finally:
            session.close()
    
    def mark_as_sent(self, processed_item: Dict):
        """标记为已发送，更新去重记录"""
        logic_signature = processed_item.get('logic_signature', '')
        url = processed_item.get('original_news', {}).get('url', '')
        
        if logic_signature:
            self.db.update_duplication_record(logic_signature, url)
    
    def filter_duplicates(self, processed_items: List[Dict]) -> List[Dict]:
        """
        批量过滤重复项
        返回: 去重后的列表
        """
        unique_items = []
        
        for item in processed_items:
            is_dup, reason = self.is_duplicate(item)
            
            if is_dup:
                logger.debug(f"✗ 去重: {item.get('brief_cn', '')[:50]} - {reason}")
                continue
            
            unique_items.append(item)
            logger.debug(f"✓ 唯一: {item.get('brief_cn', '')[:50]}")
        
        logger.info(f"去重完成: {len(unique_items)}/{len(processed_items)} 条唯一")
        return unique_items
