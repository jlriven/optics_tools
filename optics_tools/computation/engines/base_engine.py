"""
计算引擎基类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, TYPE_CHECKING

from ...domain.entities.task_type import TaskType

if TYPE_CHECKING:
    from ...domain.extensions.computation_interface import ComputationResult


class ComputationEngine(ABC):
    """计算引擎基类"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """引擎名称"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """引擎版本"""
        pass
    
    @property
    @abstractmethod
    def supported_task_types(self) -> List[TaskType]:
        """支持的任务类型"""
        pass
    
    @property
    def description(self) -> str:
        """引擎描述"""
        return f"{self.name} v{self.version}"
    
    @abstractmethod
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """验证计算参数"""
        pass
    
    @abstractmethod
    def estimate_computation_time(self, parameters: Dict[str, Any]) -> float:
        """估算计算时间（秒）"""
        pass
    
    @abstractmethod
    def estimate_memory_usage(self, parameters: Dict[str, Any]) -> int:
        """估算内存使用量（MB）"""
        pass
    
    @abstractmethod
    def compute(
        self, 
        parameters: Dict[str, Any], 
        progress_callback: Optional[callable] = None
    ) -> 'ComputationResult':
        """执行计算"""
        pass
    
    def supports_task_type(self, task_type: TaskType) -> bool:
        """检查是否支持指定的任务类型"""
        return task_type in self.supported_task_types
    
    def get_parameter_schema(self) -> Dict[str, Any]:
        """获取参数模式"""
        return {}
    
    def get_result_schema(self) -> Dict[str, Any]:
        """获取结果模式"""
        return {}
    
    def get_info(self) -> Dict[str, Any]:
        """获取引擎信息"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "supported_task_types": [t.value for t in self.supported_task_types],
            "parameter_schema": self.get_parameter_schema(),
            "result_schema": self.get_result_schema()
        }