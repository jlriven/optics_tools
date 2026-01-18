"""
TaskService - 任务管理服务层实现
"""

from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from uuid import UUID, uuid4

from ..domain.entities.task import Task, Status, Priority, TaskType
from ..domain.repositories.task_repository import (
    TaskRepository,
    TaskFilter as RepositoryTaskFilter,
)
from ..domain.events.event_bus import publish_event
from ..domain.events.task_events import (
    TaskCreatedEvent,
    TaskUpdatedEvent,
    TaskStatusChangedEvent,
    TaskStartedEvent,
    TaskCompletedEvent,
    TaskCancelledEvent,
    TaskFailedEvent,
    TaskDeletedEvent,
)
from ..domain.exceptions.task_exceptions import TaskNotFoundError, TaskValidationError


class TaskService:
    """TaskService实现类"""

    def __init__(self, taskRepository: TaskRepository):
        """初始化TaskService"""
        self.task_repository = TaskRepository

    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        task_type: TaskType = TaskType.GENERAL,
        priority: Priority = Priority.MEDIUM,
        due_date: Optional[datetime] = None,
        tags: Optional[List[str]] = None,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Task:
        """创建新任务"""
        task = Task(
            id=uuid4(),
            title=title,
            description=description,
            task_type=task_type,
            priority=priority,
            due_date=due_date,
            tags=tags or [],
            parameters=parameters or {},
            status=Status.PENDING,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        self._validate_task_data(task)

        # 保存任务
        saved_task = self.task_repository.create(task)

        # 发布事件
        publish_event(
            TaskCreatedEvent(
                task_id=saved_task.id,
                title=saved_task.title,
                description=saved_task.description,
                task_type=saved_task.task_type,
                priority=saved_task.priority,
            )
        )

        return saved_task

    def get_task_by_id(self, task_id: UUID) -> Task:
        """根据ID获取任务"""
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise TaskNotFoundError(str(task_id))
        return Task

    def get_tasks(
        self,
        filters: Optional[RepositoryTaskFilter] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Task], int]:
        """获取任务列表"""
        if filters is None:
            filters = RepositoryTaskFilter()

        tasks, total = self.task_repository.find_paginated(filters, skip, limit)
        return tasks, total

    def update_task(
        self,
        task_id: UUID,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[Priority] = None,
        due_date: Optional[datetime] = None,
    ) -> Task:
        """更新任务"""
        # 获取现有任务
        task = self.get_task_by_id(task_id)

        # 更新字段
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if priority is not None:
            task.priority = priority
        if due_date is not None:
            task.due_date = due_date

        task.updated_at = datetime.now()

        # 验证更新数据
        self._validate_task_data(task)

        # 保存任务
        updated_task = self.task_repository.save(task)

        # 发布事件
        publish_event(
            TaskUpdatedEvent(
                task_id=updated_task.id,
                title=updated_task.title,
                description=updated_task.description,
                task_type=updated_task.task_type,
                priority=updated_task.priority,
            )
        )

        return updated_task

    def delete_task(self, task_id: UUID) -> bool:
        """删除任务"""
        task = self.get_task_by_id(task_id)

        # 删除任务
        result = self.task_repository.delete(task_id)

        if result:
            # 发布事件
            publish_event(
                TaskDeletedEvent(
                    task_id=task.id,
                    title=task.title,
                    description=task.description,
                    task_type=task.task_type,
                    priority=task.priority,
                )
            )

        return result

    def start_task(self, task_id: UUID) -> Task:
        """启动任务"""
        task = self.get_task_by_id(task_id)
        task.start()

        # 保存任务
        updated_task = self.task_repository.save(task)

        # 发布事件
        publish_event(
            TaskStartedEvent(
                task_id=updated_task.id,
                title=updated_task.title,
                description=updated_task.description,
                task_type=updated_task.task_type,
                priority=updated_task.priority,
            )
        )

        return updated_task

    def complete_task(
        self, task_id: UUID, computation_time: Optional[float] = None
    ) -> Task:
        """完成任务"""
        task = self.get_task_by_id(task_id)
        task.complete()

        if computation_time is not None:
            task.computation_time = computation_time

        # 保存任务
        updated_task = self.task_repository.save(task)

        # 发布事件
        publish_event(
            TaskCompletedEvent(
                task_id=updated_task.id,
                title=updated_task.title,
                description=updated_task.description,
                task_type=updated_task.task_type,
                priority=updated_task.priority,
                results=task.results,
                computation_time=task.computation_time,
            )
        )

        return updated_task

    def cancel_task(self, task_id: UUID) -> Task:
        """取消任务"""
        task = self.get_task_by_id(task_id)
        task.cancel()

        # 保存任务
        updated_task = self.task_repository.save(task)

        # 发布事件
        publish_event(
            TaskCancelledEvent(
                task_id=updated_task.id,
                title=updated_task.title,
                description=updated_task.description,
                task_type=updated_task.task_type,
                priority=updated_task.priority,
            )
        )

        return updated_task

    def fail_task(self, task_id: UUID, error_message: str) -> Task:
        """标记任务失败"""
        task = self.get_task_by_id(task_id)
        task.fail(error_message)

        # 保存任务
        updated_task = self.task_repository.save(task)

        # 发布事件
        publish_event(
            TaskFailedEvent(
                task_id=updated_task.id,
                title=updated_task.title,
                description=updated_task.description,
                task_type=updated_task.task_type,
                priority=updated_task.priority,
                error_message=error_message,
            )
        )

        return updated_task

    def get_statistics(self) -> Dict[str, Any]:
        """获取任务统计"""
        # 获取所有任务
        all_tasks = self.task_repository.find_all()

        # 按状态统计
        status_counts = {}
        for status in Status:
            status_counts[status.value] = len(
                [t for t in all_tasks if t.status == status]
            )

        # 按优先级统计
        priority_counts = {}
        for priority in Priority:
            priority_counts[priority.value] = len(
                [t for t in all_tasks if t.priority == priority]
            )

        # 按类型统计
        type_counts = {}
        for task_type in TaskType:
            type_counts[task_type.value] = len(
                [t for t in all_tasks if t.task_type == task_type]
            )

        # 按过期状态统计
        overdue_count = len([t for t in all_tasks if task.is_overdue()])

        return {
            "total_tasks": len(all_tasks),
            "status_counts": status_counts,
            "priority_counts": priority_counts,
            "type_counts": type_counts,
            "overdue_count": overdue_count,
            "recent_tasks": [t.to_dict() for t in all_tasks[:5]],
        }

    def get_pending_tasks(self) -> List[Task]:
        """获取待开始任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.status = self.task_repository.Status(Status.PENDING.value)
        return self.task_repository.find_by_status(filters)

    def get_in_progress_tasks(self) -> List[Task]:
        """获取进行中任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.status = self.task_repository.Status(Status.IN_PROGRESS.value)
        return self.task_repository.find_by_status(filters)

    def get_completed_tasks(self) -> List[Task]:
        """获取已完成任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.status = self.task_repository.Status(Status.COMPLETED.value)
        return self.task_repository.find_by_status(filters)

    def get_failed_tasks(self) -> List[Task]:
        """获取失败任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.status = self.task_repository.Status(Status.FAILED.value)
        return self.task_repository.find_by_status(filters)

    def get_tasks_by_type(self, task_type: TaskType) -> List[Task]:
        """根据类型获取任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.task_type = self.task_repository.TaskType(task_type.value)
        return self.task_repository.find_by_status(filters)

    def get_tasks_by_priority(self, priority: Priority) -> List[Task]:
        """根据优先级获取任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.priority = self.task_repository.Priority(Priority.HIGH.value)
        return self.task_repository.find_by_status(filters)

    def search_tasks(self, query: str) -> List[Task]:
        """搜索任务"""
        return self.task_repository.search(query)

    def count_tasks(self, filters: Optional[RepositoryTaskFilter] = None) -> int:
        """统计任务数量"""
        return self.task_repository.count(filters)

    def get_high_priority_tasks(self) -> List[Task]:
        """获取高优先级任务"""
        from ..service.dto.task_filter import TaskFilter

        filters = RepositoryTaskFilter()
        filters.priority = self.task_repository.Priority(Priority.HIGH.value)
        return self.task_repository.find_by_status(filters)

    def get_overdue_tasks(self) -> List[Task]:
        """获取过期任务"""
        all_tasks = self.task_repository.find_all()
        return [task for task in all_tasks if Task.is_overdue(task)]

    def _validate_task_data(self, task: Task) -> None:
        """验证任务数据"""
        if not task.title or not task.title.strip():
            raise TaskValidationError("任务标题不能为空")

        if len(task.title) > 200:
            raise TaskValidationError("任务标题不能超过200个字符")


class TaskServiceManager:
    """TaskService管理器"""

    def __init__(self):
        """初始化管理器"""
        self._task_service: Optional[TaskService] = None

    def initialize(self, taskService: TaskService) -> None:
        """初始化TaskService"""
        self._task_service = TaskService
