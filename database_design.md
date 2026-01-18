# 数据库模型设计 (科学计算版)

## SQLModel模型定义

### 1. 枚举类型
```python
from enum import Enum
from sqlmodel import SQLModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4
import json

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Status(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"

class TaskType(str, Enum):
    GENERAL = "general"
    SCIENTIFIC = "scientific"
    WAVEFRONT = "wavefront"
    RAY_TRACING = "ray_tracing"
    FFT_ANALYSIS = "fft_analysis"

class ResultType(str, Enum):
    WAVEFRONT_FIELD = "wavefront_field"
    INTENSITY_FIELD = "intensity_field"
    PHASE_FIELD = "phase_field"
    STATISTICS = "statistics"
    VISUALIZATION = "visualization"
```

### 2. 数据库模型
```python
class TaskTable(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: Optional[UUID] = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True
    )
    title: str = Field(max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    task_type: TaskType = Field(default=TaskType.GENERAL)
    priority: Priority = Field(default=Priority.MEDIUM)
    status: Status = Field(default=Status.PENDING)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
    due_date: Optional[datetime] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON string for tags list
    
    # 科学计算字段
    parameters: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    results: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    computation_time: Optional[float] = Field(default=None)
    error_message: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    metadata: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    
    # 索引
    class Config:
        table_args = {
            "sqlite_autoincrement": True,
            "sqlite_create_constraint": True,
            "indexes": [
                ("idx_task_type", "task_type"),
                ("idx_status", "status"),
                ("idx_priority", "priority"),
                ("idx_created_at", "created_at"),
                ("idx_task_type_status", "task_type", "status"),
            ]
        }

class ComputationResultTable(SQLModel, table=True):
    __tablename__ = "computation_results"
    
    id: Optional[UUID] = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True
    )
    task_id: UUID = Field(foreign_key="tasks.id", index=True)
    result_type: ResultType = Field(max_length=50)
    data_path: Optional[str] = Field(max_length=500, default=None)
    metadata: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 统计信息
    computation_time: Optional[float] = Field(default=None)
    rms_error: Optional[float] = Field(default=None)
    pv_error: Optional[float] = Field(default=None)
    strehl_ratio: Optional[float] = Field(default=None)
    
    # 可视化数据 (base64编码)
    wavefront_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    intensity_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    phase_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    psf_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    
    # 数组数据 (存储为JSON或二进制)
    wavefront_data: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    intensity_data: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    phase_data: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    
    class Config:
        table_args = {
            "indexes": [
                ("idx_task_id", "task_id"),
                ("idx_result_type", "result_type"),
                ("idx_created_at", "created_at"),
            ]
        }

class ComputationConfigTable(SQLModel, table=True):
    __tablename__ = "computation_configs"
    
    id: Optional[UUID] = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True
    )
    name: str = Field(max_length=100, nullable=False)
    task_type: TaskType = Field(nullable=False)
    default_parameters: str = Field(sa_column_kwargs={"type": "JSON"}, nullable=False)
    description: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
    
    class Config:
        table_args = {
            "unique_constraints": ["name", "task_type"],
            "indexes": [
                ("idx_task_type", "task_type"),
            ]
        }
```

### 3. 读取模型
```python
class TaskRead(SQLModel):
    id: UUID
    title: str
    description: Optional[str]
    task_type: TaskType
    priority: Priority
    status: Status
    created_at: datetime
    updated_at: datetime
    due_date: Optional[datetime]
    tags: List[str] = Field(default_factory=list)
    
    # 科学计算字段
    parameters: Optional[Dict[str, Any]] = Field(default=None)
    results: Optional[Dict[str, Any]] = Field(default=None)
    computation_time: Optional[float] = Field(default=None)
    error_message: Optional[str] = Field(default=None)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TaskList(SQLModel):
    tasks: List[TaskRead]
    total: int
    page: int
    size: int

class ComputationResultRead(SQLModel):
    id: UUID
    task_id: UUID
    result_type: ResultType
    data_path: Optional[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    
    # 统计信息
    computation_time: Optional[float]
    rms_error: Optional[float]
    pv_error: Optional[float]
    strehl_ratio: Optional[float]
    
    # 可视化数据
    wavefront_plot: Optional[str]
    intensity_plot: Optional[str]
    phase_plot: Optional[str]
    psf_plot: Optional[str]

class WavefrontResultRead(SQLModel):
    """波前计算结果专用读取模型"""
    id: UUID
    task_id: UUID
    computation_time: float
    success: bool
    
    # 统计信息
    rms_error: Optional[float]
    pv_error: Optional[float]
    strehl_ratio: Optional[float]
    
    # 像差分析
    zernike_decomposition: Optional[List[float]]
    aberration_contributions: Optional[Dict[str, float]]
    
    # 可视化数据
    wavefront_plot: Optional[str]
    intensity_plot: Optional[str]
    phase_plot: Optional[str]
    psf_plot: Optional[str]
```

