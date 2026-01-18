#!/usr/bin/env python3
"""
数据库初始化脚本
"""
import sys
import os

# 添加源代码路径

from optics_tools.infrastructure.database.connection import initialize_database
from optics_tools.infrastructure.config.settings import init_config
from optics_tools.infrastructure.config.logging_config import setup_logging


def init_database():
    """初始化数据库"""
    print("正在初始化数据库...")
    
    try:
        # 初始化配置
        init_config()
        print("✓ 配置已加载")
        
        # 设置日志
        setup_logging()
        print("✓ 日志系统已设置")
        
        # 初始化数据库
        initialize_database()
        print("✓ 数据库已初始化")
        
        print("\n🎉 数据库初始化完成！")
        return True
        
    except Exception as e:
        print(f"\n❌ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    if len(sys.argv) > 1 and sys.argv[1] == "--init-db":
        success = init_database()
        return 0 if success else 1
    else:
        print("用法: python init_db.py --init-db")
        return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)