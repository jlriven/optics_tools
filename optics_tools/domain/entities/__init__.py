"""
域实体模块
"""
from .task import Task
from .computation_result import ComputationResult
from .priority import Priority
from .status import Status
from .task_type import TaskType
from .result_type import ResultType

__all__ = [
    "Task",
    "ComputationResult", 
    "Priority",
    "Status",
    "TaskType",
    "ResultType"
]