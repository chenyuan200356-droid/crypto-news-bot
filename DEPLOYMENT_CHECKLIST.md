# 📋 Telegram加密货币快讯机器人 - 部署检查清单

## ✅ 部署前准备

### API密钥获取
- [ ] 已获取Telegram Bot Token
- [ ] 已获取Telegram Chat ID（频道或群组）
- [ ] 已获取Claude API Key
- [ ] Claude账户已充值（建议$20+）
- [ ] （可选）已获取Twitter API密钥

### 服务器准备
- [ ] 操作系统：Ubuntu 20.04+ / CentOS 8+ / macOS
- [ ] Python版本：3.11+
- [ ] 内存：至少2GB（推荐4GB）
- [ ] 磁盘空间：至少5GB
- [ ] 网络：稳定连接，能访问Anthropic API

### 软件安装
- [ ] 已安装Python 3.11+
- [ ] 已安装pip
- [ ] 已安装git
- [ ] （可选）已安装Docker

---

## ✅ 配置检查

### 环境变量配置
- [ ] 已创建 `.env` 文件
- [ ] `TELEGRAM_BOT_TOKEN` 已正确填写
- [ ] `TELEGRAM_CHAT_ID` 已正确填写
- [ ] `ANTHROPIC_API_KEY` 已正确填写
- [ ] 所有密钥无多余空格或换行

### 主配置文件
- [ ] `config/config.yaml` 存在
- [ ] Telegram配置正确
- [ ] Claude模型设置正确（claude-sonnet-4-20250514）
- [ ] 调度间隔符合需求
- [ ] 数据源列表已检查

### 目录结构
- [ ] `src/` 目录存在，包含所有Python文件
- [ ] `config/` 目录存在，包含config.yaml
- [ ] `data/` 目录已创建（用于数据库）
- [ ] `logs/` 目录已创建（用于日志）

---

## ✅ 功能测试

### Telegram Bot测试
```bash
# 测试1: 验证Token
curl -X GET "https://api.telegram.org/bot<TOKEN>/getMe"
# 预期：返回机器人信息

# 测试2: 发送测试消息
curl -X POST "https://api.telegram.org/bot<TOKEN>/sendMessage" \
  -d "chat_id=<CHAT_ID>&text=测试消息"
# 预期：频道收到消息
```

- [ ] Token验证通过
- [ ] 测试消息发送成功
- [ ] 频道收到测试消息

### Claude API测试
```bash
# 在项目目录运行
python3 << EOF
import anthropic
client = anthropic.Anthropic(api_key="你的密钥")
message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=100,
    messages=[{"role": "user", "content": "Hello"}]
)
print(message.content[0].text)
EOF
```

- [ ] API连接成功
- [ ] 收到Claude回复

### 依赖安装测试
```bash
pip install -r requirements.txt
python3 -c "import anthropic; import telegram; import feedparser; print('依赖OK')"
```

- [ ] 所有依赖安装成功
- [ ] 无import错误

### 单次运行测试
```bash
python src/main.py --once
```

- [ ] 程序成功启动
- [ ] 完成新闻抓取
- [ ] 完成AI处理
- [ ] 成功推送到Telegram
- [ ] 无严重错误

---

## ✅ 运行检查

### 首次运行
- [ ] 日志文件 `logs/bot.log` 已创建
- [ ] 数据库文件 `data/news_cache.db` 已创建
- [ ] 频道收到至少一条快讯
- [ ] 日志无ERROR级别错误

### 持续运行（观察30分钟）
- [ ] 程序持续运行，无崩溃
- [ ] 定期有新的日志输出
- [ ] 内存占用稳定（< 1GB）
- [ ] CPU占用合理（< 50%）

### 日志验证
```bash
# 检查日志
tail -50 logs/bot.log

# 应该能看到：
# - "开始新周期"
# - "抓取新闻源"
# - "AI处理"
# - "推送完成"
```

- [ ] 日志格式正常
- [ ] 能看到完整处理流程
- [ ] 时间戳正确

---

## ✅ 性能优化

### 资源监控
```bash
# 内存使用
free -h

# 磁盘使用
df -h

# 进程状态
ps aux | grep main.py
```

