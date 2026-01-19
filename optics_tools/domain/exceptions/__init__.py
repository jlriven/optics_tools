"""
异常模块
"""
from .task_exceptions import (
    TaskException,
    TaskNotFoundError,
    TaskAlreadyExistsError,
    InvalidTaskStatusTransitionError,
    TaskValidationError,
    TaskAlreadyCompletedError,
    TaskNotRunningError,
    TaskOverdueError
)
from .computation_exceptions import (
    ComputationException,
    ComputationNotFoundError,
    ComputationFailedError,
    ComputationTimeoutError,
    ComputationValidationError,
    ComputationResourceError,
    ComputationEngineNotFoundError,
    ComputationResultNotFoundError
)

__all__ = [
    # 任务异常
    "TaskException",
    "TaskNotFoundError", 
    "TaskAlreadyExistsError",
    "InvalidTaskStatusTransitionError",
    "TaskValidationError",
    "TaskAlreadyCompletedError",
    "TaskNotRunningError",
    "TaskOverdueError",
    # 计算异常
    "ComputationException",
    "ComputationNotFoundError",
    "ComputationFailedError", 
    "ComputationTimeoutError",
    "ComputationValidationError",
    "ComputationResourceError",
    "ComputationEngineNotFoundError",
    "ComputationResultNotFoundError"
]