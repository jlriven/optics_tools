"""
任务仓储接口
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities.task import Task


class TaskFilter:
    """任务过滤器（临时定义，稍后会移到service层）"""
    pass


class TaskRepository(ABC):
    """任务仓储接口"""
    
    @abstractmethod
    def create(self, task: Task) -> Task:
        """创建任务"""
        pass
    
    @abstractmethod
    def find_by_id(self, task_id: UUID) -> Optional[Task]:
        """根据ID查找任务"""
        pass
    
    @abstractmethod
    def find_all(self, filters: Optional[TaskFilter] = None) -> List[Task]:
        """查找所有任务"""
        pass
    
    @abstractmethod
    def find_paginated(self, filters: Optional[TaskFilter] = None, 
                      skip: int = 0, limit: int = 100) -> tuple[List[Task], int]:
        """分页查找任务"""
        pass
    
    @abstractmethod
    def update(self, task: Task) -> Task:
        """更新任务"""
        pass
    
    @abstractmethod
    def delete(self, task_id: UUID) -> bool:
        """删除任务"""
        pass
    
    @abstractmethod
    def count(self, filters: Optional[TaskFilter] = None) -> int:
        """统计任务数量"""
        pass
    
    @abstractmethod
    def find_by_status(self, status: str) -> List[Task]:
        """根据状态查找任务"""
        pass
    
    @abstractmethod
    def find_by_type(self, task_type: str) -> List[Task]:
        """根据类型查找任务"""
        pass
    
    @abstractmethod
    def find_by_tags(self, tags: List[str]) -> List[Task]:
        """根据标签查找任务"""
        pass
    
    @abstractmethod
    def search(self, query: str) -> List[Task]:
        """搜索任务"""
        pass