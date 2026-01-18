"""
扩展点定义
"""
from typing import Dict, Any, List
from abc import ABC, abstractmethod
from uuid import UUID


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
    def after_computation(self, task_id: UUID, result) -> Any:
        """计算后钩子"""
        pass
    
    @abstractmethod
    def on_computation_error(self, task_id: UUID, error: Exception) -> None:
        """计算错误钩子"""
        pass


class VisualizationExtensionPoint(ExtensionPoint):
    """可视化扩展点"""
    
    @abstractmethod
    def generate_plot(self, data: Dict[str, Any], plot_type: str) -> str:
        """生成图表"""
        pass
    
    @abstractmethod
    def get_supported_plot_types(self) -> List[str]:
        """获取支持的图表类型"""
        pass


class ExportExtensionPoint(ExtensionPoint):
    """导出扩展点"""
    
    @abstractmethod
    def export_data(self, data: Dict[str, Any], format: str) -> bytes:
        """导出数据"""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """获取支持的导出格式"""
        pass


class NotificationExtensionPoint(ExtensionPoint):
    """通知扩展点"""
    
    @abstractmethod
    def send_notification(self, message: str, level: str = "info") -> bool:
        """发送通知"""
        pass
    
    @abstractmethod
    def get_supported_levels(self) -> List[str]:
        """获取支持的通知级别"""
        pass