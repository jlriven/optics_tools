#!/bin/bash

# 光学工具包安装脚本

echo "🔬 光学工具包安装脚本"
echo "===================="

# 检查Python版本
echo "📋 检查Python版本..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "Python版本: $python_version"

# 创建虚拟环境
echo ""
echo "📦 创建虚拟环境..."
python3 -m venv venv

# 激活虚拟环境
echo ""
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 升级pip
echo ""
echo "⬆️ 升级pip..."
pip install --upgrade pip

# 安装依赖
echo ""
echo "📚 安装依赖包..."
pip install -r requirements.txt

# 初始化数据库
echo ""
echo "🗄️ 初始化数据库..."
python optics_tools/init_db.py --init-db

echo ""
echo "🎉 安装完成！"
echo ""
echo "使用方法："
echo "1. 激活虚拟环境: source venv/bin/activate"
echo "2. 使用CLI: python optics_tools/cli.py --help"
echo "3. 使用GUI: python optics_tools/gui.py"
echo ""
echo "配置文件: config.yaml"