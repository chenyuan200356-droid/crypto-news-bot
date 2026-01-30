"""
关键词过滤模块
基于白名单和黑名单进行快速预筛选
"""

import logging
from typing import Dict, List
import re

logger = logging.getLogger(__name__)


class KeywordFilter:
    """关键词过滤器"""
    
    def __init__(self, config: Dict):
        self.whitelist = self._flatten_keywords(config['keywords']['whitelist'])
        self.blacklist = config['keywords']['blacklist']
        logger.info(f"关键词过滤器初始化: 白名单{len(self.whitelist)}个, 黑名单{len(self.blacklist)}个")
    
    def _flatten_keywords(self, keyword_dict: Dict) -> List[str]:
        """展平关键词字典为列表"""
        keywords = []
        for category, words in keyword_dict.items():
            keywords.extend(words)
        return keywords
    
    def should_process(self, news_item: Dict) -> bool:
        """
        判断新闻是否应该处理
        返回: True = 通过筛选, False = 丢弃
        """
        text = f"{news_item.get('title', '')} {news_item.get('content', '')}"
        
        # Tier 1 来源跳过部分关键词限制
        if news_item.get('source_tier') == 'tier1':
            # 只检查黑名单
            if self._contains_blacklist(text):
                logger.debug(f"✗ Tier1黑名单拦截: {news_item['title'][:50]}")
                return False
            return True
        
        # 其他tier需要同时满足白名单和不在黑名单
        has_whitelist = self._contains_whitelist(text)
        has_blacklist = self._contains_blacklist(text)
        
        if not has_whitelist:
            logger.debug(f"✗ 白名单未匹配: {news_item['title'][:50]}")
            return False
        
        if has_blacklist:
            logger.debug(f"✗ 黑名单拦截: {news_item['title'][:50]}")
            return False
        
        logger.debug(f"✓ 通过筛选: {news_item['title'][:50]}")
        return True
    
    def _contains_whitelist(self, text: str) -> bool:
        """检查文本是否包含白名单关键词"""
        text_lower = text.lower()
        for keyword in self.whitelist:
            if keyword.lower() in text_lower:
                return True
        return False
    
    def _contains_blacklist(self, text: str) -> bool:
        """检查文本是否包含黑名单关键词"""
        text_lower = text.lower()
        for keyword in self.blacklist:
            if keyword.lower() in text_lower:
                return True
        return False
    
    def get_matched_categories(self, news_item: Dict) -> List[str]:
        """获取匹配的关键词类别（用于后续标签生成）"""
        text = f"{news_item.get('title', '')} {news_item.get('content', '')}"
        text_lower = text.lower()
        
        matched = set()
        
        # 加密货币
        crypto_keywords = ["btc", "bitcoin", "eth", "ethereum", "solana", "sol", "代币化", "tokenization"]
        if any(kw in text_lower for kw in crypto_keywords):
            matched.add("Crypto")
        
        # RWA
        rwa_keywords = ["rwa", "real world asset", "黄金", "gold", "xau", "国债", "treasuries"]
        if any(kw in text_lower for kw in rwa_keywords):
            matched.add("RWA")
        
        # 监管
        regulation_keywords = ["sec", "cftc", "监管", "regulation", "gensler", "etf", "批准", "approval"]
        if any(kw in text_lower for kw in regulation_keywords):
            matched.add("Policy")
        
        # 宏观经济
        macro_keywords = ["fed", "美联储", "利率", "interest rate", "通胀", "inflation", "powell", "yellen"]
        if any(kw in text_lower for kw in macro_keywords):
            matched.add("Macro")
        
        # Binance相关
        binance_keywords = ["binance", "币安", "bnb", "cz"]
        if any(kw in text_lower for kw in binance_keywords):
            matched.add("Binance")
        
        return list(matched)
