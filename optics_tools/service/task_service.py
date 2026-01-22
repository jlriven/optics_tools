"""
TaskService - 任务管理服务层实现
"""

from typing import Dict, Any, List, Optional, Tuple, Union
from datetime import datetime, timezone
from datetime import datetime
from uuid import UUID, uuid4

from ..domain.entities.task import Task, Status, Priority, TaskType
from ..service.dto.task_filter import TaskFilter as ServiceTaskFilter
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
    TaskPausedEvent,
    TaskResumedEvent,
)
from ..domain.exceptions.task_exceptions import TaskNotFoundError, TaskValidationError


class TaskService:
    """TaskService实现类"""

    def __init__(self, taskRepository: TaskRepository):
        """初始化TaskService"""
        self.task_repository = taskRepository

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
        # Validate basic data first
        if not title or not title.strip():
            raise TaskValidationError("Title is required")
        
        if len(title) > 200:
            raise TaskValidationError("Title too long")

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
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )

        # Validate full task data
        self._validate_task_data(task)

        # 保存任务
        saved_task = self.task_repository.create(task)

        # 发布事件
        publish_event(TaskCreatedEvent(saved_task))

        return saved_task

    def get_task_by_id(self, task_id: UUID) -> Task:
        """根据ID获取任务"""
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise TaskNotFoundError(str(task_id))
        return task

    def get_tasks(
        self,
        filters: Optional[Union[RepositoryTaskFilter, ServiceTaskFilter]] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Task], int]:
        """获取任务列表"""
        # Convert ServiceTaskFilter to RepositoryTaskFilter if needed
        if filters is None:
            repository_filters = RepositoryTaskFilter()
        elif isinstance(filters, ServiceTaskFilter):
            # Convert from service DTO to domain filter
            # Convert enums to strings for repository filter
            # Handle both enum objects and string values
            status_str = filters.status.value if filters.status and hasattr(filters.status, 'value') else filters.status
            priority_str = filters.priority.value if filters.priority and hasattr(filters.priority, 'value') else filters.priority
            task_type_str = filters.task_type.value if filters.task_type and hasattr(filters.task_type, 'value') else filters.task_type
            
            repository_filters = RepositoryTaskFilter(
                status=status_str,
                priority=priority_str,
                task_type=task_type_str,
                tags=filters.tags,
                search_query=getattr(filters, 'search', None),  # Handle both 'search' and 'search_query'
                has_parameters=filters.has_parameters,
                has_results=filters.has_results,
                computation_time_min=filters.computation_time_min,
                computation_time_max=filters.computation_time_max,
                created_after=filters.created_after,
                created_before=filters.created_before,
                updated_after=filters.updated_after,
                updated_before=filters.updated_before,
                completed_after=filters.completed_after,
                completed_before=filters.completed_before,
                order_by=filters.order_by,
                order_desc=filters.order_desc,
            )
        else:
            repository_filters = filters

        tasks, total = self.task_repository.find_paginated(repository_filters, skip, limit)
        return tasks, total

    def update_task(
        self,
        task_id: UUID,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[Priority] = None,
        due_date: Optional[datetime] = None,
        tags: Optional[List[str]] = None,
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
        if tags is not None:
            task.tags = tags

        task._updated_at = datetime.now()
        
        # 验证更新数据
        self._validate_task_data(task)
        
        # 保存任务
        updated_task = self.task_repository.update(task)

        # 发布事件
        updated_fields = {}
        if title is not None:
            updated_fields["title"] = title
        if description is not None:
            updated_fields["description"] = description
        if priority is not None:
            updated_fields["priority"] = priority
        
        publish_event(TaskUpdatedEvent(updated_task, updated_fields))

        return updated_task

    def delete_task(self, task_id: UUID) -> bool:
        """删除任务"""
        task = self.get_task_by_id(task_id)

        # 删除任务
        result = self.task_repository.delete(task_id)

        if result:
            # 发布事件
            publish_event(TaskDeletedEvent(task))

        return result

    def start_task(self, task_id: UUID) -> Task:
        """启动任务"""
        task = self.get_task_by_id(task_id)
        task.start()

        # 保存任务
        updated_task = self.task_repository.update(task)

        # 发布事件
        publish_event(TaskStartedEvent(updated_task))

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
        updated_task = self.task_repository.update(task)

        # 发布事件
        duration = task.get_duration() if hasattr(task, 'get_duration') else None
        publish_event(TaskCompletedEvent(updated_task, duration))

        return updated_task
    
    def get_task_statistics(self) -> Dict[str, Any]:
        """获取任务统计信息"""
        # 按状态统计
        status_counts = {}
        for status in Status:
            status_tasks = self.task_repository.find_by_status(status.value)
            status_counts[status.value] = len(status_tasks)
        
        # 按类型统计
        type_counts = {}
        for task_type in TaskType:
            type_tasks = self.task_repository.find_by_type(task_type.value)
            type_counts[task_type.value] = len(type_tasks)
        
        # 按优先级统计
        priority_counts = {}
        all_tasks = self.task_repository.find_all()
        for priority in Priority:
            priority_tasks = [t for t in all_tasks if t.priority == priority]
            priority_counts[priority.value] = len(priority_tasks)
        
        return {
            "by_status": status_counts,
            "by_type": type_counts,
            "by_priority": priority_counts,
            "total_tasks": len(all_tasks),
        }
    
    def cancel_task(self, task_id: UUID, reason: Optional[str] = None) -> Task:
        """取消任务"""
        task = self.get_task_by_id(task_id)
        task.cancel(reason)

        # 保存任务
        updated_task = self.task_repository.update(task)

        # 发布事件
        publish_event(TaskCancelledEvent(updated_task))

        return updated_task

    def pause_task(self, task_id: UUID) -> Task:
        """暂停任务"""
        task = self.get_task_by_id(task_id)
        task.pause()

        # 保存任务
        updated_task = self.task_repository.update(task)

        # 发布事件
        publish_event(TaskPausedEvent(updated_task))

        return updated_task

    def resume_task(self, task_id: UUID) -> Task:
        """恢复任务"""
        task = self.get_task_by_id(task_id)
        task.resume()

        # 保存任务
        updated_task = self.task_repository.update(task)

        # 发布事件
        publish_event(TaskResumedEvent(updated_task))

        return updated_task

    def fail_task(self, task_id: UUID, error_message: str) -> Task:
        """标记任务失败"""
        task = self.get_task_by_id(task_id)
        task.fail(error_message)

        # 保存任务
        updated_task = self.task_repository.update(task)

        # 发布事件
        publish_event(TaskFailedEvent(updated_task, error_message))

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
        overdue_count = len([t for t in all_tasks if t.is_overdue()])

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
        return self.task_repository.find_by_status(Status.PENDING.value)

    def get_in_progress_tasks(self) -> List[Task]:
        """获取进行中任务"""
        return self.task_repository.find_by_status(Status.IN_PROGRESS.value)

    def get_completed_tasks(self) -> List[Task]:
        """获取已完成任务"""
        return self.task_repository.find_by_status(Status.COMPLETED.value)

    def get_failed_tasks(self) -> List[Task]:
        """获取失败任务"""
        return self.task_repository.find_by_status(Status.FAILED.value)

    def get_tasks_by_type(self, task_type: TaskType) -> List[Task]:
        """根据类型获取任务"""
        return self.task_repository.find_by_type(task_type.value)

    def get_tasks_by_priority(self, priority: Priority) -> List[Task]:
        """根据优先级获取任务"""
        all_tasks = self.task_repository.find_all()
        return [task for task in all_tasks if task.priority == priority]

    def search_tasks(self, query: str) -> List[Task]:
        """搜索任务"""
        return self.task_repository.search(query)

    def count_tasks(self, filters: Optional[RepositoryTaskFilter] = None) -> int:
        """统计任务数量"""
        return self.task_repository.count(filters)

    def get_high_priority_tasks(self) -> List[Task]:
        """获取高优先级任务"""
        all_tasks = self.task_repository.find_all()
        return [task for task in all_tasks if task.priority == Priority.HIGH]

    def get_overdue_tasks(self) -> List[Task]:
        """获取过期任务"""
        all_tasks = self.task_repository.find_all()
        return [task for task in all_tasks if Task.is_overdue(task)]

    def _validate_task_data(self, task: Task) -> None:
        """验证任务数据"""
        if not task.title or not task.title.strip():
            raise TaskValidationError("Task title cannot be empty")
        
        if len(task.title) > 200:
            raise TaskValidationError("任务标题不能超过200个字符")
        
        if len(task.tags) > 10:
            raise TaskValidationError("Maximum 10 tags allowed")
        
        if task.due_date:
            # Ensure both datetimes are timezone-aware for comparison
            due_date = task.due_date
            created_at = task.created_at
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=timezone.utc)
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            
            if due_date < created_at:
                raise TaskValidationError("Due date must be in future")

    def get_tasks_by_status(self, status: Status) -> List[Task]:
        """根据状态获取任务列表"""
        return self.task_repository.find_by_status(status.value)

    def get_tasks_by_tags(self, tags: List[str]) -> List[Task]:
        """根据标签获取任务列表"""
        return self.task_repository.find_by_tags(tags)




class TaskServiceManager:
    """TaskService管理器"""

    def __init__(self):
        """初始化管理器"""
        self._task_service: Optional[TaskService] = None

    def initialize(self, taskService: TaskService) -> None:
        """初始化TaskService"""
        self._task_service = taskService