- [ ] 内存使用 < 50%
- [ ] 磁盘使用 < 80%
- [ ] 进程运行正常

### 数据库维护
```bash
# 检查数据库大小
du -h data/news_cache.db

# 应该 < 100MB
```

- [ ] 数据库大小合理
- [ ] 设置了定期清理

### API成本控制
- [ ] 已记录API调用次数
- [ ] 每日成本在预算内（~$8-10）
- [ ] 设置了成本告警

---

## ✅ 安全检查

### 密钥安全
- [ ] `.env` 文件不在git仓库中
- [ ] `.gitignore` 包含 `.env`
- [ ] API密钥定期轮换（建议3个月）

### 权限设置
```bash
# 限制文件权限
chmod 600 .env
chmod 700 data/
chmod 700 logs/
```

- [ ] 敏感文件权限已设置
- [ ] 数据目录访问受限

### 备份策略
- [ ] 配置文件已备份
- [ ] 数据库定期备份
- [ ] 备份位置安全

---

## ✅ 监控与告警

### 日志监控
- [ ] 设置了日志查看工具
- [ ] 能快速查看错误日志
- [ ] 日志轮转已配置

### 告警设置
- [ ] 长时间无推送告警
- [ ] API调用失败告警
- [ ] 系统资源告警
- [ ] 成本超标告警

### 健康检查
```bash
# 创建健康检查脚本
cat > health_check.sh << 'EOF'
#!/bin/bash
if ! pgrep -f "main.py" > /dev/null; then
    echo "机器人未运行！"
    # 发送告警
fi
EOF

chmod +x health_check.sh
```

- [ ] 健康检查脚本已创建
- [ ] 设置了定时健康检查（cron）

---

## ✅ 文档与维护

### 文档准备
- [ ] README.md 已阅读
- [ ] TECHNICAL_DOC.md 已阅读
- [ ] QUICKSTART.md 已阅读
- [ ] 记录了自定义配置

### 运维文档
- [ ] 启动/停止步骤已记录
- [ ] 故障排查步骤已记录
- [ ] 联系方式已记录

### 维护计划
- [ ] 定期检查日志（每周）
- [ ] 定期更新依赖（每月）
- [ ] 定期备份数据（每周）
- [ ] 定期检查成本（每周）

---

## ✅ 生产环境部署

### systemd服务配置
```bash
# 创建服务文件
sudo nano /etc/systemd/system/crypto-news-bot.service

# 内容见README.md

# 启用并启动
sudo systemctl enable crypto-news-bot
sudo systemctl start crypto-news-bot
```

- [ ] systemd服务已配置
- [ ] 服务自动启动已启用
- [ ] 服务运行正常

### 防火墙设置
- [ ] 仅SSH端口开放（如需要）
- [ ] 不需要开放其他端口（只出站）

### 进程守护
- [ ] 使用systemd或supervisor
- [ ] 崩溃自动重启
- [ ] 启动延迟设置（10秒）

---

## ✅ 最终验证

### 24小时测试
- [ ] 运行24小时无崩溃
- [ ] 推送了多条快讯
- [ ] 无重复推送
- [ ] 快讯质量符合预期
- [ ] 成本在预算内

### 压力测试
- [ ] 能处理数据源暂时失效
- [ ] 能处理API临时失败
- [ ] 能处理网络波动
- [ ] 自动恢复正常

### 用户验证
- [ ] 快讯内容准确
- [ ] 推送及时（< 5分钟）
- [ ] 格式美观
- [ ] 标签准确

---

## 🎉 部署完成

恭喜！你的Telegram加密货币快讯机器人已经成功部署并通过所有检查！

### 下一步建议

1. **持续观察（第一周）**
   - 每天检查日志
   - 验证快讯质量
   - 记录改进点

2. **优化调整（第二周）**
   - 调整关键词
   - 优化prompt
   - 添加新数据源

3. **稳定运行（长期）**
   - 定期维护
   - 成本控制
   - 功能扩展

### 维护联系

- 技术问题：查看 TECHNICAL_DOC.md
- 常见问题：查看 README.md
- 紧急故障：参考故障排查章节

---

**检查清单版本**: v1.0  
**最后更新**: 2026-01-30  

祝运行顺利！🚀
