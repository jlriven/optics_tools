"""
任务相关异常
"""


class TaskException(Exception):
    """任务基础异常"""
    pass


class TaskNotFoundError(TaskException):
    """任务未找到异常"""
    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task with ID {task_id} not found")


class TaskAlreadyExistsError(TaskException):
    """任务已存在异常"""
    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task with ID {task_id} already exists")


class InvalidTaskStatusTransitionError(TaskException):
    """无效的任务状态转换异常"""
    def __init__(self, current_status: str, target_status: str):
        self.current_status = current_status
        self.target_status = target_status
        super().__init__(f"Cannot transition from {current_status} to {target_status}")


class TaskValidationError(TaskException):
    """任务验证异常"""
    def __init__(self, message: str):
        super().__init__(f"Task validation error: {message}")


class TaskAlreadyCompletedError(TaskException):
    """任务已完成异常"""
    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task {task_id} is already completed")


class TaskNotRunningError(TaskException):
    """任务未运行异常"""
    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task {task_id} is not running")


class TaskOverdueError(TaskException):
    """任务过期异常"""
    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task {task_id} is overdue")