### 4. 创建/更新模型
```python
class TaskCreate(SQLModel):
    title: str = Field(max_length=255, min_length=1)
    description: Optional[str] = None
    task_type: TaskType = TaskType.GENERAL
    priority: Priority = Priority.MEDIUM
    due_date: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)
    
    # 科学计算参数
    parameters: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TaskUpdate(SQLModel):
    title: Optional[str] = Field(default=None, max_length=255, min_length=1)
    description: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None
    due_date: Optional[datetime] = None
    tags: Optional[List[str]] = None
    
    # 科学计算字段
    parameters: Optional[Dict[str, Any]] = None
    results: Optional[Dict[str, Any]] = None
    computation_time: Optional[float] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class TaskStatusUpdate(SQLModel):
    status: Status
    error_message: Optional[str] = None

class ComputationResultCreate(SQLModel):
    task_id: UUID
    result_type: ResultType
    data_path: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # 统计信息
    computation_time: Optional[float] = None
    rms_error: Optional[float] = None
    pv_error: Optional[float] = None
    strehl_ratio: Optional[float] = None
    
    # 可视化数据
    wavefront_plot: Optional[str] = None
    intensity_plot: Optional[str] = None
    phase_plot: Optional[str] = None
    psf_plot: Optional[str] = None
    
    # 数组数据
    wavefront_data: Optional[List[List[float]]] = None
    intensity_data: Optional[List[List[float]]] = None
    phase_data: Optional[List[List[float]]] = None

class ComputationConfigCreate(SQLModel):
    name: str = Field(max_length=100, min_length=1)
    task_type: TaskType
    default_parameters: Dict[str, Any]
    description: Optional[str] = None
```

### 5. 查询过滤器
```python
class TaskFilter(SQLModel):
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    task_type: Optional[TaskType] = None
    tags: Optional[List[str]] = None
    search: Optional[str] = None  # 搜索标题和描述
    
    # 科学计算过滤
    has_parameters: bool = False
    has_results: bool = False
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

class ComputationResultFilter(SQLModel):
    task_id: Optional[UUID] = None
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
```

