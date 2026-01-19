"""
任务管理系统应用入口
演示系统的基本使用方法
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(__file__))

from infrastructure.config.settings import init_config, get_config
from infrastructure.config.logging_config import setup_logging
from infrastructure.database.connection import initialize_database, get_db_manager
from infrastructure.database.models import TaskTable
from domain.entities.task import Task
from domain.entities.status import Status
from domain.entities.priority import Priority
from domain.entities.task_type import TaskType
from uuid import uuid4
from datetime import datetime


def main():
    """主函数 - 演示系统功能"""
    print("=" * 60)
    print("任务管理系统 - 演示")
    print("=" * 60)
    
    try:
        # 1. 初始化配置
        print("\n1. 初始化配置...")
        init_config()
        config = get_config()
        print(f"   数据库URL: {config.database.url}")
        print(f"   日志级别: {config.logging.level}")
        
        # 2. 设置日志
        print("\n2. 设置日志...")
        setup_logging()
        print("   ✓ 日志系统已配置")
        
        # 3. 初始化数据库
        print("\n3. 初始化数据库...")
        db_manager = get_db_manager()
        db_manager.initialize()
        print("   ✓ 数据库已初始化")
        
        # 4. 创建示例任务
        print("\n4. 创建示例任务...")
        create_sample_tasks()
        
        # 5. 查询任务
        print("\n5. 查询任务...")
        query_sample_tasks()
        
        print("\n✓ 演示完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


def create_sample_tasks():
    """创建示例任务"""
    # 这里只是演示，实际应用中应该通过Service层创建
    print("   示例任务结构:")
    
    # 普通任务
    task1 = Task(
        id=uuid4(),
        title="完成项目文档",
        description="编写项目的技术文档和用户手册",
        priority=Priority.HIGH,
        task_type=TaskType.GENERAL
    )
    print(f"   • 普通任务: {task1.title} ({task1.priority.value})")
    
    # 科学计算任务
    task2 = Task(
        id=uuid4(),
        title="波前衍射计算",
        description="计算光学系统的波前衍射分布",
        priority=Priority.MEDIUM,
        task_type=TaskType.WAVEFRONT,
        parameters={
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "grid_size": 512
        }
    )
    print(f"   • 计算任务: {task2.title} ({task2.task_type.value})")
    
    # 更多任务类型示例
    task_types = [
        (TaskType.RAY_TRACING, "光线追踪分析"),
        (TaskType.FFT_ANALYSIS, "FFT频谱分析"),
        (TaskType.SCIENTIFIC, "科学计算任务")
    ]
    
    for task_type, title in task_types:
        task = Task(
            id=uuid4(),
            title=title,
            description=f"这是一个{task_type.value}类型的任务",
            priority=Priority.LOW,
            task_type=task_type
        )
        print(f"   • {task_type.value}任务: {task.title}")


def query_sample_tasks():
    """查询任务示例"""
    print("   支持的查询方式:")
    print("   • 按ID查询")
    print("   • 按状态查询")
    print("   • 按类型查询")
    print("   • 按优先级查询")
    print("   • 按标签查询")
    print("   • 文本搜索")
    print("   • 分页查询")
    print("   • 组合过滤查询")
    
    print("\n   支持的任务状态:")
    for status in Status:
        print(f"   • {status.value}: {status.get_display_name()}")
    
    print("\n   支持的任务类型:")
    for task_type in TaskType:
        print(f"   • {task_type.value}: {task_type.get_display_name()}")
    
    print("\n   支持的优先级:")
    for priority in Priority:
        print(f"   • {priority.value}: {priority.get_display_name()}")


def print_system_architecture():
    """打印系统架构信息"""
    print("\n系统架构:")
    print("┌─────────────────────────────────────────────────────────┐")
    print("│                  Presentation Layer                 │")
    print("│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │")
    print("│  │     CLI     │  │     GUI     │  │ API Client  │  │")
    print("│  │   (Typer)   │  │ (Streamlit) │  │   Client    │  │")
    print("│  └─────────────┘  └─────────────┘  └─────────────┘  │")
    print("└─────────────────────────────────────────────────────────┘")
    print("┌─────────────────────────────────────────────────────────┐")
    print("│                   Service Layer                       │")
    print("│  ┌─────────────┐  ┌─────────────┐                     │")
    print("│  │Task Service │  │Comp Service │                     │")
    print("│  └─────────────┘  └─────────────┘                     │")
    print("└─────────────────────────────────────────────────────────┘")
    print("┌─────────────────────────────────────────────────────────┐")
    print("│                    Domain Layer                       │")
    print("│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │")
    print("│  │   Task      │  │   Result    │  │   Events    │  │")
    print("│  │  Entities   │  │  Entities   │  │   System    │  │")
    print("│  └─────────────┘  └─────────────┘  └─────────────┘  │")
    print("└─────────────────────────────────────────────────────────┘")
    print("┌─────────────────────────────────────────────────────────┐")
    print("│                Infrastructure Layer                   │")
    print("│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │")
    print("│  │  Database   │  │   Storage   │  │   Config    │  │")
    print("│  │   (SQLModel)│  │  (Files)    │  │  (Settings) │  │")
    print("│  └─────────────┘  └─────────────┘  └─────────────┘  │")
    print("└─────────────────────────────────────────────────────────┘")


if __name__ == "__main__":
    print_system_architecture()
    exit_code = main()
    sys.exit(exit_code)