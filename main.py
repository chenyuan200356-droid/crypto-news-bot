"""
主程序入口
协调各模块完成完整的新闻处理流程
"""

import yaml
import logging
import asyncio
from datetime import datetime
from pathlib import Path
import sys

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent))

from database import DatabaseManager
from fetcher import SourceFetcher
from filter import KeywordFilter
from ai_processor import AIProcessor  # 改为通用的AIProcessor
from deduplicator import Deduplicator
from telegram_publisher import TelegramPublisher

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CryptoNewsBot:
    """加密货币新闻机器人主类"""
    
    def __init__(self, config_path='config/config.yaml'):
        # 加载配置
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # 初始化各模块
        self.db = DatabaseManager(self.config['database']['path'])
        self.fetcher = SourceFetcher(self.config)
        self.filter = KeywordFilter(self.config)
        
        # 初始化AI处理器（支持OpenAI和Claude）
        ai_config = self.config.get('ai', {})
        provider = ai_config.get('provider', 'openai')  # 默认使用OpenAI
        
        if provider == 'openai':
            api_key = ai_config.get('openai_api_key') or self.config.get('openai', {}).get('api_key')
            model = ai_config.get('model', 'gpt-4o')
        else:  # claude
            api_key = self.config.get('anthropic', {}).get('api_key')
            model = self.config.get('anthropic', {}).get('model', 'claude-sonnet-4-20250514')
        
        self.ai_processor = AIProcessor(
            api_key=api_key,
            provider=provider,
            model=model
        )
        self.deduplicator = Deduplicator(self.db, self.config)
        self.telegram = TelegramPublisher(
            token=self.config['telegram']['bot_token'],
            chat_id=self.config['telegram']['chat_id']
        )
        
        logger.info("=" * 60)
        logger.info("加密货币新闻机器人初始化完成")
        logger.info("=" * 60)
    
    async def run_cycle(self, tier: str = None):
        """
        执行一次完整的处理周期
        tier: 指定处理的数据源级别（None表示全部）
        """
        cycle_start = datetime.now()
        logger.info(f"\n{'='*60}")
        logger.info(f"开始新周期: {cycle_start.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"处理层级: {tier or '全部'}")
        logger.info(f"{'='*60}\n")
        
        try:
            # ========== 步骤1: 抓取新闻 ==========
            logger.info("📥 步骤1: 抓取新闻源...")
            raw_news = self.fetcher.fetch_all(tier)
            logger.info(f"✓ 抓取完成: {len(raw_news)} 条原始新闻\n")
            
            if not raw_news:
                logger.info("没有新新闻，跳过本周期")
                return
            
            # ========== 步骤2: 关键词过滤 ==========
            logger.info("🔍 步骤2: 关键词预筛选...")
            filtered_news = [
                news for news in raw_news
                if self.filter.should_process(news)
            ]
            logger.info(f"✓ 过滤完成: {len(filtered_news)}/{len(raw_news)} 条通过\n")
            
            if not filtered_news:
                logger.info("所有新闻被过滤，跳过本周期")
                return
            
            # 保存到数据库
            for news in filtered_news:
                try:
                    news['content_hash'] = self.fetcher.generate_content_hash(
                        news['title'] + news.get('content', '')
                    )
                    self.db.add_news_item(**news)
                except Exception as e:
                    logger.debug(f"保存新闻失败（可能重复）: {str(e)}")
            
            # ========== 步骤3: AI重要性判定与结构化 ==========
            logger.info("🤖 步骤3: AI处理（重要性判定 + 结构化 + 生成快讯）...")
            processed_items = self.ai_processor.batch_process(
                filtered_news,
                max_items=min(len(filtered_news), 15)  # 限制每次最多处理15条
            )
            logger.info(f"✓ AI处理完成: {len(processed_items)} 条重要新闻\n")
            
            if not processed_items:
                logger.info("AI判定所有新闻不重要，跳过本周期")
                return
            
            # ========== 步骤4: 去重 ==========
            logger.info("🔄 步骤4: 去重检查...")
            unique_items = self.deduplicator.filter_duplicates(processed_items)
            logger.info(f"✓ 去重完成: {len(unique_items)} 条唯一新闻\n")
            
            if not unique_items:
                logger.info("所有新闻已重复，跳过本周期")
                return
            
            # ========== 步骤5: 推送到Telegram ==========
            logger.info("📤 步骤5: 推送到Telegram...")
            success_count = await self.telegram.send_batch(unique_items)
            
            # 更新数据库
            for item in unique_items:
                news_url = item.get('original_news', {}).get('url', '')
                # 标记为已发送
                self.deduplicator.mark_as_sent(item)
            
            logger.info(f"✓ 推送完成: {success_count} 条成功发送\n")
            
            # ========== 周期结束 ==========
            cycle_end = datetime.now()
            duration = (cycle_end - cycle_start).total_seconds()
            
            logger.info(f"{'='*60}")
            logger.info(f"周期完成: 耗时 {duration:.1f} 秒")
            logger.info(f"原始新闻: {len(raw_news)} → 过滤后: {len(filtered_news)} → "
                       f"重要: {len(processed_items)} → 唯一: {len(unique_items)} → "
                       f"已发送: {success_count}")
            logger.info(f"{'='*60}\n")
            
        except Exception as e:
            logger.error(f"周期执行异常: {str(e)}", exc_info=True)
            await self.telegram.send_error_alert(f"执行异常: {str(e)}")
    
    async def run_scheduled(self):
        """定时运行（主循环）"""
        logger.info("启动定时任务...")
        logger.info(f"默认间隔: {self.config['scheduler']['default_interval']} 分钟")
        logger.info(f"Tier1间隔: {self.config['scheduler']['tier1_interval']} 分钟\n")
        
        cycle_count = 0
        
        while True:
            try:
                cycle_count += 1
                
                # Tier1高频监控
                if cycle_count % 3 == 1:  # 每3次执行一次Tier1
                    await self.run_cycle(tier='tier1')
                    await asyncio.sleep(
                        self.config['scheduler']['tier1_interval'] * 60
                    )
                else:
                    # 全量扫描
                    await self.run_cycle()
                    await asyncio.sleep(
                        self.config['scheduler']['default_interval'] * 60
                    )
                
            except KeyboardInterrupt:
                logger.info("收到停止信号，正在退出...")
                break
            except Exception as e:
                logger.error(f"主循环异常: {str(e)}", exc_info=True)
                await asyncio.sleep(60)  # 出错后等待1分钟再继续
    
    async def run_once(self):
        """运行一次（测试用）"""
        await self.run_cycle()


async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='加密货币新闻机器人')
    parser.add_argument('--once', action='store_true', help='只运行一次（测试模式）')
    parser.add_argument('--tier', type=str, choices=['tier1', 'tier2', 'tier3'], 
                       help='指定处理的数据源级别')
    parser.add_argument('--config', type=str, default='config/config.yaml',
                       help='配置文件路径')
    
    args = parser.parse_args()
    
    # 创建机器人实例
    bot = CryptoNewsBot(config_path=args.config)
    
    if args.once:
        # 测试模式：只运行一次
        logger.info("🧪 测试模式：运行一次")
        await bot.run_cycle(tier=args.tier)
    else:
        # 生产模式：持续运行
        logger.info("🚀 生产模式：持续运行")
        await bot.run_scheduled()


if __name__ == '__main__':
    # 创建必要的目录
    Path('data').mkdir(exist_ok=True)
    Path('logs').mkdir(exist_ok=True)
    
    # 运行
    asyncio.run(main())
