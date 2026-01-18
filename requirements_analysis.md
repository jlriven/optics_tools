# 任务管理系统需求分析 (科学计算版)

## 功能需求

### 核心功能
1. **任务管理**
   - 创建任务
   - 查看任务列表
   - 更新任务状态
   - 删除任务
   - 任务详情查询

2. **科学计算任务**
   - 波前衍射计算
   - 参数配置管理
   - 计算结果存储
   - 可视化展示
   - 统计分析 (RMS/PV等)

3. **任务状态管理**
   - 待开始 (PENDING)
   - 进行中 (IN_PROGRESS)
   - 已暂停 (PAUSED)
   - 已完成 (COMPLETED)
   - 已取消 (CANCELLED)
   - 计算失败 (FAILED)

4. **任务类型**
   - 普通任务 (GENERAL)
   - 科学计算任务 (SCIENTIFIC)
   - 波前衍射任务 (WAVEFRONT)

### 科学计算任务示例：波前衍射

#### 1. 任务参数设置
```python
class WavefrontParameters:
    # 波前参数
    wavelength: float          # 波长 (nm)
    aperture_diameter: float   # 孔径直径 (mm)
    focal_length: float        # 焦距 (mm)
    
    # 计算参数
    grid_size: int            # 网格大小
    sampling_points: int      # 采样点数
    propagation_distance: float # 传播距离 (mm)
    
    # 波前像差参数
    zernike_coefficients: List[float]  # Zernike系数
    aberration_types: List[str]        # 像差类型
    
    # 计算选项
    include_diffraction: bool   # 包含衍射
    include_aberrations: bool   # 包含像差
    polarization: str          # 偏振状态
```

#### 2. 任务执行流程
```python
# 1. 设置参数
task = create_task(
    title="波前衍射计算",
    task_type="WAVEFRONT",
    parameters=WavefrontParameters(
        wavelength=632.8,
        aperture_diameter=10.0,
        focal_length=100.0,
        grid_size=512,
        zernike_coefficients=[0.1, -0.05, 0.02]
    )
)

# 2. 提交任务
submit_task(task.id)

# 3. 查询状态
status = get_task_status(task.id)  # IN_PROGRESS

# 4. 获取结果
result = get_task_result(task.id)
```

#### 3. 计算结果数据
```python
class WavefrontResult:
    # 基础信息
    task_id: UUID
    computation_time: float
    success: bool
    
    # 波前数据
    wavefront_field: np.ndarray     # 波前场
    intensity_field: np.ndarray     # 强度场
    phase_field: np.ndarray         # 相位场
    
    # 统计信息
    rms_error: float                # RMS误差
    pv_error: float                 # PV误差
    strehl_ratio: float            # Strehl比
    
    # 像差分析
    zernike_decomposition: List[float]  # Zernike分解
    aberration_contributions: Dict[str, float]  # 像差贡献
    
    # 可视化数据
    wavefront_plot: str             # 波前图 (base64)
    intensity_plot: str            # 强度图 (base64)
    psf_plot: str                   # PSF图 (base64)
```

#### 4. CLI命令示例
```bash
# 创建波前衍射任务
task wavefront create \
    --wavelength 632.8 \
    --aperture 10.0 \
    --focal-length 100.0 \
    --grid-size 512 \
    --zernike "0.1,-0.05,0.02"

# 提交计算
task compute submit <task-id>

# 查询状态
task compute status <task-id>

# 获取结果
task compute result <task-id>

# 显示波前图
task compute plot <task-id> --type wavefront

# 显示统计信息
task compute stats <task-id> --rms --pv --strehl
```

#### 5. GUI界面功能
```python
# Streamlit页面
class WavefrontPage:
    def render_parameter_form(self):
        # 参数设置表单
        st.sidebar.header("计算参数")
        wavelength = st.number_input("波长 (nm)", value=632.8)
        aperture = st.number_input("孔径直径 (mm)", value=10.0)
        # ... 其他参数
    
    def render_visualization(self):
        # 可视化展示
        if self.result:
            col1, col2 = st.columns(2)
            with col1:
                st.image(self.result.wavefront_plot, caption="波前图")
            with col2:
                st.image(self.result.intensity_plot, caption="强度图")
    
    def render_statistics(self):
        # 统计信息
        if self.result:
            st.metric("RMS误差", self.result.rms_error)
            st.metric("PV误差", self.result.pv_error)
            st.metric("Strehl比", self.result.strehl_ratio)
```

### 任务属性扩展
```python
class Task:
    id: UUID
    title: str
    description: Optional[str]
    task_type: TaskType           # 任务类型
    priority: Priority
    status: Status
    created_at: datetime
    updated_at: datetime
    due_date: Optional[datetime]
    tags: List[str]
    
    # 科学计算特有属性
    parameters: Optional[Dict[str, Any]]    # 计算参数
    results: Optional[Dict[str, Any]]       # 计算结果
    computation_time: Optional[float]        # 计算耗时
    error_message: Optional[str]            # 错误信息
```

### 查询和过滤扩展
```python
class TaskFilter:
    # 基础过滤
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    task_type: Optional[TaskType] = None
    tags: Optional[List[str]] = None
    search: Optional[str] = None
    
    # 科学计算过滤
    has_parameters: bool = False
    has_results: bool = False
    computation_time_min: Optional[float] = None
    computation_time_max: Optional[float] = None
    
    # 时间过滤
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    completed_after: Optional[datetime] = None
    completed_before: Optional[datetime] = None
```

## 技术需求

