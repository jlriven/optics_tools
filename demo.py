#!/usr/bin/env python3
"""
光学工具包项目演示
"""
import os
import sys

def show_project_structure():
    """显示项目结构"""
    print("🔬 光学工具包 (Optics Tools)")
    print("=" * 60)
    print()
    print("📁 项目结构:")
    print()
    
    print("TaskManager/")
    print("├── optics_tools/          # 源代码目录")
    print("│   ├── domain/           # 领域层")
    print("│   │   ├── entities/     # 业务实体")
    print("│   │   ├── repositories/ # 仓储接口")
    print("│   │   ├── events/       # 事件系统")
    print("│   │   └── exceptions/   # 异常定义")
    print("│   ├── service/          # 服务层")
    print("│   │   └── dto/         # 数据传输对象")
    print("│   ├── computation/      # 计算层")
    print("│   │   ├── engines/     # 计算引擎")
    print("│   │   └── models/      # 计算模型")
    print("│   ├── infrastructure/ # 基础设施层")
    print("│   │   ├── database/   # 数据库相关")
    print("│   │   ├── storage/    # 文件存储")
    print("│   │   └── config/     # 配置管理")
    print("│   └── presentation/   # 表现层")
    print("│       ├── cli/        # CLI接口")
    print("│       └── gui/        # GUI接口")
    print("├── cli.py                # CLI入口")
    print("├── gui.py                # GUI入口")
    print("├── init_db.py            # 数据库初始化")
    print("├── install.sh           # 安装脚本")
    print("├── requirements.txt      # 依赖包")
    print("├── config.yaml           # 配置文件")
    print("└── README.md             # 项目说明")
    print()


def show_features():
    """显示功能特性"""
    print("🌟 核心功能:")
    print()
    print("📋 任务管理")
    print("  • 完整的任务生命周期管理")
    print("  • 多种任务类型支持（普通、科学计算等）")
    print("  • 任务状态跟踪和转换")
    print("  • 优先级和标签系统")
    print()
    print("🔬 科学计算")
    print("  • 波前衍射计算")
    print("  • 参数验证和优化")
    print("  • 实时进度显示")
    print("  • 结果可视化")
    print("  • RMS/PV误差分析")
    print("  • Strehl比计算")
    print()
    print("💻 用户界面")
    print("  • 命令行界面 (Typer)")
    print("  • Web图形界面 (Streamlit)")
    print("  • 多种数据格式支持")
    print()
    print("🔧 系统特性")
    print("  • 分层架构设计")
    print("  • 事件驱动系统")
    print("  • 插件扩展能力")
    print("  • 配置管理")
    print("  • 数据持久化")
    print()


def show_tech_stack():
    """显示技术栈"""
    print("⚙️ 技术栈:")
    print()
    print("🐍 核心语言: Python 3.8+")
    print("📊 数据库: SQLite/PostgreSQL (SQLModel)")
    print("🖥️ CLI框架: Typer")
    print("🌐 GUI框架: Streamlit")
    print("🔬 科学计算: NumPy, SciPy, Matplotlib")
    print("🏗️ 架构模式: 分层架构 + 事件驱动")
    print("🧪 测试: pytest")
    print()


def show_usage_examples():
    """显示使用示例"""
    print("📚 使用示例:")
    print()
    print("1. 安装和初始化:")
    print("   ./install.sh")
    print("   python init_db.py --init-db")
    print()
    print("2. CLI使用:")
    print("   python cli.py tasks create '波前衍射计算' --type wavefront")
    print("   python cli.py tasks list")
    print("   python cli.py compute submit <task-id>")
    print()
    print("3. GUI使用:")
    print("   python gui.py")
    print("   # 访问 http://localhost:8501")
    print()
    print("4. 编程接口:")
    print("   from optics_tools.service.task_service import TaskService")
    print("   from optics_tools.domain.entities.task_type import TaskType")
    print("   ")
    print("   service = TaskService()")
    print("   task = service.create_task('计算任务', TaskType.WAVEFRONT)")
    print()


def show_architecture_benefits():
    """显示架构优势"""
    print("🏛️ 架构优势:")
    print()
    print("🎯 高内聚低耦合")
    print("  • 清晰的分层职责")
    print("  • 依赖注入设计")
    print("  • 接口驱动开发")
    print()
    print("🔄 事件驱动")
    print("  • 松耦合的组件通信")
    print("  • 异步任务处理")
    print("  • 可扩展的事件监听")
    print()
    print("🔌 插件系统")
    print("  • 可扩展的计算引擎")
    print("  • 自定义业务逻辑")
    print("  • 热插拔式架构")
    print()
    print("🧪 易于测试")
    print("  • 单元测试友好")
    print("  • 依赖模拟支持")
    print("  • 集成测试覆盖")
    print()


def main():
    """主函数"""
    show_project_structure()
    show_features()
    show_tech_stack()
    show_usage_examples()
    show_architecture_benefits()
    
    print("=" * 60)
    print("🎉 光学工具包演示完成！")
    print()
    print("下一步:")
    print("1. 运行 ./install.sh 安装依赖")
    print("2. 运行 python init_db.py --init-db 初始化数据库")
    print("3. 运行 python gui.py 启动Web界面")
    print("4. 运行 python cli.py --help 查看CLI帮助")
    print("=" * 60)


if __name__ == "__main__":
    main()