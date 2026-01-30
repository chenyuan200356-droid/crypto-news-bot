# Telegram 加密货币快讯机器人 - 技术实现文档

**版本**: 1.0  
**日期**: 2026-01-30  
**作者**: Claude  

---

## 📋 目录

1. [项目概述](#项目概述)
2. [系统架构](#系统架构)
3. [技术选型](#技术选型)
4. [核心模块详解](#核心模块详解)
5. [AI处理流程](#AI处理流程)
6. [数据库设计](#数据库设计)
7. [API集成](#API集成)
8. [部署指南](#部署指南)
9. [性能优化](#性能优化)
10. [故障排查](#故障排查)

---

## 1. 项目概述

### 1.1 项目目标

构建一个高频、权威、极简的加密货币和全球金融新闻监控系统，通过AI处理生成WatcherGuru风格的中英双语快讯，自动推送到Telegram频道。

### 1.2 核心功能

- **多源监控**: 15分钟全源扫描，5分钟Tier1高频监控
- **智能筛选**: 关键词预过滤 + Claude AI重要性判定
- **结构化提取**: Subject-Action-Object三元组提取
- **双重去重**: 逻辑去重 + 语义去重
- **快讯生成**: 100-180字中文快讯 + 对应英文版本
- **自动推送**: Telegram Bot定时推送

### 1.3 技术指标

| 指标 | 目标值 |
|------|--------|
| 扫描频率 | Tier1: 5分钟, 全源: 15分钟 |
| 处理延迟 | < 3分钟（从抓取到推送） |
| 准确率 | > 90%（重要性判定） |
| 去重率 | > 95%（避免重复推送） |
| 可用性 | 99.5% |

---

## 2. 系统架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────┐
│                    数据源层                              │
│  RSS源 │ 网页爬取 │ API接口 │ Twitter/X                 │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│                  数据获取层                              │
│              SourceFetcher                               │
│  - 分级抓取（Tier1/2/3）                                 │
│  - 时间过滤（最近1小时）                                 │
│  - 格式统一化                                            │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│                 预处理层                                 │
│              KeywordFilter                               │
│  - 白名单关键词匹配                                      │
│  - 黑名单关键词排除                                      │
│  - Tier1优先处理                                         │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│                 AI处理层                                 │
│            ClaudeProcessor                               │
│  1. 重要性判定（权威性/事件性/数据性）                   │
│  2. 结构化提取（Subject-Action-Object）                  │
│  3. 快讯生成（中英双语）                                 │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│                 去重层                                   │
│             Deduplicator                                 │
│  - 逻辑去重（签名匹配）                                  │
│  - 语义去重（向量相似度）                                │
│  - 时间窗口控制                                          │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│                推送层                                    │
│          TelegramPublisher                               │
│  - 消息格式化                                            │
│  - Emoji选择                                             │
│  - 标签生成                                              │
│  - 推送到Telegram                                        │
└─────────────────────────────────────────────────────────┘
```

### 2.2 数据流

```
新闻源 → 抓取 → 关键词过滤 → AI判定 → 结构化 → 快讯生成 → 去重 → 推送 → Telegram
         ↓
       数据库缓存
```

---

## 3. 技术选型

### 3.1 编程语言与框架

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.11+ | 主开发语言 |
| asyncio | 内置 | 异步IO |
| SQLAlchemy | 2.0+ | ORM框架 |

### 3.2 核心依赖

#### AI处理
- **anthropic** (0.40.0): Claude API SDK
- **sentence-transformers** (2.7.0): 语义向量化
- **scikit-learn** (1.5.0): 相似度计算

#### 数据获取
- **feedparser** (6.0.11): RSS解析
- **requests** (2.31.0): HTTP请求
- **beautifulsoup4** (4.12.3): HTML解析
- **tweepy** (4.14.0): Twitter API

#### 机器人框架
- **python-telegram-bot** (21.0.1): Telegram Bot API

#### 任务调度
- **APScheduler** (3.10.4): 定时任务

#### 数据库
- **SQLite**: 本地缓存
- **aiosqlite** (0.20.0): 异步SQLite

### 3.3 技术选型理由

| 选型 | 理由 |
|------|------|
| Python | 生态丰富，AI库完善，开发效率高 |
| Claude Sonnet 4 | 最新模型，理解力强，中文处理优秀 |
| SQLite | 轻量级，无需额外部署，适合中小规模 |
| asyncio | 原生异步支持，适合IO密集型任务 |
| sentence-transformers | 开源，轻量，语义去重准确 |

---

## 4. 核心模块详解

### 4.1 SourceFetcher（数据获取）

**文件**: `src/fetcher.py`

#### 功能
- 支持多种数据源类型（RSS、网页、API、Twitter）
- 分级抓取策略
- 时间过滤（只取最近1小时）
- 内容清洗（去HTML标签、空格规范化）

#### 核心方法

```python
class SourceFetcher:
    def fetch_all(tier: str = None) -> List[Dict]:
        """获取所有或指定tier的新闻"""
        
    def _fetch_rss(source: Dict, tier: str) -> List[Dict]:
        """获取RSS源（CoinDesk, Cointelegraph等）"""
        
    def _fetch_web(source: Dict, tier: str) -> List[Dict]:
        """爬取网页（Binance公告等）"""
        
    def _fetch_api(source: Dict, tier: str) -> List[Dict]:
        """获取API数据（DeFiLlama, CMC等）"""
```

#### 数据源分级

**Tier 1 - 核心源**（优先级最高）
- SEC官方RSS
- Federal Reserve RSS
- Binance公告页
- BlackRock/CZ等关键人物Twitter

**Tier 2 - 主流媒体**
- CoinDesk RSS
- Cointelegraph RSS
- The Block RSS
- Bloomberg Crypto RSS

**Tier 3 - 数据源**
- DeFiLlama API（TVL监控）
- CoinMarketCap API（价格监控）
- RWA.xyz API

#### 输出格式

```python
{
    'source_name': 'CoinDesk',
    'source_tier': 'tier2',
    'title': '比特币突破$65,000',
    'content': '比特币价格今日突破$65,000...',
    'url': 'https://...',
    'published_time': datetime(2026, 1, 30, 10, 30),
    'priority': 5
}
```

### 4.2 KeywordFilter（关键词过滤）

**文件**: `src/filter.py`

#### 功能
- 快速预筛选，减少AI处理量
- 白名单：必须包含关键词之一
- 黑名单：不能包含任何黑名单词
- Tier1特殊处理：只检查黑名单

#### 关键词配置

**白名单分类**:
- Crypto: BTC, ETH, Solana, 代币化
- RWA: RWA, Gold, XAU, 国债, treasuries
- Macro: Fed, 利率, inflation, Powell
- Regulation: SEC, CFTC, 监管, ETF
- Assets: USD, EUR, S&P 500, Nasdaq

**黑名单**:
Airdrop, Meme, NFT, GameFi, Giveaway, KOL观点

#### 核心逻辑

```python
def should_process(news_item: Dict) -> bool:
    # Tier1: 只检查黑名单
    if news_item['source_tier'] == 'tier1':
        return not has_blacklist
    
    # 其他tier: 白名单 AND NOT 黑名单
    return has_whitelist and not has_blacklist
```

### 4.3 ClaudeProcessor（AI处理）

**文件**: `src/ai_processor.py`

#### 核心功能

1. **重要性判定**
   - 输入：新闻标题+内容
   - 输出：是否重要 + 原因 + 置信度
   - 判定标准：权威性、事件性、数据性

2. **结构化提取**
   - 提取三元组：Subject-Action-Object
   - 提取关键数据：数字、时间、金额
   - 分类标签：RWA/Policy/Crypto/Macro/Binance

3. **快讯生成**
   - 中文快讯：100-180字
   - 英文快讯：对应翻译
   - 风格：极简、冷峻、零情绪

#### Prompt工程

**重要性判定Prompt**:

```python
prompt = f"""
你是一个加密货币和全球金融新闻编辑。
请判断以下新闻是否重要到需要推送。

**新闻标题**: {title}
**新闻来源**: {source_name} ({tier})
**内容**: {content[:500]}

**判定标准**（满足任一即为重要）：
1. 权威性：官方机构或市场核心角色发布
2. 事件性：明确动作（发行、批准、制裁、调整利率）
3. 数据性：超预期数据波动（价格>5%、TVL大幅变化）
4. 政策性：监管政策变化

**严格排除**：
- 分析评论、市场预测、专家观点
- 背景科普、教育内容
- 无事实支撑的猜测
- KOL个人观点

请以JSON格式回复：
{
  "important": true/false,
  "reason": "简短原因（不超过20字）",
  "confidence": 0-100
}
"""
```

**快讯生成Prompt**:

```python
prompt = f"""
基于以下结构化数据，生成**极简快讯**。

**结构化数据**:
- 主体: {subject}
- 动作: {action}
- 客体: {object}
- 关键数据: {key_detail}

**生成要求**:
1. 中文快讯：100-180字，突出核心信息
2. 英文快讯：对应翻译
3. 风格：冷峻、客观、零情绪
4. 禁止："可能"、"或许"、"分析师认为"
5. 格式：直接说结果，不要前戏

**示例**:
✅ "SEC批准首个比特币现货ETF，规模$2.1亿"
❌ "在复杂的背景下，SEC决定批准..."

以JSON格式回复：
{
  "brief_cn": "中文快讯",
  "brief_en": "English brief"
}
"""
```

#### 性能优化

- **批量处理**: 每周期最多处理15条
- **速率控制**: 避免超过API限制
- **错误重试**: 失败自动重试3次
- **降级策略**: AI失败时使用标题作为快讯

### 4.4 Deduplicator（去重）

**文件**: `src/deduplicator.py`

#### 双重去重机制

**1. 逻辑去重**
- 提取逻辑签名：`{subject}|{action}|{object}`
- 时间窗口：1小时内相同签名视为重复
- 示例：`SEC|批准|比特币ETF`

```python
def check_logic_duplicate(signature: str) -> bool:
    # 查询数据库，1小时内是否有相同签名
    return db.check_duplicate(signature, time_window=3600)
```

**2. 语义去重**
- 使用sentence-transformers生成向量
- 计算余弦相似度
- 阈值：> 0.9视为重复

```python
def check_semantic_duplicate(text: str) -> bool:
    # 获取最近1小时的快讯
    recent_briefs = get_recent_briefs()
    
    # 计算当前文本向量
    current_vec = model.encode([text])
    
    # 与历史快讯对比
    for brief in recent_briefs:
        brief_vec = model.encode([brief])
        similarity = cosine_similarity(current_vec, brief_vec)
        if similarity > 0.9:
            return True
    return False
```

#### 去重记录

```python
class DuplicationRecord:
    logic_signature: str      # 逻辑签名
    first_seen_time: datetime # 首次出现
    last_seen_time: datetime  # 最后出现
    occurrence_count: int     # 出现次数
    source_urls: List[str]    # 来源URL列表
```

### 4.5 TelegramPublisher（推送）

**文件**: `src/telegram_publisher.py`

#### 消息格式

```
[Emoji] [中文快讯]

[English brief]

#Tag1 #Tag2 #Tag3
🔗 来源
```

#### Emoji映射

| 标签 | Emoji | 说明 |
|------|-------|------|
| RWA | 🏦 | 现实资产 |
| Policy | ⚖️ | 监管政策 |
| Binance | 🔶 | 币安相关 |
| Macro | 📊 | 宏观经济 |
| Crypto | 🚨 | 加密货币（默认） |

#### 标签生成

```python
def _generate_tags(structured: Dict, tag: str) -> str:
    tags = []
    
    # 主标签
    for t in tag.split('/'):
        tags.append(f"#{t}")
    
    # 实体标签（主体、客体）
    if subject:
        tags.append(f"#{subject.replace(' ', '')}")
    
    if object and object not in subject:
        tags.append(f"#{object.replace(' ', '')}")
    
    return ' '.join(tags[:5])  # 最多5个
```

#### 限流控制

- 发送间隔：1秒/条
- 批量发送：异步处理
- 错误重试：自动重试3次

---

## 5. AI处理流程

### 5.1 完整处理链

```
原始新闻
    │
    ├──> 1. 重要性判定 ──> 不重要 ──> 丢弃
    │         │
    │         ├──> 重要
    │         │
    ├──> 2. 结构化提取
    │         │
    │         ├──> Subject: SEC
    │         ├──> Action: 批准
    │         ├──> Object: 比特币ETF
    │         └──> Key Detail: $2.1亿
    │
    ├──> 3. 快讯生成
    │         │
    │         ├──> 中文: "SEC批准首个比特币现货ETF..."
    │         └──> 英文: "SEC approves first spot Bitcoin ETF..."
    │
    └──> 4. 逻辑签名
              │
              └──> "SEC|批准|比特币ETF"
```

### 5.2 Prompt优化策略

#### 重要性判定优化

**优化前**:
- 判定模糊，误判率高
- 缺乏明确标准

**优化后**:
- 明确4个判定标准
- 提供具体示例
- 增加置信度输出
- 严格排除清单

#### 快讯生成优化

**优化前**:
- 风格不统一
- 长度不可控
- 包含分析评论

**优化后**:
- 明确字数范围（100-180字）
- 禁止模糊表达列表
- 提供正反示例
- 结构化输出格式

### 5.3 成本控制

| 模型 | 输入价格 | 输出价格 | 单次成本 |
|------|---------|---------|---------|
| Claude Sonnet 4 | $3/MTok | $15/MTok | ~$0.02 |

**每日预估成本**:
- 每15分钟一次，每天96次
- 每次处理15条新闻，每天1440条
- 重要新闻约10%，每天144条
- 每条3次API调用（判定+提取+生成）
- 总计：432次调用
- 日成本：~$8.64

---

## 6. 数据库设计

### 6.1 表结构

#### NewsItem（新闻条目）

```sql
CREATE TABLE news_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name VARCHAR(100) NOT NULL,
    source_tier VARCHAR(10) NOT NULL,
    title TEXT NOT NULL,
    content TEXT,
    url VARCHAR(500) UNIQUE,
    published_time DATETIME,
    fetched_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    -- 处理状态
    processed BOOLEAN DEFAULT FALSE,
    is_important BOOLEAN DEFAULT FALSE,
    sent_to_telegram BOOLEAN DEFAULT FALSE,
    
    -- AI处理结果
    structured_data TEXT,  -- JSON
    generated_brief_cn TEXT,
    generated_brief_en TEXT,
    tags VARCHAR(200),
    
    -- 去重字段
    content_hash VARCHAR(64),
    logic_signature VARCHAR(200),
    embedding_vector TEXT  -- JSON
);

CREATE INDEX idx_processed ON news_items(processed);
CREATE INDEX idx_hash ON news_items(content_hash);
CREATE INDEX idx_signature ON news_items(logic_signature);
```

#### DuplicationRecord（去重记录）

```sql
CREATE TABLE duplication_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    logic_signature VARCHAR(200),
    first_seen_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_seen_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    occurrence_count INTEGER DEFAULT 1,
    source_urls TEXT  -- JSON数组
);

CREATE INDEX idx_signature_time ON duplication_records(logic_signature, last_seen_time);
```

#### SystemLog（系统日志）

```sql
CREATE TABLE system_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    level VARCHAR(20),
    source VARCHAR(50),
    message TEXT,
    extra_data TEXT  -- JSON
);

CREATE INDEX idx_timestamp ON system_logs(timestamp);
CREATE INDEX idx_level ON system_logs(level);
```

### 6.2 数据保留策略

- 新闻条目：保留7天
- 去重记录：保留24小时
- 系统日志：保留30天

```python
# 定期清理脚本
DELETE FROM news_items WHERE fetched_time < datetime('now', '-7 days');
DELETE FROM duplication_records WHERE last_seen_time < datetime('now', '-1 day');
DELETE FROM system_logs WHERE timestamp < datetime('now', '-30 days');
```

---

## 7. API集成

### 7.1 Telegram Bot API

#### 配置

```python
from telegram import Bot

bot = Bot(token="YOUR_BOT_TOKEN")
```

#### 获取Chat ID

方法1: 使用getUpdates
```bash
curl https://api.telegram.org/bot<TOKEN>/getUpdates
```

方法2: 使用@userinfobot
- 将机器人添加到频道
- 转发频道消息到 @userinfobot
- 获取chat_id

#### 发送消息

```python
await bot.send_message(
    chat_id=CHAT_ID,
    text=message,
    parse_mode=ParseMode.HTML,
    disable_web_page_preview=False
)
```

### 7.2 Claude API

#### 初始化

```python
import anthropic

client = anthropic.Anthropic(api_key="YOUR_API_KEY")
```

#### 调用

```python
message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=2000,
    messages=[
        {"role": "user", "content": prompt}
    ]
)

response_text = message.content[0].text
```

#### 速率限制

- Tier 1: 50 RPM (每分钟请求数)
- Tier 2: 100 RPM
- Tier 3: 200 RPM

建议：每秒最多1次请求

### 7.3 Twitter API（可选）

#### 配置

```python
import tweepy

auth = tweepy.OAuthHandler(API_KEY, API_SECRET)
auth.set_access_token(ACCESS_TOKEN, ACCESS_SECRET)
api = tweepy.API(auth)
```

#### 获取推文

```python
tweets = api.user_timeline(
    screen_name="cz_binance",
    count=10,
    tweet_mode="extended"
)
```

注意：Twitter API需要申请开发者账号

---

## 8. 部署指南

### 8.1 本地开发环境

```bash
# 1. 克隆项目
git clone <repo-url>
cd crypto-news-bot

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env，填入API密钥

# 5. 运行测试
python src/main.py --once

# 6. 启动服务
python src/main.py
```

### 8.2 Docker部署

#### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 创建目录
RUN mkdir -p data logs

# 运行
CMD ["python", "src/main.py"]
```

#### docker-compose.yml

```yaml
version: '3.8'

services:
  crypto-news-bot:
    build: .
    container_name: crypto-news-bot
    restart: unless-stopped
    env_file: .env
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./config:/app/config
```

#### 启动

```bash
docker-compose up -d
docker-compose logs -f
```

### 8.3 云服务器部署

#### AWS EC2

1. 选择实例：t3.medium (2 vCPU, 4GB RAM)
2. 操作系统：Ubuntu 22.04 LTS
3. 安全组：开放22端口（SSH）

```bash
# SSH连接
ssh -i key.pem ubuntu@<EC2-IP>

# 安装依赖
sudo apt update
sudo apt install python3.11 python3-pip git

# 克隆项目
git clone <repo-url>
cd crypto-news-bot

# 安装
pip install -r requirements.txt

# 配置
cp .env.example .env
nano .env  # 填入API密钥

# 使用systemd管理服务
sudo cp crypto-news-bot.service /etc/systemd/system/
sudo systemctl enable crypto-news-bot
sudo systemctl start crypto-news-bot
```

#### systemd服务文件

```ini
# /etc/systemd/system/crypto-news-bot.service
[Unit]
Description=Crypto News Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/crypto-news-bot
ExecStart=/home/ubuntu/crypto-news-bot/venv/bin/python src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 8.4 监控与日志

#### 日志查看

```bash
# 实时日志
tail -f logs/bot.log

# 错误日志
grep "ERROR" logs/bot.log

# 今日日志
grep "$(date +%Y-%m-%d)" logs/bot.log
```

#### 系统监控

```bash
# 进程监控
ps aux | grep main.py

# 内存使用
free -h

# 磁盘使用
df -h
```

---

## 9. 性能优化

### 9.1 爬取优化

**并发抓取**:
```python
import asyncio
import aiohttp

async def fetch_all_async():
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_source(session, source) for source in sources]
        return await asyncio.gather(*tasks)
```

**缓存策略**:
- RSS Feed缓存：5分钟
- API响应缓存：1分钟
- 减少重复请求

### 9.2 AI调用优化

**批量处理**:
```python
# 一次处理多条新闻
batch_size = 15
for batch in chunks(news_list, batch_size):
    results = ai_processor.batch_process(batch)
```

**并发限制**:
```python
import asyncio
from asyncio import Semaphore

sem = Semaphore(5)  # 最多5个并发

async def process_with_limit(item):
    async with sem:
        return await process_item(item)
```

### 9.3 数据库优化

**索引优化**:
```sql
-- 常用查询字段建索引
CREATE INDEX idx_processed_time ON news_items(processed, fetched_time);
CREATE INDEX idx_signature_time ON duplication_records(logic_signature, last_seen_time);
```

**定期清理**:
```python
# 每天凌晨清理
scheduler.add_job(
    cleanup_old_data,
    'cron',
    hour=3,
    minute=0
)
```

### 9.4 内存优化

**语义模型优化**:
```python
# 使用较小的模型
model = SentenceTransformer('all-MiniLM-L6-v2')  # ~80MB

# 或禁用语义去重
ENABLE_SEMANTIC_DEDUP = False
```

---

## 10. 故障排查

### 10.1 常见问题

#### 问题1: Telegram推送失败

**症状**: 日志显示"Telegram发送失败"

**排查步骤**:
1. 检查Bot Token是否正确
2. 检查Chat ID格式（频道用@开头，群组用负数）
3. 确认机器人是频道管理员
4. 测试网络连接

```bash
curl -X POST \
  "https://api.telegram.org/bot<TOKEN>/sendMessage" \
  -d "chat_id=<CHAT_ID>&text=test"
```

#### 问题2: Claude API调用失败

**症状**: "AI处理失败"

**排查步骤**:
1. 检查API Key是否有效
2. 确认账户有足够Credits
3. 检查是否超速率限制
4. 验证网络连接

```python
# 测试API连接
import anthropic
client = anthropic.Anthropic(api_key="YOUR_KEY")
try:
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=100,
        messages=[{"role": "user", "content": "Hello"}]
    )
    print("API正常")
except Exception as e:
    print(f"API错误: {e}")
```

#### 问题3: 没有新闻

**症状**: 长时间没有推送

**排查步骤**:
1. 检查RSS源是否失效
```bash
curl -I <RSS_URL>
```

2. 查看过滤日志
```bash
grep "过滤完成" logs/bot.log
```

3. 检查AI判定日志
```bash
grep "AI判定不重要" logs/bot.log
```

4. 降低过滤标准
```yaml
# 临时禁用部分黑名单
keywords:
  blacklist: []  # 清空黑名单测试
```

#### 问题4: 内存占用过高

**症状**: 进程被OOM Kill

**排查步骤**:
1. 检查sentence-transformers占用
```bash
ps aux | grep main.py
```

2. 禁用语义去重
```python
ENABLE_SEMANTIC = False
```

3. 减少batch_size
```python
batch_size = 5  # 从15降到5
```

### 10.2 日志分析

#### 日志级别

```
INFO: 正常运行信息
WARNING: 警告（不影响运行）
ERROR: 错误（单个操作失败）
CRITICAL: 严重错误（系统级问题）
```

#### 关键日志

```bash
# 查看今日处理统计
grep "周期完成" logs/bot.log | grep "$(date +%Y-%m-%d)"

# 查看错误
grep -E "ERROR|CRITICAL" logs/bot.log

# 查看AI处理
grep "AI处理" logs/bot.log
```

### 10.3 紧急恢复

#### 数据库损坏

```bash
# 备份
cp data/news_cache.db data/news_cache.db.backup

# 修复
sqlite3 data/news_cache.db "PRAGMA integrity_check;"

# 如果无法修复，重建
rm data/news_cache.db
python src/main.py --once  # 重新初始化
```

#### 服务崩溃

```bash
# 查看崩溃原因
journalctl -u crypto-news-bot -n 100

# 重启服务
sudo systemctl restart crypto-news-bot

# 查看状态
sudo systemctl status crypto-news-bot
```

---

## 附录

### A. 配置模板

完整配置文件参见 `config/config.yaml`

### B. API文档

- Telegram Bot API: https://core.telegram.org/bots/api
- Claude API: https://docs.anthropic.com/
- Twitter API: https://developer.twitter.com/en/docs

### C. 数据源列表

完整数据源配置参见 `config/config.yaml` 的 `sources` 部分

### D. 更新日志

**v1.0 (2026-01-30)**
- 初始版本发布
- 核心功能完成
- 支持中英双语
- 双重去重机制

---

**文档结束**

如有问题，请提交Issue或联系开发者。
