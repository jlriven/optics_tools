#!/usr/bin/env python3
"""
光学工具包测试脚本
"""
import sys
import os

# 添加源代码路径
current_dir = os.path.dirname(os.path.abspath(__file__))
optics_tools_dir = os.path.join(current_dir, 'optics_tools')
sys.path.insert(0, optics_tools_dir)

def test_imports():
    """测试模块导入"""
    print("🔬 测试模块导入...")
    
    try:
        # 测试域层
        from domain.entities.task import Task
        from domain.entities.status import Status
        from domain.entities.priority import Priority
        from domain.entities.task_type import TaskType
        print("✓ Domain层导入成功")
        
        # 测试服务层
        from optics_tools.service.task_service import TaskService
        print("✓ Service层导入成功")
        
        # 测试计算层
        from optics_tools.computation.engines.base_engine import ComputationEngine
        print("✓ Computation层导入成功")
        
        # 测试基础设施层
        from optics_tools.infrastructure.database.connection import get_db_manager
        print("✓ Infrastructure层导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_basic_functionality():
    """测试基本功能"""
    print("\n🧪 测试基本功能...")
    
    try:
        from domain.entities.task import Task
        from domain.entities.status import Status
        from domain.entities.priority import Priority
        from domain.entities.task_type import TaskType
        from uuid import uuid4
        from datetime import datetime
        
        # 创建任务实体
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING
        )
        
        print(f"✓ 任务创建成功: {task.title}")
        print(f"  类型: {task.task_type.get_display_name()}")
        print(f"  状态: {task.status.get_display_name()}")
        print(f"  优先级: {task.priority.get_display_name()}")
        
        # 测试状态转换
        old_status = task.status
        task.start()
        print(f"✓ 状态转换: {old_status.value} → {task.status.value}")
        
        return True
        
    except Exception as e:
        print(f"❌ 功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("🔬 光学工具包测试")
    print("=" * 60)
    
    # 测试导入
    imports_ok = test_imports()
    
    if imports_ok:
        # 测试基本功能
        functionality_ok = test_basic_functionality()
        
        if functionality_ok:
            print("\n🎉 所有测试通过！")
            return 0
        else:
            print("\n❌ 功能测试失败")
            return 1
    else:
        print("\n❌ 导入测试失败")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)