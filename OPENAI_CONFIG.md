# 🔄 使用OpenAI API的配置指南

## 为什么选择OpenAI？

**成本更低** 🎯
- OpenAI GPT-4o: ~$2.5/1M输入 + $10/1M输出
- Claude Sonnet 4: ~$3/1M输入 + $15/1M输出
- **日成本约省40%**：OpenAI ~$5/天 vs Claude ~$8.6/天

**性能相近** ⚡
- GPT-4o和Claude Sonnet 4都是顶级模型
- 中文处理能力相当
- 快讯生成质量相似

---

## 快速配置（3步）

### 第1步：获取OpenAI API Key

1. 访问 https://platform.openai.com/api-keys
2. 注册/登录账号
3. 点击 "Create new secret key"
4. 复制密钥（格式：`sk-proj-xxx...`）
5. **充值至少$5**（Settings → Billing）

### 第2步：修改配置文件

编辑 `config/config.yaml`：

```yaml
# 找到 ai 配置部分，改成这样：
ai:
  provider: "openai"    # 👈 改成 openai
  model: "gpt-4o"       # 👈 使用 gpt-4o
  openai_api_key: "sk-proj-你的密钥"  # 👈 填入你的密钥
```

**或者**使用环境变量（推荐）：

编辑 `.env` 文件：
```bash
TELEGRAM_BOT_TOKEN=你的Telegram_Token
TELEGRAM_CHAT_ID=@你的频道
OPENAI_API_KEY=sk-proj-你的OpenAI密钥  # 👈 添加这行
```

### 第3步：运行！

```bash
# 测试
python src/main.py --once

# 正式运行
python src/main.py
```

---

## 模型选择

### 推荐模型

**GPT-4o** (默认)
- 最新模型，性价比最高
- 速度快，成本低
- 推荐使用 ✅

**GPT-4 Turbo**
- 稍贵但更强大
- 适合需要更高质量的场景

**GPT-3.5 Turbo**
- 最便宜（~$0.5/1M tokens）
- 质量稍低，但基本够用
- 预算有限可选择

### 修改模型

编辑 `config/config.yaml`：
```yaml
ai:
  provider: "openai"
  model: "gpt-3.5-turbo"  # 改成其他模型
```

---

## 成本对比

### 每日预估（处理432次）

| AI服务 | 模型 | 日成本 | 月成本 |
|--------|------|--------|--------|
| OpenAI | GPT-4o | ~$5 | ~$150 |
| OpenAI | GPT-3.5-turbo | ~$0.5 | ~$15 |
| Claude | Sonnet 4 | ~$8.6 | ~$260 |

💡 **省钱技巧**：
- 使用GPT-4o（性价比最高）
- 减少处理频率（20分钟而非15分钟）
- 降低batch_size（从15降到10）

---

## 切换回Claude

如果想换回Claude，只需修改配置：

```yaml
ai:
  provider: "claude"  # 👈 改成 claude
  model: "claude-sonnet-4-20250514"
```

或在 `.env` 中：
```bash
ANTHROPIC_API_KEY=sk-ant-你的Claude密钥
```

然后在 `config/config.yaml` 中设置 `provider: "claude"`

---

## 常见问题

### Q: 我两个API都配置了会怎样？
A: 程序会根据 `config.yaml` 中的 `provider` 设置来选择，不会同时使用两个。

### Q: OpenAI的效果会差吗？
A: 不会！GPT-4o和Claude Sonnet 4都是顶级模型，快讯质量相当。

### Q: 报错 "ModuleNotFoundError: No module named 'openai'"？
A: 运行 `pip install openai` 安装依赖。

### Q: 报错 "Incorrect API key provided"？
A: 检查API Key是否正确复制，注意不要有多余空格。

### Q: 想省更多钱怎么办？
A: 
1. 使用 `gpt-3.5-turbo`（成本降90%）
2. 调整扫描频率到20-30分钟
3. 严格关键词过滤，减少AI处理量

---

## 完整配置示例

### config/config.yaml
```yaml
telegram:
  bot_token: "123456:ABCdef..."
  chat_id: "@mychannel"

ai:
  provider: "openai"
  model: "gpt-4o"
  openai_api_key: "sk-proj-xxx..."  # 或留空，在.env中配置

scheduler:
  default_interval: 15
  tier1_interval: 5

# 其他配置保持不变...
```

### .env
```bash
TELEGRAM_BOT_TOKEN=123456:ABCdef...
TELEGRAM_CHAT_ID=@mychannel
OPENAI_API_KEY=sk-proj-xxx...
```

---

## 性能监控

查看API使用情况：
- OpenAI: https://platform.openai.com/usage
- Claude: https://console.anthropic.com/settings/billing

设置成本告警避免超支！

---

搞定！现在你的快讯机器人使用OpenAI了，成本更低！🎉