### 6. 波前计算专用模型
```python
class WavefrontParameters(SQLModel):
    """波前计算参数模型"""
    # 波前参数
    wavelength: float = Field(ge=380, le=780, description="波长 (nm)")
    aperture_diameter: float = Field(gt=0, description="孔径直径 (mm)")
    focal_length: float = Field(gt=0, description="焦距 (mm)")
    
    # 计算参数
    grid_size: int = Field(default=512, ge=64, le=2048, description="网格大小")
    sampling_points: int = Field(default=100, ge=10, description="采样点数")
    propagation_distance: float = Field(default=0, description="传播距离 (mm)")
    
    # 波前像差参数
    zernike_coefficients: List[float] = Field(default_factory=list, description="Zernike系数")
    aberration_types: List[str] = Field(default_factory=list, description="像差类型")
    
    # 计算选项
    include_diffraction: bool = Field(default=True, description="包含衍射")
    include_aberrations: bool = Field(default=True, description="包含像差")
    polarization: str = Field(default="unpolarized", description="偏振状态")
    
    class Config:
        schema_extra = {
            "example": {
                "wavelength": 632.8,
                "aperture_diameter": 10.0,
                "focal_length": 100.0,
                "grid_size": 512,
                "zernike_coefficients": [0.1, -0.05, 0.02, 0.0],
                "include_diffraction": True,
                "include_aberrations": True
            }
        }

class WavefrontResult(SQLModel):
    """波前计算结果模型"""
    # 基础信息
    task_id: UUID
    computation_time: float
    success: bool
    
    # 统计信息
    rms_error: Optional[float] = None
    pv_error: Optional[float] = None
    strehl_ratio: Optional[float] = None
    
    # 像差分析
    zernike_decomposition: Optional[List[float]] = None
    aberration_contributions: Optional[Dict[str, float]] = None
    
    # 可视化数据 (base64编码)
    wavefront_plot: Optional[str] = None
    intensity_plot: Optional[str] = None
    phase_plot: Optional[str] = None
    psf_plot: Optional[str] = None
    
    # 数组数据 (简化存储)
    wavefront_shape: Optional[List[int]] = None  # 数组形状
    intensity_shape: Optional[List[int]] = None
    phase_shape: Optional[List[int]] = None
    
    class Config:
        arbitrary_types_allowed = True

class WavefrontTaskCreate(TaskCreate):
    """波前任务创建模型"""
    task_type: TaskType = TaskType.WAVEFRONT
    parameters: WavefrontParameters

class WavefrontTaskUpdate(TaskUpdate):
    """波前任务更新模型"""
    parameters: Optional[WavefrontParameters] = None
```

## 数据库配置

### 1. 连接配置
```python
from sqlmodel import create_engine, Session
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///tasks.db")

engine = create_engine(
    DATABASE_URL,
    echo=True,  # 开发环境显示SQL
    connect_args={"check_same_thread": False}  # SQLite特定配置
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db() -> Session:
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 2. 数据库初始化
```python
from sqlmodel import SQLModel

def create_db_and_tables():
    """创建数据库和表"""
    from .models import (
        TaskTable, 
        ComputationResultTable, 
        ComputationConfigTable
    )
    
    SQLModel.metadata.create_all(engine)

def init_default_data():
    """初始化默认数据"""
    from .models import ComputationConfigTable, TaskType
    import json
    
    with Session(engine) as session:
        # 检查是否已有配置
        existing = session.query(ComputationConfigTable).first()
        if existing:
            return
        
        # 创建默认波前计算配置
        wavefront_config = ComputationConfigTable(
            name="默认波前计算",
            task_type=TaskType.WAVEFRONT,
            default_parameters=json.dumps({
                "wavelength": 632.8,
                "aperture_diameter": 10.0,
                "focal_length": 100.0,
                "grid_size": 512,
                "zernike_coefficients": [0.0, 0.0, 0.0, 0.0],
                "include_diffraction": True,
                "include_aberrations": True
            }),
            description="默认的波前衍射计算配置"
        )
        
        session.add(wavefront_config)
        session.commit()
```

## 数据验证和约束

### 1. Pydantic验证器
```python
from pydantic import validator, field_validator
from typing import Union
import numpy as np

class WavefrontParameters(WavefrontParameters):
    @field_validator('wavelength')
    @classmethod
    def validate_wavelength(cls, v):
        if v < 380 or v > 780:
            raise ValueError('波长必须在380-780nm范围内')
        return v
    
    @field_validator('grid_size')
    @classmethod
    def validate_grid_size(cls, v):
        if v not in [64, 128, 256, 512, 1024, 2048]:
            raise ValueError('网格大小必须是2的幂次方')
        return v
    
    @field_validator('zernike_coefficients')
    @classmethod
    def validate_zernike_coeffs(cls, v):
        if len(v) > 15:
            raise ValueError('Zernike系数最多15个')
        return v

class TaskCreate(TaskCreate):
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        if len(v) > 10:
            raise ValueError('最多10个标签')
        return [tag.strip() for tag in v if tag.strip()]
    
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        if v and v <= datetime.utcnow():
            raise ValueError('截止日期必须是未来时间')
        return v
