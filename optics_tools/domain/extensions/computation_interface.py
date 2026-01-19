"""
计算接口
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, TYPE_CHECKING
from datetime import datetime
from uuid import UUID

from ..entities.task_type import TaskType

if TYPE_CHECKING:
    from ..entities.task import Task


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
    
    def get_parameter_schema(self) -> Dict[str, Any]:
        """获取参数模式"""
        return {}
    
    def get_result_schema(self) -> Dict[str, Any]:
        """获取结果模式"""
        return {}


class ComputationResult:
    """计算结果"""
    
    def __init__(
        self,
        task_id: UUID,
        engine_name: str,
        success: bool,
        computation_time: Optional[float] = None,
        data: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.task_id = task_id
        self.engine_name = engine_name
        self.success = success
        self.computation_time = computation_time
        self.data = data or {}
        self.error_message = error_message
        self.metadata = metadata or {}
        self.created_at = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "task_id": str(self.task_id),
            "engine_name": self.engine_name,
            "success": self.success,
            "computation_time": self.computation_time,
            "data": self.data,
            "error_message": self.error_message,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat()
        }


class ComputationContext:
    """计算上下文"""
    
    def __init__(
        self,
        task_id: UUID,
        parameters: Dict[str, Any],
        working_directory: Optional[str] = None,
        max_memory: Optional[int] = None,
        timeout: Optional[float] = None
    ):
        self.task_id = task_id
        self.parameters = parameters
        self.working_directory = working_directory
        self.max_memory = max_memory
        self.timeout = timeout
        self._progress: float = 0.0
        self._status: str = "pending"
    
    def update_progress(self, progress: float, message: Optional[str] = None) -> None:
        """更新进度"""
        self._progress = max(0.0, min(1.0, progress))
        if message:
            self._status = message
    
    def get_progress(self) -> float:
        """获取当前进度"""
        return self._progress
    
    def get_status(self) -> str:
        """获取当前状态"""
        return self._status


class ExtensionPoint(ABC):
    """扩展点基类"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """扩展点名称"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """扩展点描述"""
        pass
    
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Any:
        """执行扩展逻辑"""
        pass


class TaskExtensionPoint(ExtensionPoint):
    """任务扩展点"""
    
    @abstractmethod
    def before_task_create(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """任务创建前钩子"""
        pass
    
    @abstractmethod
    def after_task_create(self, task) -> None:
        """任务创建后钩子"""
        pass
    
    @abstractmethod
    def before_task_update(self, task, updates: Dict[str, Any]) -> Dict[str, Any]:
        """任务更新前钩子"""
        pass
    
    @abstractmethod
    def after_task_update(self, task) -> None:
        """任务更新后钩子"""
        pass


class ComputationExtensionPoint(ExtensionPoint):
    """计算扩展点"""
    
    @abstractmethod
    def before_computation(self, task_id: UUID, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """计算前钩子"""
        pass
    
    @abstractmethod
    def after_computation(self, task_id: UUID, result: ComputationResult) -> ComputationResult:
        """计算后钩子"""
        pass
    
    @abstractmethod
    def on_computation_error(self, task_id: UUID, error: Exception) -> None:
        """计算错误钩子"""
        pass