### 技术栈
- **Python 3.8+**
- **SQLModel** (ORM + Pydantic)
- **Typer** (CLI框架)
- **Streamlit** (Web GUI)
- **NumPy** (数值计算)
- **SciPy** (科学计算)
- **Matplotlib/Plotly** (可视化)
- **SQLite** (开发数据库)
- **Alembic** (数据库迁移)

### 科学计算库
```python
# 核心计算库
numpy>=1.21.0
scipy>=1.7.0
matplotlib>=3.5.0
plotly>=5.0.0

# 光学计算库
poppy>=1.0.0          # 光学传播计算
prysm>=0.4.0          # 光学像差分析
zernike>=0.4.0        # Zernike多项式

# 可视化库
seaborn>=0.11.0
bokeh>=2.4.0
```

### 架构要求
- **分层架构**
  - Domain Layer (业务实体)
  - Service Layer (业务逻辑)
  - Computation Layer (科学计算)
  - Infrastructure Layer (数据访问)
  - Presentation Layer (CLI + GUI)

### 计算模块设计
```python
# 计算引擎接口
class ComputationEngine(ABC):
    @abstractmethod
    def compute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        pass

# 波前衍射计算引擎
class WavefrontEngine(ComputationEngine):
    def compute(self, parameters: WavefrontParameters) -> WavefrontResult:
        # 实现波前衍射计算
        pass
    
    def validate_parameters(self, parameters: WavefrontParameters) -> bool:
        # 参数验证
        pass
```

## GUI需求详细分析

### 1. 科学计算页面
```
科学计算模块
├── 波前衍射计算
│   ├── 参数设置面板
│   ├── 计算控制面板
│   ├── 结果可视化面板
│   └── 统计分析面板
├── 计算任务管理
│   ├── 任务列表
│   ├── 任务详情
│   ├── 批量操作
│   └── 历史记录
└── 结果分析
    ├── 波前图展示
    ├── 强度分布图
    ├── 像差分析图
    └── 统计报告
```

### 2. 可视化需求
- **波前图**: 3D波前表面图
- **强度图**: 2D强度分布图
- **PSF图**: 点扩散函数图
- **像差图**: Zernike像差分解图
- **统计图**: RMS/PV趋势图

### 3. 交互设计
- **参数实时预览**: 参数变化时的实时预览
- **计算进度条**: 长时间计算时的进度显示
- **结果对比**: 多个计算结果的对比显示
- **数据导出**: 结果数据的CSV/JSON导出

## 数据库设计扩展

### 1. 任务表扩展
```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    task_type VARCHAR(20) NOT NULL DEFAULT 'GENERAL',
    priority VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    due_date TIMESTAMP,
    tags JSON,
    
    -- 科学计算字段
    parameters JSON,              -- 计算参数
    results JSON,                 -- 计算结果
    computation_time FLOAT,       -- 计算耗时(秒)
    error_message TEXT,           -- 错误信息
    
    -- 索引
    INDEX idx_task_type (task_type),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);
```

### 2. 计算结果表
```sql
CREATE TABLE computation_results (
    id UUID PRIMARY KEY,
    task_id UUID NOT NULL REFERENCES tasks(id),
    result_type VARCHAR(50) NOT NULL,  -- 结果类型
    data_path VARCHAR(500),            -- 数据文件路径
    metadata JSON,                     -- 元数据
    created_at TIMESTAMP NOT NULL,
    
    INDEX idx_task_id (task_id),
    INDEX idx_result_type (result_type)
);
```

### 3. 计算配置表
```sql
CREATE TABLE computation_configs (
    id UUID PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    task_type VARCHAR(20) NOT NULL,
    default_parameters JSON NOT NULL,
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    
    UNIQUE(name, task_type)
);
```

## 性能需求

### 计算性能
- **小规模计算**: 网格大小 ≤ 256，响应时间 < 5s
- **中规模计算**: 网格大小 ≤ 512，响应时间 < 30s
- **大规模计算**: 网格大小 ≤ 1024，响应时间 < 2min
- **超大规模计算**: 网格大小 > 1024，支持后台计算

### 存储性能
- **结果数据**: 支持大型数组存储 (≥ 1GB)
- **缓存策略**: 计算结果缓存，避免重复计算
- **数据压缩**: 结果数据压缩存储

## 扩展性需求

### 计算模块扩展
- **插件式计算引擎**: 支持新的计算类型
- **参数模板系统**: 预定义参数模板
- **结果格式扩展**: 支持多种结果格式

### 可视化扩展
- **自定义图表**: 支持自定义可视化类型
- **交互式图表**: 支持缩放、平移等交互
- **3D可视化**: 支持三维数据展示

## 安全需求

### 计算安全
- **参数验证**: 严格的输入参数验证
- **资源限制**: 计算资源使用限制
- **错误处理**: 计算错误的优雅处理

### 数据安全
- **结果加密**: 敏感计算结果加密
- **访问控制**: 基于角色的结果访问
- **审计日志**: 计算操作的完整日志

## 测试需求

### 计算测试
- **单元测试**: 每个计算函数的独立测试
- **集成测试**: 完整计算流程的测试
- **精度测试**: 计算精度的验证测试
- **性能测试**: 计算性能的基准测试

### 可视化测试
- **图表渲染**: 图表正确性测试
- **交互功能**: 交互功能测试
- **数据导出**: 导出功能测试

这个扩展的需求分析专门针对科学计算任务，特别是波前衍射计算，提供了完整的参数设置、计算执行、结果展示和统计分析功能。