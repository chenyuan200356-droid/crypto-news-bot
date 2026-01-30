#!/bin/bash

echo "======================================"
echo "  加密货币新闻机器人 - 快速启动脚本"
echo "======================================"
echo ""

# 检查Python版本
echo "检查Python版本..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ 错误: 未找到Python3"
    exit 1
fi

# 创建虚拟环境
echo ""
echo "创建虚拟环境..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ 错误: 虚拟环境创建失败"
    exit 1
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo ""
echo "安装依赖包..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ 错误: 依赖安装失败"
    exit 1
fi

# 创建必要的目录
echo ""
echo "创建目录..."
mkdir -p data logs

# 检查配置文件
echo ""
echo "检查配置..."
if [ ! -f ".env" ]; then
    echo "⚠️  警告: 未找到 .env 文件"
    echo "请复制 .env.example 为 .env 并填入你的API密钥"
    cp .env.example .env
    echo "✓ 已创建 .env 模板文件"
fi

if [ ! -f "config/config.yaml" ]; then
    echo "❌ 错误: 未找到 config/config.yaml"
    exit 1
fi

# 询问运行模式
echo ""
echo "选择运行模式:"
echo "1) 测试模式（运行一次）"
echo "2) 生产模式（持续运行）"
read -p "请输入选择 (1/2): " mode

if [ "$mode" == "1" ]; then
    echo ""
    echo "🧪 启动测试模式..."
    python src/main.py --once
else
    echo ""
    echo "🚀 启动生产模式..."
    echo "提示: 使用 Ctrl+C 停止程序"
    python src/main.py
fi
