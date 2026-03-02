"""
TaskService管理器
"""

from typing import Optional
from optics_tools.domain.entities.task import Task
from .task_service import TaskService

_task_service_instance: Optional[TaskService] = None


def get_task_service() -> TaskService:
    """获取全局TaskService实例"""
    global _task_service_instance
    if _task_service_instance is None:
        from optics_tools.domain.repositories.task_repository import TaskRepository
        from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
        from optics_tools.infrastructure.database.connection import get_config_manager
        config_manager = get_config_manager()
        task_repo = TaskRepositoryImpl(config_manager)
        _task_service_instance = TaskService(task_repo)
    return _task_service_instance


class TaskServiceManager:
    """TaskService管理器"""

    def __init__(self):
        """初始化管理器"""
        self._task_service: Optional[TaskService] = None
        self._task_repository: Optional[TaskRepository] = None

    def initialize(self, taskService: TaskService) -> None:
        """初始化TaskService"""
        self._task_service = taskService
        self._task_repository = taskService.task_repository if hasattr(taskService, 'task_repository') else None
