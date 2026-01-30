# 📁 完整文件列表

## 源代码文件（src/）

| 文件名 | 行数 | 说明 |
|--------|------|------|
| main.py | ~350 | 主程序入口，协调所有模块 |
| database.py | ~200 | 数据库模型和管理 |
| fetcher.py | ~300 | 数据源获取（RSS/Web/API） |
| filter.py | ~100 | 关键词预筛选 |
| ai_processor.py | ~400 | Claude AI处理核心 |
| deduplicator.py | ~150 | 双重去重机制 |
| telegram_publisher.py | ~200 | Telegram消息推送 |

**总计**: ~1700 行代码

---

## 配置文件

| 文件名 | 说明 |
|--------|------|
| config/config.yaml | 主配置文件（数据源、关键词、调度） |
| .env.example | 环境变量模板（API密钥） |
| requirements.txt | Python依赖列表 |

---

## 部署文件

| 文件名 | 说明 |
|--------|------|
| Dockerfile | Docker镜像构建 |
| docker-compose.yml | Docker容器编排 |
| start.sh | 一键启动脚本 |
| .gitignore | Git忽略规则 |
| LICENSE | MIT开源许可证 |

---

## 文档文件

| 文件名 | 字数 | 说明 |
|--------|------|------|
| README.md | ~5000 | 完整用户手册 |
| QUICKSTART.md | ~2000 | 5分钟快速开始指南 |
| TECHNICAL_DOC.md | ~15000 | 详细技术实现文档 |
| DEPLOYMENT_CHECKLIST.md | ~3000 | 部署检查清单 |
| PROJECT_SUMMARY.md | ~4000 | 项目总结概览 |
| GITHUB_UPLOAD_GUIDE.md | ~2000 | GitHub上传指南 |

**总计**: ~31000 字文档

---

## 文件树结构

```
crypto-news-bot/
├── src/                          # 源代码
│   ├── __init__.py               # Python包标识（空文件）
│   ├── main.py                   # 主程序
│   ├── database.py               # 数据库
│   ├── fetcher.py                # 数据获取
│   ├── filter.py                 # 关键词过滤
│   ├── ai_processor.py           # AI处理
│   ├── deduplicator.py           # 去重
│   └── telegram_publisher.py     # Telegram推送
│
├── config/                       # 配置
│   └── config.yaml               # 主配置文件
│
├── data/                         # 数据（运行时自动创建）
│   └── news_cache.db             # SQLite数据库
│
├── logs/                         # 日志（运行时自动创建）
│   └── bot.log                   # 运行日志
│
├── .env.example                  # 环境变量模板
├── .env                          # 实际环境变量（不上传到GitHub）
├── .gitignore                    # Git忽略规则
├── Dockerfile                    # Docker配置
├── docker-compose.yml            # Docker编排
├── requirements.txt              # Python依赖
├── start.sh                      # 启动脚本
├── LICENSE                       # 开源许可
│
├── README.md                     # 项目说明
├── QUICKSTART.md                 # 快速开始
├── TECHNICAL_DOC.md              # 技术文档
├── DEPLOYMENT_CHECKLIST.md       # 部署清单
├── PROJECT_SUMMARY.md            # 项目总结
├── GITHUB_UPLOAD_GUIDE.md        # GitHub上传指南
└── FILE_LIST.md                  # 本文件
```

---

## 如何查看所有代码

### 方法1: 在GitHub上查看
上传到GitHub后，直接在网页浏览所有文件

### 方法2: 在本地查看
```bash
# 解压后
cd crypto-news-bot

# 查看所有Python文件
find src -name "*.py"

# 用编辑器打开（选择一个）
code .           # VS Code
cursor .         # Cursor
nano src/main.py # 命令行编辑器
```

### 方法3: 在线查看（压缩包）
用解压软件（7-Zip、WinRAR）打开 crypto-news-bot.tar.gz

---

## 核心文件说明

### 📄 main.py
**功能**: 程序入口，协调所有模块
**主要类**: `CryptoNewsBot`
**核心方法**:
- `run_cycle()` - 执行一次完整周期
- `run_scheduled()` - 定时循环运行
- `run_once()` - 测试模式

### 📄 ai_processor.py
**功能**: Claude AI处理核心
**主要类**: `ClaudeProcessor`
**核心方法**:
- `_assess_importance()` - 重要性判定
- `_extract_structure()` - 结构化提取
- `_generate_briefing()` - 快讯生成

### 📄 fetcher.py
**功能**: 多源数据获取
**主要类**: `SourceFetcher`
**支持类型**: RSS、网页爬取、API、Twitter

### 📄 deduplicator.py
**功能**: 双重去重
**主要类**: `Deduplicator`
**去重方式**: 逻辑签名 + 语义相似度

---

## 统计数据

- **Python代码**: 7个文件，约1700行
- **配置文件**: 3个文件
- **文档**: 6个Markdown文件，约31000字
- **总文件数**: 20+个文件
- **压缩包大小**: 34KB

---

## 获取源代码的方式

1. **下载压缩包**: crypto-news-bot.tar.gz
2. **克隆GitHub**（上传后）:
   ```bash
   git clone https://github.com/你的用户名/crypto-news-bot.git
   ```
3. **在线查看**: GitHub网页版

