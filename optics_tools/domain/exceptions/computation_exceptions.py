"""
计算相关异常
"""


class ComputationException(Exception):
    """计算基础异常"""
    pass


class ComputationNotFoundError(ComputationException):
    """计算未找到异常"""
    def __init__(self, computation_id: str):
        self.computation_id = computation_id
        super().__init__(f"Computation with ID {computation_id} not found")


class ComputationFailedError(ComputationException):
    """计算失败异常"""
    def __init__(self, message: str):
        super().__init__(f"Computation failed: {message}")


class ComputationTimeoutError(ComputationException):
    """计算超时异常"""
    def __init__(self, timeout: float):
        self.timeout = timeout
        super().__init__(f"Computation timed out after {timeout} seconds")


class ComputationValidationError(ComputationException):
    """计算参数验证异常"""
    def __init__(self, parameter: str, value: str, reason: str):
        self.parameter = parameter
        self.value = value
        self.reason = reason
        super().__init__(f"Invalid parameter {parameter}={value}: {reason}")


class ComputationResourceError(ComputationException):
    """计算资源异常"""
    def __init__(self, resource: str):
        self.resource = resource
        super().__init__(f"Insufficient computational resource: {resource}")


class ComputationEngineNotFoundError(ComputationException):
    """计算引擎未找到异常"""
    def __init__(self, engine_type: str):
        self.engine_type = engine_type
        super().__init__(f"Computation engine for type {engine_type} not found")


class ComputationResultNotFoundError(ComputationException):
    """计算结果未找到异常"""
    def __init__(self, result_id: str):
        self.result_id = result_id
        super().__init__(f"Computation result with ID {result_id} not found")