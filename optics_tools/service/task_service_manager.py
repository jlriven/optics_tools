"""
TaskService管理器
"""

from typing import Optional

from .task_service import TaskService


def get_task_service() -> TaskService:
    """获取全局TaskService实例"""
    return TaskService()


class TaskServiceManager:
    """TaskService管理器"""

    def __init__(self):
        """初始化管理器"""
        self._task_service: Optional[TaskService] = None

    def initialize(self, taskService: TaskService) -> None:
        """初始化TaskService"""
        self._task_service = TaskService
