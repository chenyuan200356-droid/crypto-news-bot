# 🐦 Twitter API 集成指南（可选）

## ⚠️ 重要说明

**Twitter API 是完全可选的！**

- ✅ 不配置Twitter API，机器人**完全正常工作**
- ✅ RSS源（CoinDesk、SEC等）已覆盖90%+重要新闻
- ✅ 可以先运行，觉得需要再添加Twitter

---

## 为什么需要Twitter？

### 优点
- 📱 实时性更强（某些消息最先在Twitter发布）
- 👤 直接监控关键人物（CZ、Gensler等）
- 🔥 捕捉市场情绪和突发事件

### 缺点
- 💰 **免费版限流严格**（500次请求/15分钟）
- 💸 **付费版贵**（Basic $100/月，Pro $5000/月）
- 🔐 **申请流程复杂**（需要审核）
- 🚫 **可能失效**（账号被封、API变更）

---

## 如何申请Twitter API

### 第一步：申请开发者账号

1. 访问 https://developer.twitter.com/
2. 点击 "Apply for a developer account"
3. 选择用途：
   - ✅ 选择 "Hobbyist" → "Exploring the API"
   - 或 "Making a bot"

### 第二步：填写申请表

回答以下问题（英文）：

**What will you use the Twitter API for?**
```
I'm building a cryptocurrency and financial news monitoring bot 
that aggregates important news from various sources including 
Twitter accounts of key figures (SEC, Fed officials, crypto 
executives). The bot will analyze tweets for significant market 
events and send alerts to a private Telegram channel.
```

**Will your app use Tweet, Retweet, Like, Follow, or Direct Message functionality?**
```
No, my app will only read public tweets from specific accounts 
for news monitoring purposes. No posting, liking, or DMing.
```

**Do you plan to analyze Twitter data?**
```
Yes, I will use basic text analysis to identify important 
financial news and regulatory announcements from tweets.
```

### 第三步：等待审核

- ⏱️ 通常1-3天
- 📧 检查邮箱确认
- ⚠️ 有时需要补充说明

### 第四步：创建项目和App

审核通过后：

1. 进入 Developer Portal
2. 创建 Project → 创建 App
3. 获取密钥：
   - API Key
   - API Secret
   - Bearer Token

---

## 配置Twitter API

### 1. 添加环境变量

编辑 `.env` 文件：

```bash
# Twitter API
TWITTER_API_KEY=你的API_Key
TWITTER_API_SECRET=你的API_Secret
TWITTER_BEARER_TOKEN=你的Bearer_Token
```

### 2. 启用Twitter源

编辑 `config/config.yaml`，取消Twitter源的注释：

```yaml
sources:
  tier1:
    # 取消注释以下行
    - name: "CZ Twitter"
      type: "twitter"
      handle: "cz_binance"
      priority: 1
    - name: "Gary Gensler Twitter"
      type: "twitter"
      handle: "GaryGensler"
      priority: 1
```

### 3. 实现Twitter获取函数

编辑 `src/fetcher.py`，找到 `_fetch_twitter` 函数：

```python
def _fetch_twitter(self, source: Dict, tier: str) -> List[Dict]:
    """获取Twitter内容"""
    import tweepy
    import os
    
    # 从环境变量读取密钥
    bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
    if not bearer_token:
        logger.warning(f"Twitter源 {source['name']} 未配置API密钥")
        return []
    
    news_items = []
    
    try:
        # 初始化客户端
        client = tweepy.Client(bearer_token=bearer_token)
        
        # 获取用户最近推文
        tweets = client.get_users_tweets(
            id=source.get('user_id'),  # 需要先获取user_id
            max_results=10,
            tweet_fields=['created_at', 'text', 'public_metrics']
        )
        
        if not tweets.data:
            return []
        
        # 处理推文
        for tweet in tweets.data:
            # 只取最近1小时的推文
            tweet_time = tweet.created_at
            if datetime.now(tweet_time.tzinfo) - tweet_time > timedelta(hours=1):
                continue
            
            news_items.append({
                'source_name': source['name'],
                'source_tier': tier,
                'title': tweet.text[:100],  # 前100字符作为标题
                'content': tweet.text,
                'url': f"https://twitter.com/i/web/status/{tweet.id}",
                'published_time': tweet_time,
                'priority': source.get('priority', 1)
            })
        
        return news_items
        
    except Exception as e:
        logger.error(f"Twitter获取失败 {source['name']}: {str(e)}")
        return []
```

