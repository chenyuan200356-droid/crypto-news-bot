# 🔑 API需求清单

## ✅ 必需的API（只需3个！）

### 1. Telegram Bot Token
- **用途**: 推送消息到Telegram频道
- **成本**: 免费
- **获取**: 
  1. 搜索 `@BotFather` 
  2. 发送 `/newbot`
  3. 获取Token
- **示例**: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`

### 2. Telegram Chat ID
- **用途**: 指定推送的频道/群组
- **成本**: 免费
- **获取**:
  1. 创建频道，添加机器人为管理员
  2. 发送消息到频道
  3. 访问 `https://api.telegram.org/bot<TOKEN>/getUpdates`
  4. 找到 `"chat":{"id":-100xxxxxxxxxx}`
- **示例**: `@my_channel` 或 `-100123456789`

### 3. Claude API Key
- **用途**: AI处理（重要性判定+快讯生成）
- **成本**: ~$8-10/天
- **获取**:
  1. 访问 https://console.anthropic.com/
  2. 注册账号
  3. 创建API Key
- **示例**: `sk-ant-api03-xxx...`

---

## ⚪ 可选的API（不配置也能运行）

### Twitter API
- **状态**: ❌ 默认禁用
- **用途**: 监控Twitter账号（如CZ、Gensler等）
- **是否必需**: **完全不需要**
- **原因**: 
  - RSS源已覆盖90%+重要新闻
  - Twitter API申请麻烦（需审核）
  - 免费版限流严格
  - 付费版贵（$100/月起）
- **建议**: 先用RSS源运行，确实需要再添加
- **如何添加**: 参考 [TWITTER_INTEGRATION.md](TWITTER_INTEGRATION.md)

### CoinMarketCap API
- **状态**: ⚪ 可选
- **用途**: 监控加密货币价格异动
- **成本**: 免费版可用
- **获取**: https://coinmarketcap.com/api/
- **建议**: 可选，DeFiLlama已提供基础价格监控

---

## 📋 快速配置步骤

### 第一步：复制配置模板
```bash
cp .env.example .env
```

### 第二步：填入3个必需API
编辑 `.env` 文件：
```bash
# 必需（3个）
TELEGRAM_BOT_TOKEN=你的Telegram_Token
TELEGRAM_CHAT_ID=@你的频道名 或 -100xxxxxxxxxx
ANTHROPIC_API_KEY=你的Claude_API_Key

# 可选（注释掉即可）
# TWITTER_API_KEY=...
# TWITTER_BEARER_TOKEN=...
# CMC_API_KEY=...
```

### 第三步：启动
```bash
./start.sh
```

**就这么简单！** 🎉

---

## ❓ 常见问题

### Q1: 必须配置Twitter API吗？

**A**: **完全不需要！** 

- RSS源（CoinDesk、Cointelegraph、SEC官方等）已经很完善
- Twitter API申请复杂且贵
- 默认配置中Twitter源已被注释掉
- 机器人不配置Twitter也能完整运行

### Q2: Claude API每天要花多少钱？

**A**: 约$8-10/天，约$240-300/月

- 每15分钟扫描一次
- 每天约处理100-200条新闻
- 每条新闻3次API调用（判定+提取+生成）
- 详细计费见 [Claude定价](https://www.anthropic.com/pricing)

### Q3: 能用免费的AI模型替代Claude吗？

**A**: 理论上可以，但不推荐

- Claude Sonnet 4在中文理解和快讯生成上表现最好
- 其他模型（GPT-4、Gemini）需要重写代码
- 免费模型（Claude Haiku、GPT-3.5）质量不够

### Q4: Telegram Bot Token和Chat ID怎么验证？

**A**: 测试发送消息
```bash
curl -X POST \
  "https://api.telegram.org/bot<TOKEN>/sendMessage" \
  -d "chat_id=<CHAT_ID>&text=测试消息"
```

如果频道收到消息，说明配置正确！

### Q5: 如果以后想添加Twitter怎么办？

**A**: 很简单
1. 申请Twitter API（参考 TWITTER_INTEGRATION.md）
2. 在 `.env` 中添加Twitter密钥
3. 在 `config/config.yaml` 中取消Twitter源的注释
4. 重启机器人

代码已经写好，只需配置即可！

---

## 🎯 总结

### 立即需要（3个）
✅ Telegram Bot Token  
✅ Telegram Chat ID  
✅ Claude API Key  

### 完全不需要
❌ Twitter API  
❌ Twitter Bearer Token  
❌ Twitter API Secret  

### 可选
⚪ CoinMarketCap API（如果想要更详细的价格监控）

---

**记住**: 只需3个API，5分钟配置，立即运行！ 🚀

其他可选API都是锦上添花，不影响核心功能。
