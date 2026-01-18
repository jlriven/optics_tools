"""
任务实体
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from .priority import Priority
from .status import Status
from .task_type import TaskType


class Task:
    """任务实体"""

    def __init__(
        self,
        id: UUID,
        title: str,
        description: Optional[str] = None,
        task_type: TaskType = TaskType.GENERAL,
        priority: Priority = Priority.MEDIUM,
        status: Status = Status.PENDING,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        due_date: Optional[datetime] = None,
        tags: Optional[List[str]] = None,
        parameters: Optional[Dict[str, Any]] = None,
        results: Optional[Dict[str, Any]] = None,
        computation_time: Optional[float] = None,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.id = id
        self.title = title
        self.description = description
        self.task_type = task_type
        self.priority = priority
        self.status = status
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.started_at = started_at
        self.completed_at = completed_at
        self.due_date = due_date
        self.tags = tags or []
        self.parameters = parameters or {}
        self.results = results or {}
        self.computation_time = computation_time
        self.error_message = error_message
        self.metadata = metadata or {}

    def update_status(
        self, new_status: Status, error_message: Optional[str] = None
    ) -> bool:
        """更新任务状态"""
        if not self.status.can_transition_to(new_status):
            raise ValueError(f"Cannot transition from {self.status} to {new_status}")

        self.status = new_status
        self.updated_at = datetime.utcnow()

        if error_message:
            self.error_message = error_message

        return True

    def start(self) -> bool:
        """开始任务"""
        if self.status == Status.IN_PROGRESS:
            raise ValueError("Cannot transition from in_progress to in_progress")
        if self.started_at is None:
            self.started_at = datetime.utcnow()
        return self.update_status(Status.IN_PROGRESS)

    def pause(self) -> bool:
        """暂停任务"""
        return self.update_status(Status.PAUSED)

    def resume(self) -> bool:
        """恢复任务"""
        return self.update_status(Status.IN_PROGRESS)

    def complete(self) -> bool:
        """完成任务"""
        if self.completed_at is None:
            self.completed_at = datetime.utcnow()
        return self.update_status(Status.COMPLETED)

    def cancel(self, reason: Optional[str] = None) -> bool:
        """取消任务"""
        if reason:
            self.error_message = reason
        return self.update_status(Status.CANCELLED)

    def fail(self, error_message: str) -> bool:
        """任务失败"""
        return self.update_status(Status.FAILED, error_message)

    def add_tag(self, tag: str) -> None:
        """添加标签"""
        if tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.utcnow()

    def remove_tag(self, tag: str) -> None:
        """移除标签"""
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.utcnow()

    def update_parameters(self, parameters: Dict[str, Any]) -> None:
        """更新任务参数"""
        self.parameters.update(parameters)
        self.updated_at = datetime.utcnow()

    def update_results(self, results: Dict[str, Any]) -> None:
        """更新任务结果"""
        self.results.update(results)
        self.updated_at = datetime.utcnow()

    def set_computation_time(self, computation_time: float) -> None:
        """设置计算时间"""
        self.computation_time = computation_time
        self.updated_at = datetime.utcnow()

    def is_overdue(self) -> bool:
        """检查任务是否过期"""
        if self.due_date is None:
            return False
        return datetime.utcnow() > self.due_date

    def get_duration(self) -> Optional[float]:
        """获取任务持续时间（秒）"""
        if self.status.is_terminal() and self.started_at:
            duration = (self.completed_at - self.started_at) if self.completed_at else (datetime.utcnow() - self.started_at)
            return duration.total_seconds()
        elif self.status.is_terminal() and self.created_at:
            duration = self.updated_at - self.created_at
            return duration.total_seconds()
        return None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description,
            "task_type": self.task_type.value,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat()
            if self.completed_at
            else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "tags": self.tags,
            "parameters": self.parameters,
            "results": self.results,
            "computation_time": self.computation_time,
            "error_message": self.error_message,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        """从字典创建任务"""
        return cls(
            id=UUID(data["id"]),
            title=data["title"],
            description=data.get("description"),
            task_type=TaskType(data["task_type"]),
            priority=Priority(data["priority"]),
            status=Status(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            started_at=datetime.fromisoformat(data["started_at"])
            if data.get("started_at")
            else None,
            completed_at=datetime.fromisoformat(data["completed_at"])
            if data.get("completed_at")
            else None,
            due_date=datetime.fromisoformat(data["due_date"])
            if data.get("due_date")
            else None,
            tags=data.get("tags", []),
            parameters=data.get("parameters", {}),
            results=data.get("results", {}),
            computation_time=data.get("computation_time"),
            error_message=data.get("error_message"),
            metadata=data.get("metadata", {}),
        )

    def __str__(self) -> str:
        return f"Task(id={self.id}, title='{self.title}', status={self.status.value})"

    def __repr__(self) -> str:
        return self.__str__()
