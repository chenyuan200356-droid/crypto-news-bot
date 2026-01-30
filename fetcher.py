"""
新闻源爬取模块
支持RSS、网页爬取、Twitter API等多种数据源
"""

import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import hashlib
import logging
from typing import List, Dict, Optional
import re

logger = logging.getLogger(__name__)


class SourceFetcher:
    """统一的数据源获取器"""
    
    def __init__(self, config):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_all(self, tier: str = None) -> List[Dict]:
        """获取所有或指定tier的新闻"""
        all_news = []
        
        sources_config = self.config['sources']
        tiers_to_fetch = [tier] if tier else ['tier1', 'tier2', 'tier3']
        
        for tier_name in tiers_to_fetch:
            if tier_name not in sources_config:
                continue
                
            sources = sources_config[tier_name]
            for source in sources:
                try:
                    news_items = self._fetch_source(source, tier_name)
                    all_news.extend(news_items)
                    logger.info(f"✓ 获取 {source['name']}: {len(news_items)} 条")
                except Exception as e:
                    logger.error(f"✗ 获取 {source['name']} 失败: {str(e)}")
        
        return all_news
    
    def _fetch_source(self, source: Dict, tier: str) -> List[Dict]:
        """根据类型获取单个数据源"""
        source_type = source.get('type', 'rss')
        
        if source_type == 'rss':
            return self._fetch_rss(source, tier)
        elif source_type == 'web':
            return self._fetch_web(source, tier)
        elif source_type == 'twitter':
            return self._fetch_twitter(source, tier)
        elif source_type == 'api':
            return self._fetch_api(source, tier)
        else:
            logger.warning(f"未知的源类型: {source_type}")
            return []
    
    def _fetch_rss(self, source: Dict, tier: str) -> List[Dict]:
        """获取RSS源"""
        feed = feedparser.parse(source['url'])
        news_items = []
        
        # 只取最近1小时的新闻
        cutoff_time = datetime.now() - timedelta(hours=1)
        
        for entry in feed.entries[:20]:  # 限制每个源最多取20条
            try:
                # 解析发布时间
                if hasattr(entry, 'published_parsed'):
                    pub_time = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, 'updated_parsed'):
                    pub_time = datetime(*entry.updated_parsed[:6])
                else:
                    pub_time = datetime.now()
                
                # 只取新闻
                if pub_time < cutoff_time:
                    continue
                
                # 提取内容
                content = entry.get('summary', '') or entry.get('description', '')
                content = self._clean_html(content)
                
                news_items.append({
                    'source_name': source['name'],
                    'source_tier': tier,
                    'title': entry.title,
                    'content': content,
                    'url': entry.link,
                    'published_time': pub_time,
                    'priority': source.get('priority', 5)
                })
            except Exception as e:
                logger.error(f"解析RSS条目失败: {str(e)}")
                continue
        
        return news_items
    
    def _fetch_web(self, source: Dict, tier: str) -> List[Dict]:
        """爬取网页内容（如Binance公告页）"""
        news_items = []
        
        try:
            response = self.session.get(source['url'], timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Binance公告页面特殊处理
            if 'binance.com' in source['url']:
                news_items = self._parse_binance_announcements(soup, source, tier)
            # 可以添加更多网站的解析逻辑
            
        except Exception as e:
            logger.error(f"爬取网页失败 {source['url']}: {str(e)}")
        
        return news_items
    
    def _parse_binance_announcements(self, soup, source: Dict, tier: str) -> List[Dict]:
        """解析Binance公告页面"""
        news_items = []
        
        # 这里需要根据实际页面结构调整选择器
        # 示例选择器（需要根据实际情况修改）
        articles = soup.find_all('div', class_='announcement-item', limit=10)
        
        for article in articles:
            try:
                title_elem = article.find('h3') or article.find('a')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                link = title_elem.get('href', '')
                if link and not link.startswith('http'):
                    link = 'https://www.binance.com' + link
                
                # 提取时间（需根据实际结构调整）
                time_elem = article.find('span', class_='time')
                pub_time = datetime.now()  # 默认当前时间
                
                news_items.append({
                    'source_name': source['name'],
                    'source_tier': tier,
                    'title': title,
                    'content': '',
                    'url': link,
                    'published_time': pub_time,
                    'priority': source.get('priority', 1)
                })
            except Exception as e:
                logger.error(f"解析Binance条目失败: {str(e)}")
                continue
        
        return news_items
    
    def _fetch_twitter(self, source: Dict, tier: str) -> List[Dict]:
        """
        获取Twitter内容
        注意: 需要Twitter API密钥，这里提供框架
        实际使用需要申请Twitter Developer账号
        """
        # TODO: 实现Twitter API集成
        # 需要使用tweepy库和Twitter API v2
        logger.warning(f"Twitter源 {source['name']} 需要配置API密钥")
        return []
    
    def _fetch_api(self, source: Dict, tier: str) -> List[Dict]:
        """获取API数据（如DeFiLlama, CoinMarketCap）"""
        news_items = []
        
        try:
            headers = {}
            if 'api_key' in source:
                headers['X-CMC_PRO_API_KEY'] = source['api_key']
            
            response = self.session.get(source['url'], headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # 根据不同API解析数据
            if 'defillama' in source['url'].lower():
                news_items = self._parse_defillama_data(data, source, tier)
            elif 'coinmarketcap' in source['url'].lower():
                news_items = self._parse_cmc_data(data, source, tier)
            
        except Exception as e:
            logger.error(f"获取API数据失败 {source['url']}: {str(e)}")
        
        return news_items
    
    def _parse_defillama_data(self, data: Dict, source: Dict, tier: str) -> List[Dict]:
        """解析DeFiLlama数据，检测TVL异动"""
        news_items = []
        
        # 检测TVL大幅变化（示例逻辑）
        for protocol in data[:10]:  # 只检查前10个协议
            tvl_change = protocol.get('change_1d', 0)
            if abs(tvl_change) > 15:  # TVL变化超过15%
                news_items.append({
                    'source_name': source['name'],
                    'source_tier': tier,
                    'title': f"{protocol['name']} TVL异动 {tvl_change:+.1f}%",
                    'content': f"TVL: ${protocol.get('tvl', 0):,.0f}",
                    'url': f"https://defillama.com/protocol/{protocol.get('slug', '')}",
                    'published_time': datetime.now(),
                    'priority': 3
                })
        
        return news_items
    
    def _parse_cmc_data(self, data: Dict, source: Dict, tier: str) -> List[Dict]:
        """解析CoinMarketCap数据，检测价格异动"""
        news_items = []
        
        # 检测价格大幅变化
        for coin in data.get('data', [])[:20]:
            change_24h = coin.get('quote', {}).get('USD', {}).get('percent_change_24h', 0)
            if abs(change_24h) > 10:  # 24小时涨跌超过10%
                news_items.append({
                    'source_name': source['name'],
                    'source_tier': tier,
                    'title': f"{coin['name']} ({coin['symbol']}) 24h {change_24h:+.1f}%",
                    'content': f"价格: ${coin.get('quote', {}).get('USD', {}).get('price', 0):.2f}",
                    'url': f"https://coinmarketcap.com/currencies/{coin.get('slug', '')}",
                    'published_time': datetime.now(),
                    'priority': 4
                })
        
        return news_items
    
    @staticmethod
    def _clean_html(text: str) -> str:
        """清理HTML标签"""
        if not text:
            return ''
        soup = BeautifulSoup(text, 'html.parser')
        text = soup.get_text(separator=' ', strip=True)
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    @staticmethod
    def generate_content_hash(content: str) -> str:
        """生成内容哈希用于去重"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()