### 4. 获取Twitter User ID

需要将handle转换为user_id：

```python
# 在配置中添加user_id
- name: "CZ Twitter"
  type: "twitter"
  handle: "cz_binance"
  user_id: "902926941413453824"  # CZ的user_id
  priority: 1
```

**获取user_id方法**：
```bash
# 使用Twitter API
curl -X GET "https://api.twitter.com/2/users/by/username/cz_binance" \
  -H "Authorization: Bearer YOUR_BEARER_TOKEN"

# 或使用第三方工具
# https://tweeterid.com/
```

---

## 速率限制与成本

### 免费版（Free Tier）

- ✅ 500次请求/15分钟
- ✅ 可以监控少量账号
- ❌ 但对于5分钟高频监控不够用

**建议**：
- 只监控2-3个最重要账号
- 降低监控频率（15分钟改为30分钟）

### 付费版

| 版本 | 价格 | 限制 |
|------|------|------|
| Basic | $100/月 | 10K推文/月 |
| Pro | $5000/月 | 100万推文/月 |

---

## 替代方案（推荐）

### 方案1: RSS替代

许多Twitter账号有对应的RSS：
- 使用 https://nitter.net/ 或其他Twitter RSS工具
- 例如：`https://nitter.net/cz_binance/rss`

优点：
- ✅ 免费
- ✅ 无限流
- ❌ 但可能不稳定

### 方案2: 监控新闻聚合

- CoinDesk等媒体会引用重要推文
- SEC/Fed等官方推文会同步到官网RSS
- 通过RSS已能捕获80%+关键信息

### 方案3: 手动补充

- 机器人监控RSS源
- 你看到重要Twitter时手动转发到频道
- 成本最低，效果可控

---

## 测试Twitter集成

```bash
# 测试Twitter API连接
python3 << 'EOF'
import tweepy
import os

bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
client = tweepy.Client(bearer_token=bearer_token)

# 测试获取推文
tweets = client.get_users_tweets(
    id='902926941413453824',  # CZ的ID
    max_results=5
)

if tweets.data:
    print("✓ Twitter API连接成功")
    for tweet in tweets.data:
        print(f"  - {tweet.text[:50]}...")
else:
    print("✗ 未获取到推文")
EOF
```

---

## 常见问题

### Q: 免费版够用吗？

**A**: 如果只监控2-3个账号，勉强够用。但推荐：
- 先用RSS源运行
- 确实需要再申请

### Q: 申请被拒怎么办？

**A**: 常见原因：
- 用途描述不清晰 → 补充说明
- 新账号 → 等账号活跃一段时间
- 多次申请 → 间隔至少1个月

### Q: 有免费的Twitter监控方案吗？

**A**: 可以尝试：
- Nitter RSS（免费但不稳定）
- RSS Bridge（开源工具）
- 手动监控+转发

---

## 总结

### 推荐策略

**阶段1: 先用RSS（现在）**
- 配置Telegram + Claude API
- 使用RSS源运行几天
- 观察效果和需求

**阶段2: 评估是否需要Twitter（1周后）**
- RSS源是否遗漏重要信息？
- 是否需要更实时的推文监控？
- 是否愿意为此付费$100/月？

**阶段3: 按需添加（如果需要）**
- 申请Twitter API
- 集成到系统
- 持续监控成本

### 我的建议

🎯 **先不要急着申请Twitter API**

原因：
1. RSS源已经很完善
2. Twitter API成本高
3. 可能用不上

等运行一段时间，发现确实需要再说！

---

**记住**: 这个机器人设计成**模块化**的，随时可以添加Twitter源，不影响现有功能！
