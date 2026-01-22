"""
计算结果仓储接口
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from ..entities.computation_result import ComputationResult, ResultType


@dataclass
class ComputationResultFilter:
    """计算结果过滤器"""
    task_id: Optional[UUID] = None
    result_type: Optional[ResultType] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    computation_time_min: Optional[float] = None
    computation_time_max: Optional[float] = None
    rms_error_min: Optional[float] = None
    rms_error_max: Optional[float] = None
    order_by: Optional[str] = None
    order_desc: Optional[bool] = False


class ResultRepository(ABC):
    """计算结果仓储接口"""
    
    @abstractmethod
    def create(self, result: ComputationResult) -> ComputationResult:
        """创建计算结果"""
        pass
    
    @abstractmethod
    def find_by_id(self, result_id: UUID) -> Optional[ComputationResult]:
        """根据ID查找结果"""
        pass
    
    @abstractmethod
    def find_by_task_id(self, task_id: UUID) -> List[ComputationResult]:
        """根据任务ID查找结果"""
        pass
    
    @abstractmethod
    def find_all(self, filters: Optional[ComputationResultFilter] = None) -> List[ComputationResult]:
        """查找所有结果"""
        pass
    
    @abstractmethod
    def find_paginated(self, filters: Optional[ComputationResultFilter] = None,
                      skip: int = 0, limit: int = 100) -> tuple[List[ComputationResult], int]:
        """分页查找结果"""
        pass
    
    @abstractmethod
    def update(self, result: ComputationResult) -> ComputationResult:
        """更新结果"""
        pass
    
    @abstractmethod
    def delete(self, result_id: UUID) -> bool:
        """删除结果"""
        pass
    
    @abstractmethod
    def delete_by_task_id(self, task_id: UUID) -> bool:
        """根据任务ID删除结果"""
        pass
    
    @abstractmethod
    def count(self, filters: Optional[ComputationResultFilter] = None) -> int:
        """统计结果数量"""
        pass
    
    @abstractmethod
    def find_by_type(self, result_type: str) -> List[ComputationResult]:
        """根据结果类型查找"""
        pass