"""
Telegram Bot推送模块
负责格式化消息并推送到Telegram频道
"""

from telegram import Bot
from telegram.constants import ParseMode
import asyncio
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class TelegramPublisher:
    """Telegram发布器"""
    
    def __init__(self, token: str, chat_id: str):
        self.bot = Bot(token=token)
        self.chat_id = chat_id
        logger.info(f"Telegram发布器初始化: {chat_id}")
    
    def format_message(self, processed_item: Dict) -> str:
        """
        格式化消息
        格式: [Emoji]快讯名称 [中文表达：主体+动作+细节] [EnglishVersion] #Tag1 #Tag2
        """
        
        # 获取数据
        structured = processed_item.get('structured_data', {})
        brief_cn = processed_item.get('brief_cn', '')
        brief_en = processed_item.get('brief_en', '')
        tag = structured.get('tag', 'Crypto')
        
        # 选择emoji
        emoji = self._get_emoji(tag)
        
        # 生成标签
        tags = self._generate_tags(structured, tag)
        
        # 组装消息
        message = f"{emoji} <b>{brief_cn}</b>\n\n"
        message += f"<i>{brief_en}</i>\n\n"
        message += f"{tags}"
        
        # 添加来源链接（如果有）
        original_news = processed_item.get('original_news', {})
        url = original_news.get('url', '')
        if url:
            message += f"\n🔗 <a href='{url}'>来源</a>"
        
        return message
    
    @staticmethod
    def _get_emoji(tag: str) -> str:
        """根据标签选择emoji"""
        emoji_map = {
            'RWA': '🏦',
            'Policy': '⚖️',
            'Binance': '🔶',
            'Macro': '📊',
            'Crypto': '🚨'
        }
        
        # 支持多标签，取第一个
        tags = tag.split('/')
        return emoji_map.get(tags[0], '🚨')
    
    @staticmethod
    def _generate_tags(structured: Dict, tag: str) -> str:
        """生成标签字符串"""
        tags = []
        
        # 主标签
        for t in tag.split('/'):
            tags.append(f"#{t}")
        
        # 添加关键实体标签
        subject = structured.get('subject', '')
        obj = structured.get('object', '')
        
        # 实体标签（去除空格）
        if subject:
            entity_tag = subject.replace(' ', '')
            if len(entity_tag) < 15:  # 避免过长
                tags.append(f"#{entity_tag}")
        
        if obj and obj not in subject:
            entity_tag = obj.replace(' ', '')
            if len(entity_tag) < 15:
                tags.append(f"#{entity_tag}")
        
        return ' '.join(tags[:5])  # 最多5个标签
    
    async def send_message(self, message: str) -> bool:
        """
        发送消息到Telegram
        返回: 是否成功
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=False
            )
            logger.info("✓ Telegram发送成功")
            return True
            
        except Exception as e:
            logger.error(f"✗ Telegram发送失败: {str(e)}")
            return False
    
    async def send_batch(self, processed_items: List[Dict]) -> int:
        """
        批量发送消息
        返回: 成功发送的数量
        """
        success_count = 0
        
        for item in processed_items:
            message = self.format_message(item)
            
            success = await self.send_message(message)
            if success:
                success_count += 1
            
            # 发送间隔，避免触发限流
            await asyncio.sleep(1)
        
        logger.info(f"批量发送完成: {success_count}/{len(processed_items)} 条成功")
        return success_count
    
    async def send_daily_summary(self, count: int):
        """发送每日汇总"""
        message = f"📊 <b>今日快讯汇总</b>\n\n"
        message += f"共推送 {count} 条重要快讯\n"
        message += f"持续关注全球金融与加密动态 🌍"
        
        await self.send_message(message)
    
    async def send_error_alert(self, error_msg: str):
        """发送错误告警"""
        message = f"⚠️ <b>系统告警</b>\n\n"
        message += f"错误信息: {error_msg}\n"
        message += f"请检查日志"
        
        await self.send_message(message)


# 同步包装器（用于非异步环境）
class TelegramPublisherSync:
    """Telegram发布器（同步版本）"""
    
    def __init__(self, token: str, chat_id: str):
        self.publisher = TelegramPublisher(token, chat_id)
    
    def send_message(self, message: str) -> bool:
        """同步发送单条消息"""
        return asyncio.run(self.publisher.send_message(message))
    
    def send_batch(self, processed_items: List[Dict]) -> int:
        """同步批量发送"""
        return asyncio.run(self.publisher.send_batch(processed_items))
    
    def format_message(self, processed_item: Dict) -> str:
        """格式化消息"""
        return self.publisher.format_message(processed_item)
