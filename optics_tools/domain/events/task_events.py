"""
任务事件定义
"""
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from ..entities.task import Task
from ..entities.status import Status


class TaskEvent:
    """任务事件基类"""
    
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
    
    def __str__(self) -> str:
        return f"TaskEvent(type={self.event_type}, task_id={self.task_id}, timestamp={self.timestamp})"


class TaskCreatedEvent(TaskEvent):
    """任务创建事件"""
    
    def __init__(self, task: Task):
        super().__init__(
            event_type="task_created",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value,
                "priority": task.priority.value,
                "description": task.description
            }
        )


class TaskStatusChangedEvent(TaskEvent):
    """任务状态改变事件"""
    
    def __init__(self, task: Task, old_status: Status, new_status: Status):
        super().__init__(
            event_type="task_status_changed",
            task_id=task.id,
            data={
                "old_status": old_status.value,
                "new_status": new_status.value,
                "title": task.title
            }
        )
        self.old_status = old_status
        self.new_status = new_status


class TaskStartedEvent(TaskEvent):
    """任务开始事件"""
    
    def __init__(self, task: Task):
        super().__init__(
            event_type="task_started",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value
            }
        )


class TaskCompletedEvent(TaskEvent):
    """任务完成事件"""
    
    def __init__(self, task: Task, duration: Optional[float] = None):
        super().__init__(
            event_type="task_completed",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value,
                "duration": duration,
                "computation_time": task.computation_time
            }
        )
        self.duration = duration


class TaskCancelledEvent(TaskEvent):
    """任务取消事件"""
    
    def __init__(self, task: Task, reason: Optional[str] = None):
        super().__init__(
            event_type="task_cancelled",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value,
                "reason": reason
            }
        )


class TaskFailedEvent(TaskEvent):
    """任务失败事件"""
    
    def __init__(self, task: Task, error_message: str):
        super().__init__(
            event_type="task_failed",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value,
                "error_message": error_message
            }
        )
        self.error_message = error_message


class TaskUpdatedEvent(TaskEvent):
    """任务更新事件"""
    
    def __init__(self, task: Task, updated_fields: Dict[str, Any]):
        super().__init__(
            event_type="task_updated",
            task_id=task.id,
            data={
                "title": task.title,
                "updated_fields": updated_fields
            }
        )
        self.updated_fields = updated_fields


class TaskPausedEvent(TaskEvent):
    """任务暂停事件"""
    
    def __init__(self, task: Task):
        super().__init__(
            event_type="task_paused",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value
            }
        )

class TaskResumedEvent(TaskEvent):
    """任务恢复事件"""
    
    def __init__(self, task: Task):
        super().__init__(
            event_type="task_resumed",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value
            }
        )

class TaskDeletedEvent(TaskEvent):
    """任务删除事件"""
    
    def __init__(self, task: Task):
        super().__init__(
            event_type="task_deleted",
            task_id=task.id,
            data={
                "title": task.title,
                "task_type": task.task_type.value
            }
        )