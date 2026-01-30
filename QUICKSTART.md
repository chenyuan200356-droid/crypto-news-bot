# 🚀 5分钟快速开始指南

## 第一步：获取API密钥（5分钟）

### 1. Telegram Bot Token

1. 打开Telegram，搜索 `@BotFather`
2. 发送 `/newbot`
3. 设置机器人名称（例如：Crypto News Bot）
4. 设置用户名（必须以bot结尾，例如：crypto_news_alerts_bot）
5. 保存收到的Token（格式：`1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`）

### 2. 获取Chat ID

**方式A：使用频道**（推荐）
1. 创建一个Telegram频道
2. 将机器人添加为管理员
3. 在频道发送一条消息
4. 访问：`https://api.telegram.org/bot<你的TOKEN>/getUpdates`
5. 找到 `"chat":{"id":-100xxxxxxxxxx}` 这个数字就是Chat ID

**方式B：使用群组**
1. 创建群组，添加机器人
2. 同上方式获取Chat ID（群组ID也是负数）

### 3. Claude API Key

1. 访问 https://console.anthropic.com/
2. 注册/登录账号
3. 点击 "API Keys" → "Create Key"
4. 保存密钥（格式：`sk-ant-api03-xxx...`）

⚠️ **注意**：Claude API需要付费，建议充值$20测试

---

## 第二步：安装部署（10分钟）

### 选项A：一键启动（最简单）

```bash
# 1. 解压项目
tar -xzf crypto-news-bot.tar.gz
cd crypto-news-bot

# 2. 配置API密钥
cp .env.example .env
nano .env  # 或使用你喜欢的编辑器

# 填入以下内容：
TELEGRAM_BOT_TOKEN=你的Telegram_Token
TELEGRAM_CHAT_ID=@你的频道名 或 -100xxxxxxxxxx
ANTHROPIC_API_KEY=你的Claude_API_Key

# 3. 运行启动脚本
chmod +x start.sh
./start.sh

# 选择 1（测试模式）先试运行
```

### 选项B：Docker部署（推荐生产环境）

```bash
# 1. 安装Docker
curl -fsSL https://get.docker.com | sh

# 2. 配置环境变量
cp .env.example .env
nano .env  # 填入API密钥

# 3. 启动容器
docker-compose up -d

# 4. 查看日志
docker-compose logs -f
```

---

## 第三步：测试验证（2分钟）

### 运行测试

```bash
# 测试模式（只运行一次）
python src/main.py --once
```

### 预期输出

```
==============================
开始新周期: 2026-01-30 10:30:00
==============================

📥 步骤1: 抓取新闻源...
✓ 获取 CoinDesk: 5 条
✓ 获取 Cointelegraph: 3 条
✓ 抓取完成: 8 条原始新闻

🔍 步骤2: 关键词预筛选...
✓ 过滤完成: 6/8 条通过

🤖 步骤3: AI处理...
✓ AI处理完成: 2 条重要新闻

🔄 步骤4: 去重检查...
✓ 去重完成: 2 条唯一新闻

📤 步骤5: 推送到Telegram...
✓ 推送完成: 2 条成功发送

==============================
周期完成: 耗时 45.2 秒
==============================
```

### 检查Telegram频道

打开你的Telegram频道，应该能看到新的快讯推送！

格式类似：
```
🚨 SEC批准首个比特币现货ETF，规模$2.1亿，11家机构获批，贝莱德iShares Bitcoin Trust领衔

SEC approves first spot Bitcoin ETF, $2.1B scale, 11 institutions approved, led by BlackRock iShares Bitcoin Trust

#Policy #SEC #Bitcoin #ETF
🔗 来源
```

---

## 第四步：正式运行（持续）

### 启动持续运行

```bash
# 方式1: 直接运行（前台）
python src/main.py

# 方式2: 后台运行
nohup python src/main.py > logs/nohup.log 2>&1 &

# 方式3: systemd服务（推荐）
sudo cp crypto-news-bot.service /etc/systemd/system/
sudo systemctl enable crypto-news-bot
sudo systemctl start crypto-news-bot
```

### 查看运行状态

```bash
# 查看实时日志
tail -f logs/bot.log

# 查看进程
ps aux | grep main.py

# 停止运行
# 前台：Ctrl+C
# 后台：kill <PID>
# systemd：sudo systemctl stop crypto-news-bot
```

---

## 常见问题速查

### ❌ Telegram发送失败

**解决方案**:
1. 确认Bot是频道管理员
2. Chat ID格式正确（频道用@，群组用负数）
3. Token没有多余空格
4. 测试连接：
```bash
curl -X POST \
  "https://api.telegram.org/bot<TOKEN>/sendMessage" \
  -d "chat_id=<CHAT_ID>&text=测试"
```

### ❌ Claude API报错

**解决方案**:
1. 检查API Key是否正确
2. 确认账户有余额
3. 测试连接：
```python
import anthropic
client = anthropic.Anthropic(api_key="你的密钥")
message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=100,
    messages=[{"role": "user", "content": "Hello"}]
)
print(message.content[0].text)
```

### ❌ 没有新闻推送

**可能原因**:
1. RSS源失效 → 检查日志
2. 关键词过滤太严 → 临时禁用黑名单测试
3. AI判定所有新闻不重要 → 正常现象，等待
4. 都是重复新闻 → 正常现象

**临时降低标准测试**:
```yaml
# 编辑 config/config.yaml
keywords:
  blacklist: []  # 清空黑名单
```

---

## 进阶配置

### 调整监控频率

编辑 `config/config.yaml`:
```yaml
scheduler:
  default_interval: 10  # 从15分钟改为10分钟
  tier1_interval: 3     # 从5分钟改为3分钟
```

### 添加新数据源

编辑 `config/config.yaml`:
```yaml
sources:
  tier2:
    - name: "Financial Times"
      type: "rss"
      url: "https://www.ft.com/rss/markets"
```

### 调整关键词

编辑 `config/config.yaml`:
```yaml
keywords:
  whitelist:
    crypto: ["BTC", "ETH", "你的关键词"]
  blacklist: ["你要过滤的词"]
```

---

## 获取帮助

- 📖 详细文档：`TECHNICAL_DOC.md`
- 📋 完整README：`README.md`
- 🐛 问题反馈：提交GitHub Issue
- 💬 社区交流：[加入讨论群]

---

## 下一步

恭喜！你的加密货币快讯机器人已经运行起来了！

**推荐接下来做的事**:

1. ✅ 观察几天，调整关键词和数据源
2. ✅ 设置监控告警（如果长时间无推送）
3. ✅ 定期检查日志和成本
4. ✅ 根据需求定制AI的prompt
5. ✅ 考虑添加Web管理界面

祝使用愉快！🎉
