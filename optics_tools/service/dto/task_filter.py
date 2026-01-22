"""
任务过滤器DTO
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from ...domain.entities.status import Status
from ...domain.entities.priority import Priority
from ...domain.entities.task_type import TaskType


class TaskFilter(BaseModel):
    """任务过滤器"""
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    task_type: Optional[TaskType] = None
    tags: Optional[List[str]] = None
    search: Optional[str] = None  # 搜索标题和描述
    
    # 科学计算过滤
    has_parameters: Optional[bool] = None
    has_results: Optional[bool] = None
    computation_time_min: Optional[float] = None
    computation_time_max: Optional[float] = None
    
    # 时间过滤
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    updated_after: Optional[datetime] = None
    updated_before: Optional[datetime] = None
    completed_after: Optional[datetime] = None
    completed_before: Optional[datetime] = None
    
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