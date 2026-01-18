"""
计算引擎注册表
"""
from typing import Dict, List, Optional

from ..domain.entities.task_type import TaskType
from .engines.base_engine import ComputationEngine


class EngineRegistry:
    """计算引擎注册表"""
    
    def __init__(self):
        self._engines: Dict[TaskType, ComputationEngine] = {}
    
    def register_engine(self, task_type: TaskType, engine: ComputationEngine) -> None:
        """注册计算引擎"""
        self._engines[task_type] = engine
    
    def get_engine(self, task_type: TaskType) -> Optional[ComputationEngine]:
        """获取计算引擎"""
        return self._engines.get(task_type)
    
    def get_supported_types(self) -> List[TaskType]:
        """获取支持的任务类型"""
        return list(self._engines.keys())
    
    def remove_engine(self, task_type: TaskType) -> bool:
        """移除计算引擎"""
        if task_type in self._engines:
            del self._engines[task_type]
            return True
        return False
    
    def list_engines(self) -> Dict[TaskType, ComputationEngine]:
        """列出所有引擎"""
        return self._engines.copy()


# 全局引擎注册表实例
_engine_registry: Optional[EngineRegistry] = None


def get_engine_registry() -> EngineRegistry:
    """获取全局引擎注册表实例"""
    global _engine_registry
    if _engine_registry is None:
        _engine_registry = EngineRegistry()
    return _engine_registry


def register_engine(task_type: TaskType, engine: ComputationEngine) -> None:
    """注册计算引擎的便捷函数"""
    get_engine_registry().register_engine(task_type, engine)