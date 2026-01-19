"""
SQLModel数据库模型
"""
from datetime import datetime
from typing import Optional, List
from uuid import UUID, uuid4
from enum import Enum

from sqlmodel import SQLModel, Field
from sqlalchemy import Text, JSON, Column, DateTime
import json


class Priority(str, Enum):
    """任务优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Status(str, Enum):
    """任务状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class TaskType(str, Enum):
    """任务类型"""
    GENERAL = "general"
    SCIENTIFIC = "scientific"
    WAVEFRONT = "wavefront"
    RAY_TRACING = "ray_tracing"
    FFT_ANALYSIS = "fft_analysis"


class ResultType(str, Enum):
    """计算结果类型"""
    WAVEFRONT_FIELD = "wavefront_field"
    INTENSITY_FIELD = "intensity_field"
    PHASE_FIELD = "phase_field"
    STATISTICS = "statistics"
    VISUALIZATION = "visualization"
    RAW_DATA = "raw_data"


class TaskTable(SQLModel, table=True):
    """任务表"""
    __tablename__ = "tasks"
    
    id: Optional[UUID] = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True
    )
    title: str = Field(max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    task_type: TaskType = Field(default=TaskType.GENERAL)
    priority: Priority = Field(default=Priority.MEDIUM)
    status: Status = Field(default=Status.PENDING)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime, onupdate=datetime.utcnow))
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    due_date: Optional[datetime] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON string for tags list
    
    # 科学计算字段
    parameters: Optional[str] = Field(default=None, sa_column=Column(JSON))
    results: Optional[str] = Field(default=None, sa_column=Column(JSON))
    computation_time: Optional[float] = Field(default=None)
    error_message: Optional[str] = Field(default=None, sa_column=Column(Text))
    task_metadata: Optional[str] = Field(default=None, sa_column=Column(JSON))
    
    def get_tags_list(self) -> List[str]:
        """获取标签列表"""
        if self.tags:
            try:
                return json.loads(self.tags)
            except json.JSONDecodeError:
                return []
        return []
    
    def set_tags_list(self, tags: List[str]) -> None:
        """设置标签列表"""
        self.tags = json.dumps(tags) if tags else None
    
    def get_parameters_dict(self) -> dict:
        """获取参数字典"""
        if self.parameters:
            try:
                return json.loads(self.parameters)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_parameters_dict(self, parameters: dict) -> None:
        """设置参数字典"""
        self.parameters = json.dumps(parameters) if parameters else None
    
    def get_results_dict(self) -> dict:
        """获取结果字典"""
        if self.results:
            try:
                return json.loads(self.results)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_results_dict(self, results: dict) -> None:
        """设置结果字典"""
        self.results = json.dumps(results) if results else None
    
    def get_metadata_dict(self) -> dict:
        """获取元数据字典"""
        if self.task_metadata:
            try:
                return json.loads(self.task_metadata)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_metadata_dict(self, metadata: dict) -> None:
        """设置元数据字典"""
        self.task_metadata = json.dumps(metadata) if metadata else None


class ComputationResultTable(SQLModel, table=True):
    """计算结果表"""
    __tablename__ = "computation_results"
    
    id: Optional[UUID] = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True
    )
    task_id: UUID = Field(foreign_key="tasks.id", index=True)
    result_type: ResultType = Field()
    data_path: Optional[str] = Field(default=None, max_length=500)
    task_metadata: Optional[str] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 统计信息
    computation_time: Optional[float] = Field(default=None)
    rms_error: Optional[float] = Field(default=None)
    pv_error: Optional[float] = Field(default=None)
    strehl_ratio: Optional[float] = Field(default=None)
    
    # 可视化数据 (base64编码)
    wavefront_plot: Optional[str] = Field(default=None, sa_column=Column(Text))
    intensity_plot: Optional[str] = Field(default=None, sa_column=Column(Text))
    phase_plot: Optional[str] = Field(default=None, sa_column=Column(Text))
    psf_plot: Optional[str] = Field(default=None, sa_column=Column(Text))
    
    # 数组数据 (存储为JSON)
    wavefront_data: Optional[str] = Field(default=None, sa_column=Column(JSON))
    intensity_data: Optional[str] = Field(default=None, sa_column=Column(JSON))
    phase_data: Optional[str] = Field(default=None, sa_column=Column(JSON))
    
    def get_metadata_dict(self) -> dict:
        """获取元数据字典"""
        if self.task_metadata:
            try:
                return json.loads(self.task_metadata)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_metadata_dict(self, metadata: dict) -> None:
        """设置元数据字典"""
        self.task_metadata = json.dumps(metadata) if metadata else None
    
    def get_wavefront_data_list(self) -> List[List[float]]:
        """获取波前数据列表"""
        if self.wavefront_data:
            try:
                return json.loads(self.wavefront_data)
            except json.JSONDecodeError:
                return []
        return []
    
    def set_wavefront_data_list(self, data: List[List[float]]) -> None:
        """设置波前数据列表"""
        self.wavefront_data = json.dumps(data) if data else None
    
    def get_intensity_data_list(self) -> List[List[float]]:
        """获取强度数据列表"""
        if self.intensity_data:
            try:
                return json.loads(self.intensity_data)
            except json.JSONDecodeError:
                return []
        return []
    
    def set_intensity_data_list(self, data: List[List[float]]) -> None:
        """设置强度数据列表"""
        self.intensity_data = json.dumps(data) if data else None
    
    def get_phase_data_list(self) -> List[List[float]]:
        """获取相位数据列表"""
        if self.phase_data:
            try:
                return json.loads(self.phase_data)
            except json.JSONDecodeError:
                return []
        return []
    
    def set_phase_data_list(self, data: List[List[float]]) -> None:
        """设置相位数据列表"""
        self.phase_data = json.dumps(data) if data else None


class ComputationConfigTable(SQLModel, table=True):
    """计算配置表"""
    __tablename__ = "computation_configs"
    
    id: Optional[UUID] = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True
    )
    name: str = Field(max_length=100)
    task_type: TaskType = Field()
    default_parameters: str = Field(sa_column=Column(JSON))
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime, onupdate=datetime.utcnow))
    
    def get_default_parameters_dict(self) -> dict:
        """获取默认参数字典"""
        if self.default_parameters:
            try:
                return json.loads(self.default_parameters)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def set_default_parameters_dict(self, parameters: dict) -> None:
        """设置默认参数字典"""
        self.default_parameters = json.dumps(parameters) if parameters else None