"""
数据库模型定义
用于存储新闻缓存、去重记录等
"""

from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

Base = declarative_base()


class NewsItem(Base):
    """新闻条目表"""
    __tablename__ = 'news_items'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(100), nullable=False)  # 来源名称
    source_tier = Column(String(10), nullable=False)   # tier1/tier2/tier3
    title = Column(Text, nullable=False)
    content = Column(Text)
    url = Column(String(500), unique=True)
    published_time = Column(DateTime)
    fetched_time = Column(DateTime, default=datetime.utcnow)
    
    # 处理状态
    processed = Column(Boolean, default=False)
    is_important = Column(Boolean, default=False)
    sent_to_telegram = Column(Boolean, default=False)
    
    # AI处理结果
    structured_data = Column(Text)  # JSON格式的结构化数据
    generated_brief_cn = Column(Text)  # 中文快讯
    generated_brief_en = Column(Text)  # 英文快讯
    tags = Column(String(200))  # 逗号分隔的标签
    
    # 去重字段
    content_hash = Column(String(64), index=True)  # MD5哈希
    logic_signature = Column(String(200), index=True)  # subject+action+object签名
    embedding_vector = Column(Text)  # 向量（JSON存储）


class DuplicationRecord(Base):
    """去重记录表"""
    __tablename__ = 'duplication_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    logic_signature = Column(String(200), index=True)
    first_seen_time = Column(DateTime, default=datetime.utcnow)
    last_seen_time = Column(DateTime, default=datetime.utcnow)
    occurrence_count = Column(Integer, default=1)
    source_urls = Column(Text)  # JSON数组


class SystemLog(Base):
    """系统运行日志"""
    __tablename__ = 'system_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String(20))  # INFO/WARNING/ERROR
    source = Column(String(50))  # 模块名称
    message = Column(Text)
    extra_data = Column(Text)  # JSON格式的额外数据


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path='sqlite:///data/news_cache.db'):
        self.engine = create_engine(db_path, echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_session(self):
        return self.Session()
    
    def add_news_item(self, **kwargs):
        """添加新闻条目"""
        session = self.get_session()
        try:
            news = NewsItem(**kwargs)
            session.add(news)
            session.commit()
            return news.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def check_duplicate(self, logic_signature, time_window=3600):
        """检查是否重复（基于逻辑签名和时间窗口）"""
        session = self.get_session()
        try:
            from datetime import timedelta
            cutoff_time = datetime.utcnow() - timedelta(seconds=time_window)
            
            record = session.query(DuplicationRecord).filter(
                DuplicationRecord.logic_signature == logic_signature,
                DuplicationRecord.last_seen_time >= cutoff_time
            ).first()
            
            return record is not None
        finally:
            session.close()
    
    def update_duplication_record(self, logic_signature, url):
        """更新去重记录"""
        session = self.get_session()
        try:
            record = session.query(DuplicationRecord).filter_by(
                logic_signature=logic_signature
            ).first()
            
            if record:
                record.last_seen_time = datetime.utcnow()
                record.occurrence_count += 1
                urls = json.loads(record.source_urls)
                urls.append(url)
                record.source_urls = json.dumps(urls)
            else:
                record = DuplicationRecord(
                    logic_signature=logic_signature,
                    source_urls=json.dumps([url])
                )
                session.add(record)
            
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_unprocessed_news(self, limit=50):
        """获取未处理的新闻"""
        session = self.get_session()
        try:
            return session.query(NewsItem).filter_by(
                processed=False
            ).order_by(NewsItem.published_time.desc()).limit(limit).all()
        finally:
            session.close()
    
    def mark_as_processed(self, news_id, is_important=False):
        """标记新闻为已处理"""
        session = self.get_session()
        try:
            news = session.query(NewsItem).filter_by(id=news_id).first()
            if news:
                news.processed = True
                news.is_important = is_important
                session.commit()
        finally:
            session.close()
    
    def log_event(self, level, source, message, extra_data=None):
        """记录系统日志"""
        session = self.get_session()
        try:
            log = SystemLog(
                level=level,
                source=source,
                message=message,
                extra_data=json.dumps(extra_data) if extra_data else None
            )
            session.add(log)
            session.commit()
        finally:
            session.close()