```

### 2. 数据库约束
```python
# 在TaskTable中添加约束
class TaskTable(SQLModel, table=True):
    # ... 其他字段
    
    class Config:
        table_args = {
            "sqlite_autoincrement": True,
            "sqlite_create_constraint": True,
            "indexes": [
                ("idx_task_type", "task_type"),
                ("idx_status", "status"),
                ("idx_priority", "priority"),
                ("idx_created_at", "created_at"),
                ("idx_task_type_status", "task_type", "status"),
            ],
            "check_constraints": [
                "check (computation_time >= 0)",
                "check (priority in ('low', 'medium', 'high'))",
                "check (status in ('pending', 'in_progress', 'paused', 'completed', 'cancelled', 'failed'))",
            ]
        }
```

## 性能优化

### 1. 索引策略
```python
# 复合索引优化
class TaskTable(SQLModel, table=True):
    # ... 字段定义
    
    class Config:
        table_args = {
            "indexes": [
                # 单列索引
                ("idx_task_type", "task_type"),
                ("idx_status", "status"),
                ("idx_priority", "priority"),
                ("idx_created_at", "created_at"),
                
                # 复合索引
                ("idx_type_status", "task_type", "status"),
                ("idx_status_priority", "status", "priority"),
                ("idx_type_created", "task_type", "created_at"),
                ("idx_status_created", "status", "created_at"),
                
                # 科学计算专用索引
                ("idx_comp_time", "computation_time"),
                ("idx_has_params", "parameters"),
                ("idx_has_results", "results"),
            ]
        }
```

### 2. 查询优化
```python
# 批量操作
def bulk_create_tasks(tasks: List[TaskCreate]) -> List[TaskRead]:
    """批量创建任务"""
    db_tasks = [TaskTable(**task.dict()) for task in tasks]
    with Session(engine) as session:
        session.add_all(db_tasks)
        session.commit()
        for task in db_tasks:
            session.refresh(task)
        return [TaskRead.from_orm(task) for task in db_tasks]

# 分页查询优化
def get_tasks_with_pagination(filter: TaskFilter) -> TaskList:
    """分页查询任务"""
    with Session(engine) as session:
        query = session.query(TaskTable)
        
        # 应用过滤条件
        if filter.status:
            query = query.filter(TaskTable.status == filter.status)
        if filter.task_type:
            query = query.filter(TaskTable.task_type == filter.task_type)
        if filter.priority:
            query = query.filter(TaskTable.priority == filter.priority)
        
        # 应用排序
        if filter.order_desc:
            query = query.order_by(getattr(TaskTable, filter.order_by).desc())
        else:
            query = query.order_by(getattr(TaskTable, filter.order_by))
        
        # 获取总数
        total = query.count()
        
        # 应用分页
        tasks = query.offset(filter.skip).limit(filter.limit).all()
        
        return TaskList(
            tasks=[TaskRead.from_orm(task) for task in tasks],
            total=total,
            page=filter.skip // filter.limit + 1,
            size=filter.limit
        )
```

## 数据备份和恢复

### 1. 备份策略
```python
import shutil
from pathlib import Path
import json
from datetime import datetime

def backup_database(backup_dir: str = "backups"):
    """备份数据库"""
    backup_path = Path(backup_dir)
    backup_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_file = Path("tasks.db")
    backup_file = backup_path / f"tasks_backup_{timestamp}.db"
    
    if db_file.exists():
        shutil.copy2(db_file, backup_file)
        return str(backup_file)
    return None

def export_tasks_to_json(filename: str):
    """导出任务数据为JSON"""
    with Session(engine) as session:
        tasks = session.query(TaskTable).all()
        data = [task.dict() for task in tasks]
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

def import_tasks_from_json(filename: str):
    """从JSON导入任务数据"""
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    with Session(engine) as session:
        for task_data in data:
            task = TaskTable(**task_data)
            session.add(task)
        session.commit()
```

## 数据迁移

### 1. Alembic迁移配置
```python
# alembic/env.py
from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlmodel import SQLModel

from ..models import TaskTable, ComputationResultTable, ComputationConfigTable
from ..connection import DATABASE_URL

config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL)

target_metadata = SQLModel.metadata

def run_migrations_online():
    """在线模式运行迁移"""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, 
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

def run_migrations_offline():
    """离线模式运行迁移"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

这个数据库设计专门针对科学计算任务，特别是波前衍射计算，提供了完整的数据模型、验证、优化和备份策略。