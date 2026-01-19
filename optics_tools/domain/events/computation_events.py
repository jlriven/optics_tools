"""
计算事件定义
"""
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from ..entities.computation_result import ComputationResult


class ComputationEvent:
    """计算事件基类"""
    
    def __init__(
        self,
        event_type: str,
        task_id: UUID,
        timestamp: Optional[datetime] = None,
        data: Optional[Dict[str, Any]] = None
    ):
        self.event_type = event_type
        self.task_id = task_id
        self.timestamp = timestamp or datetime.utcnow()
        self.data = data or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "event_type": self.event_type,
            "task_id": str(self.task_id),
            "timestamp": self.timestamp.isoformat(),
            "data": self.data
        }


class ComputationStartedEvent(ComputationEvent):
    """计算开始事件"""
    
    def __init__(self, task_id: UUID, computation_type: str):
        super().__init__(
            event_type="computation_started",
            task_id=task_id,
            data={
                "computation_type": computation_type
            }
        )


class ComputationCompletedEvent(ComputationEvent):
    """计算完成事件"""
    
    def __init__(self, task_id: UUID, result: ComputationResult):
        super().__init__(
            event_type="computation_completed",
            task_id=task_id,
            data={
                "result_id": str(result.id),
                "result_type": result.result_type.value,
                "computation_time": result.computation_time,
                "success": result.computation_time is not None
            }
        )
        self.result = result


class ComputationFailedEvent(ComputationEvent):
    """计算失败事件"""
    
    def __init__(self, task_id: UUID, error_message: str, computation_type: str):
        super().__init__(
            event_type="computation_failed",
            task_id=task_id,
            data={
                "error_message": error_message,
                "computation_type": computation_type
            }
        )
        self.error_message = error_message


class ComputationProgressEvent(ComputationEvent):
    """计算进度事件"""
    
    def __init__(self, task_id: UUID, progress: float, message: Optional[str] = None):
        super().__init__(
            event_type="computation_progress",
            task_id=task_id,
            data={
                "progress": progress,
                "message": message
            }
        )
        self.progress = progress


class ComputationCancelledEvent(ComputationEvent):
    """计算取消事件"""
    
    def __init__(self, task_id: UUID, reason: Optional[str] = None):
        super().__init__(
            event_type="computation_cancelled",
            task_id=task_id,
            data={
                "reason": reason
            }
        )


class ResultCreatedEvent(ComputationEvent):
    """结果创建事件"""
    
    def __init__(self, result: ComputationResult):
        super().__init__(
            event_type="result_created",
            task_id=result.task_id,
            data={
                "result_id": str(result.id),
                "result_type": result.result_type.value,
                "has_visual_data": result.has_visual_data(),
                "has_array_data": result.has_array_data()
            }
        )
        self.result = result


class ResultUpdatedEvent(ComputationEvent):
    """结果更新事件"""
    
    def __init__(self, result: ComputationResult, updated_fields: Dict[str, Any]):
        super().__init__(
            event_type="result_updated",
            task_id=result.task_id,
            data={
                "result_id": str(result.id),
                "result_type": result.result_type.value,
                "updated_fields": updated_fields
            }
        )
        self.result = result
        self.updated_fields = updated_fields