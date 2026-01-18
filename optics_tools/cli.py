#!/usr/bin/env python3
"""
光学工具包CLI入口
"""
import sys
import os

# 添加源代码路径

# 导入CLI主模块
from .presentation.cli.main import app

if __name__ == "__main__":
    exit_code = app()
    sys.exit(exit_code)