"""
计算结果过滤器DTO
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from ...domain.entities.result_type import ResultType


class ComputationResultFilter(BaseModel):
    """计算结果过滤器"""
    task_id: Optional[str] = None
    result_type: Optional[ResultType] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    
    # 统计过滤
    computation_time_min: Optional[float] = None
    computation_time_max: Optional[float] = None
    rms_error_min: Optional[float] = None
    rms_error_max: Optional[float] = None
    
    # 分页
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=1000)
    
    # 排序
    order_by: str = Field(default="created_at")
    order_desc: bool = Field(default=False)
    
    class Config:
        """Pydantic配置"""
        validate_assignment = True
        use_enum_values = True