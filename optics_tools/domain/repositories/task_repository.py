"""
任务仓储接口
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from ..entities.task import Task
from ..entities.status import Status
from ..entities.priority import Priority
from ..entities.task_type import TaskType


class TaskFilter:
    """任务过滤器（临时定义，稍后会移到service层）"""
    def __init__(self, status: Optional[str] = None, task_type: Optional[str] = None, 
                 priority: Optional[str] = None, tags: Optional[List[str]] = None,
                 search_query: Optional[str] = None, order_by: str = "created_at", 
                 order_desc: bool = False, has_parameters: Optional[bool] = None,
                 has_results: Optional[bool] = None, computation_time_min: Optional[float] = None,
                 computation_time_max: Optional[float] = None, created_after: Optional[datetime] = None,
                 created_before: Optional[datetime] = None, updated_after: Optional[datetime] = None,
                 updated_before: Optional[datetime] = None, completed_after: Optional[datetime] = None,
                 completed_before: Optional[datetime] = None):
        self.status = status
        self.task_type = task_type
        self.priority = priority
        self.tags = tags
        self.search_query = search_query
        self.order_by = order_by
        self.order_desc = order_desc
        self.has_parameters = has_parameters
        self.has_results = has_results
        self.computation_time_min = computation_time_min
        self.computation_time_max = computation_time_max
        self.created_after = created_after
        self.created_before = created_before
        self.updated_after = updated_after
        self.updated_before = updated_before
        self.completed_after = completed_after
        self.completed_before = completed_before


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
    def find_by_priority(self, priority: str) -> List[Task]:
        """根据优先级查找任务"""
        pass

    @abstractmethod
    def search(self, query: str) -> List[Task]:
        """搜索任务"""
        pass