# 任务管理系统软件架构设计 (科学计算版)

## 整体架构

```mermaid
graph TB
    CLI[CLI Layer - Typer] --> Service[Service Layer]
    GUI[GUI Layer - Streamlit] --> Service
    Service --> Domain[Domain Layer]
    Service --> Computation[Computation Layer]
    Computation --> Domain
    Service --> Infrastructure[Infrastructure Layer]
    Infrastructure --> DB[(SQLite Database)]
    
    subgraph "Presentation Layer"
        CLI
        GUI
        Config[Configuration]
    end
    
    subgraph "Business Layer"
        Service
        Domain
        Events[Event System]
    end
    
    subgraph "Computation Layer"
        Computation
        Engines[Computation Engines]
        Results[Result Processing]
    end
    
    subgraph "Data Layer"
        Infrastructure
        DB
    end
    
    subgraph "Extension Layer"
        Plugins[Plugin System]
        Themes[Theme System]
        SDK[Python SDK]
    end
```

## 分层设计

### 1. Domain Layer (领域层)
**职责**: 定义业务实体和业务规则

```
domain/
├── entities/
│   ├── task.py                  # 任务实体
│   ├── priority.py              # 优先级枚举
│   ├── status.py                # 状态枚举
│   ├── task_type.py             # 任务类型枚举
│   └── computation_result.py    # 计算结果实体
├── repositories/
│   ├── task_repository.py       # 任务仓储接口
│   ├── config_repository.py     # 配置仓储接口
│   └── result_repository.py     # 结果仓储接口
├── events/
│   ├── task_events.py           # 任务事件定义
│   ├── computation_events.py    # 计算事件定义
│   └── event_bus.py             # 事件总线
├── exceptions/
│   ├── task_exceptions.py       # 任务相关异常
│   └── computation_exceptions.py # 计算相关异常
└── extensions/
    ├── plugin_interface.py      # 插件接口
    ├── computation_interface.py # 计算接口
    └── extension_points.py      # 扩展点定义
```

### 2. Service Layer (服务层)
**职责**: 实现业务逻辑和用例

```
service/
├── task_service.py              # 任务服务
├── query_service.py             # 查询服务
├── config_service.py            # 配置服务
├── stats_service.py             # 统计服务
├── computation_service.py       # 计算服务
├── event_service.py             # 事件服务
├── plugin_service.py            # 插件服务
└── dto/
    ├── create_task.py           # 创建任务DTO
    ├── update_task.py           # 更新任务DTO
    ├── task_filter.py           # 任务过滤器DTO
    ├── task_stats.py            # 任务统计DTO
    ├── computation_params.py    # 计算参数DTO
    └── computation_result.py    # 计算结果DTO
```

### 3. Computation Layer (计算层)
**职责**: 科学计算和结果处理

```
computation/
├── engines/
│   ├── base_engine.py           # 计算引擎基类
│   ├── wavefront_engine.py      # 波前衍射引擎
│   ├── ray_tracing_engine.py    # 光线追踪引擎
│   └── fft_engine.py            # FFT计算引擎
├── models/
│   ├── wavefront_params.py     # 波前参数模型
│   ├── wavefront_result.py      # 波前结果模型
│   └── computation_models.py    # 通用计算模型
├── processors/
│   ├── result_processor.py      # 结果处理器
│   ├── statistics_processor.py  # 统计处理器
│   └── visualization_processor.py # 可视化处理器
├── validators/
│   ├── parameter_validator.py   # 参数验证器
│   └── result_validator.py      # 结果验证器
└── utils/
    ├── math_utils.py            # 数学工具
    ├── optical_utils.py         # 光学工具
    └── visualization_utils.py   # 可视化工具
```

### 4. Infrastructure Layer (基础设施层)
**职责**: 数据访问和外部服务

```
infrastructure/
├── database/
│   ├── models.py                # SQLModel数据库模型
│   ├── connection.py            # 数据库连接
│   └── migrations/              # Alembic迁移文件
├── repositories/
│   ├── task_repository_impl.py     # 任务仓储实现
│   ├── config_repository_impl.py   # 配置仓储实现
│   └── result_repository_impl.py   # 结果仓储实现
├── storage/
│   ├── file_storage.py         # 文件存储
│   ├── result_storage.py       # 结果存储
│   └── cache_storage.py         # 缓存存储
├── config/
│   ├── settings.py              # 配置管理
│   ├── logging_config.py        # 日志配置
│   └── computation_config.py    # 计算配置
└── external/
    ├── notification.py          # 通知服务
    └── monitoring.py            # 监控服务
```

### 5. Presentation Layer (表现层)
**职责**: 用户界面

```
presentation/
├── cli/
│   ├── main.py                  # CLI主入口
│   ├── commands/                # CLI命令
│   │   ├── task_commands.py     # 任务命令
│   │   ├── computation_commands.py # 计算命令
│   │   └── config_commands.py   # 配置命令
│   └── formatters/              # 输出格式化
│       ├── task_formatter.py    # 任务格式化
│       └── result_formatter.py  # 结果格式化
├── gui/
│   ├── main.py                  # Streamlit主入口
│   ├── pages/                   # 页面组件
│   │   ├── dashboard.py         # 仪表板
│   │   ├── task_management.py   # 任务管理
│   │   ├── computation.py       # 科学计算
│   │   ├── results.py           # 结果展示
│   │   └── settings.py          # 设置页面
│   ├── components/              # UI组件
│   │   ├── task_components.py   # 任务组件
│   │   ├── computation_components.py # 计算组件
│   │   └── visualization_components.py # 可视化组件
│   ├── utils/                   # GUI工具函数
│   └── themes/                  # 主题系统
└── api/
    ├── interfaces/              # API接口定义
    │   ├── task_api.py          # 任务API接口
    │   └── computation_api.py   # 计算API接口
    └── client/                  # API客户端
        ├── python_client.py     # Python客户端
        └── cli_client.py        # CLI客户端
```

### 6. Extension Layer (扩展层)
**职责**: 插件系统和扩展功能

```
extensions/
├── plugin_system/
│   ├── plugin_manager.py        # 插件管理器
│   ├── plugin_loader.py         # 插件加载器
│   └── plugin_registry.py       # 插件注册表
├── computation_plugins/
│   ├── base_plugin.py           # 计算插件基类
│   └── custom_engines/          # 自定义计算引擎
├── theme_system/
│   ├── theme_manager.py         # 主题管理器
│   ├── theme_loader.py          # 主题加载器
│   └── default_themes.py        # 默认主题
├── sdk/
│   ├── client.py                # Python SDK客户端
│   ├── computation_client.py    # 计算SDK
│   └── exceptions.py            # SDK异常
└── examples/
    ├── wavefront_plugin.py      # 波前计算插件示例
    └── custom_theme.py          # 自定义主题示例
```

## 核心组件设计

### 1. 任务实体 (Task Entity)
```python
class Task:
    id: UUID
    title: str
    description: Optional[str]
    task_type: TaskType          # 任务类型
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
    metadata: Dict[str, Any]                # 扩展元数据
```

### 2. 计算引擎设计
```python
class ComputationEngine(ABC):
    """计算引擎基类"""
    name: str
    version: str
    supported_task_types: List[TaskType]
    
    @abstractmethod
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """验证计算参数"""
        pass
    
    @abstractmethod
    def estimate_computation_time(self, parameters: Dict[str, Any]) -> float:
        """估算计算时间"""
        pass
    
    @abstractmethod
    def compute(self, parameters: Dict[str, Any]) -> ComputationResult:
        """执行计算"""
        pass

class WavefrontEngine(ComputationEngine):
    """波前衍射计算引擎"""
    name = "Wavefront Diffraction Engine"
    version = "1.0.0"
    supported_task_types = [TaskType.WAVEFRONT]
    
    def validate_parameters(self, parameters: WavefrontParameters) -> bool:
        """验证波前计算参数"""
        # 参数验证逻辑
        return True
    
    def compute(self, parameters: WavefrontParameters) -> WavefrontResult:
        """执行波前衍射计算"""
        # 计算逻辑
        pass
```

### 3. 计算服务设计
```python
class ComputationService:
    """计算服务"""
    def __init__(self, 
                 task_repository: TaskRepository,
                 result_repository: ResultRepository,
                 engine_registry: EngineRegistry):
        self.task_repository = task_repository
        self.result_repository = result_repository
        self.engine_registry = engine_registry
    
    def submit_computation(self, task_id: UUID) -> bool:
        """提交计算任务"""
        task = self.task_repository.find_by_id(task_id)
        if not task or task.task_type not in self.engine_registry.get_supported_types():
            return False
        
        # 异步执行计算
        self._execute_computation_async(task)
        return True
    
    def get_computation_result(self, task_id: UUID) -> Optional[ComputationResult]:
        """获取计算结果"""
        return self.result_repository.find_by_task_id(task_id)
    
    def _execute_computation_async(self, task: Task):
        """异步执行计算"""
        engine = self.engine_registry.get_engine(task.task_type)
        try:
            result = engine.compute(task.parameters)
            # 保存结果
            self.result_repository.save(result)
            # 更新任务状态
            task.status = Status.COMPLETED
            task.results = result.to_dict()
            task.computation_time = result.computation_time
        except Exception as e:
            task.status = Status.FAILED
            task.error_message = str(e)
        finally:
            self.task_repository.update(task)
```

### 4. 波前计算模型
```python
class WavefrontParameters(BaseModel):
    """波前计算参数"""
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

class WavefrontResult(BaseModel):
    """波前计算结果"""
    # 基础信息
    task_id: UUID
    computation_time: float
    success: bool
    
    # 波前数据
    wavefront_field: Optional[np.ndarray] = None     # 波前场
    intensity_field: Optional[np.ndarray] = None     # 强度场
    phase_field: Optional[np.ndarray] = None         # 相位场
    
    # 统计信息
    rms_error: Optional[float] = None                # RMS误差
    pv_error: Optional[float] = None                 # PV误差
    strehl_ratio: Optional[float] = None            # Strehl比
    
    # 像差分析
    zernike_decomposition: Optional[List[float]] = None  # Zernike分解
    aberration_contributions: Optional[Dict[str, float]] = None  # 像差贡献
    
    # 可视化数据 (base64编码)
    wavefront_plot: Optional[str] = None             # 波前图
    intensity_plot: Optional[str] = None            # 强度图
    psf_plot: Optional[str] = None                   # PSF图
    
    class Config:
        arbitrary_types_allowed = True
```

## CLI命令设计

### 1. 任务管理命令
```bash
# 创建任务
task create "波前衍射计算" --type wavefront --priority high

# 列出任务
task list
task list --type wavefront --status completed

# 任务操作
task start <task-id>
task pause <task-id>
task complete <task-id>
task cancel <task-id>

# 查看详情
task show <task-id>
```

### 2. 科学计算命令
```bash
# 波前衍射计算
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

# 显示统计信息
task compute stats <task-id> --rms --pv --strehl

# 生成图表
task compute plot <task-id> --type wavefront --output wavefront.png
```

### 3. 配置管理命令
```bash
# 查看配置
task config show
task config show computation

# 设置配置
task config set computation.max_grid_size 1024
task config set computation.cache_enabled true

# 重置配置
task config reset
```

## GUI界面设计

### 1. 主页面结构
```python
class StreamlitApp:
    def __init__(self):
        self.task_service = get_task_service()
        self.computation_service = get_computation_service()
    
    def run(self):
        st.set_page_config(
            page_title="任务管理系统",
            page_icon="📋",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # 侧边栏导航
        page = st.sidebar.selectbox(
            "选择页面",
            ["仪表板", "任务管理", "科学计算", "结果展示", "设置"]
        )
        
        # 页面路由
        if page == "仪表板":
            self.render_dashboard()
        elif page == "任务管理":
            self.render_task_management()
        elif page == "科学计算":
            self.render_computation()
        elif page == "结果展示":
            self.render_results()
        elif page == "设置":
            self.render_settings()
```

### 2. 科学计算页面
```python
class ComputationPage:
    def render_computation(self):
        st.header("科学计算")
        
        # 计算类型选择
        computation_type = st.selectbox(
            "选择计算类型",
            ["波前衍射", "光线追踪", "FFT分析"]
        )
        
        if computation_type == "波前衍射":
            self.render_wavefront_computation()
    
    def render_wavefront_computation(self):
        st.subheader("波前衍射计算")
        
        # 参数设置表单
        with st.form("wavefront_params"):
            col1, col2 = st.columns(2)
            
            with col1:
                wavelength = st.number_input("波长 (nm)", value=632.8, min=380.0, max=780.0)
                aperture = st.number_input("孔径直径 (mm)", value=10.0, min=0.1)
                focal_length = st.number_input("焦距 (mm)", value=100.0, min=0.1)
            
            with col2:
                grid_size = st.selectbox("网格大小", [128, 256, 512, 1024], index=2)
                include_diffraction = st.checkbox("包含衍射", value=True)
                include_aberrations = st.checkbox("包含像差", value=True)
            
            # Zernike系数
            st.subheader("Zernike系数")
            zernike_coeffs = []
            for i in range(4):
                coeff = st.number_input(f"Z{i}", value=0.0, key=f"zernike_{i}")
                zernike_coeffs.append(coeff)
            
            # 提交按钮
            if st.form_submit_button("开始计算"):
                self.submit_wavefront_computation({
                    'wavelength': wavelength,
                    'aperture_diameter': aperture,
                    'focal_length': focal_length,
                    'grid_size': grid_size,
                    'zernike_coefficients': zernike_coeffs,
                    'include_diffraction': include_diffraction,
                    'include_aberrations': include_aberrations
                })
    
    def submit_wavefront_computation(self, params):
        """提交波前计算"""
        with st.spinner("正在提交计算任务..."):
            # 创建任务
            task = self.task_service.create_task(
                title="波前衍射计算",
                task_type=TaskType.WAVEFRONT,
                parameters=params
            )
            
            # 提交计算
            success = self.computation_service.submit_computation(task.id)
            
            if success:
                st.success(f"计算任务已提交，任务ID: {task.id}")
                # 显示进度
                self.show_computation_progress(task.id)
            else:
                st.error("计算任务提交失败")
    
    def show_computation_progress(self, task_id):
        """显示计算进度"""
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        while True:
            task = self.task_service.find_by_id(task_id)
            
            if task.status == Status.COMPLETED:
                progress_bar.progress(100)
                status_text.text("计算完成！")
                st.success("计算完成，点击查看结果")
                break
            elif task.status == Status.FAILED:
                status_text.text(f"计算失败: {task.error_message}")
                st.error("计算失败")
                break
            elif task.status == Status.IN_PROGRESS:
                # 模拟进度
                progress = min(90, time.time() % 100)
                progress_bar.progress(int(progress))
                status_text.text("计算中...")
            
            time.sleep(1)
```

### 3. 结果展示页面
```python
class ResultsPage:
    def render_results(self):
        st.header("计算结果展示")
        
        # 任务选择
        tasks = self.task_service.find_completed_computations()
        if not tasks:
            st.info("暂无计算结果")
            return
        
        task_options = {f"{task.title} ({task.id})": task.id for task in tasks}
        selected_task = st.selectbox("选择任务", list(task_options.keys()))
        task_id = task_options[selected_task]
        
        # 显示结果
        self.render_computation_result(task_id)
    
    def render_computation_result(self, task_id):
        """显示计算结果"""
        result = self.computation_service.get_computation_result(task_id)
        
        if not result:
            st.error("结果不存在")
            return
        
        # 统计信息
        st.subheader("统计信息")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("计算时间", f"{result.computation_time:.2f}s")
        with col2:
            if result.rms_error:
                st.metric("RMS误差", f"{result.rms_error:.4f}")
        with col3:
            if result.pv_error:
                st.metric("PV误差", f"{result.pv_error:.4f}")
        with col4:
            if result.strehl_ratio:
                st.metric("Strehl比", f"{result.strehl_ratio:.4f}")
        
        # 可视化
        st.subheader("可视化结果")
        
        if result.wavefront_plot:
            st.image(result.wavefront_plot, caption="波前图")
        
        if result.intensity_plot:
            st.image(result.intensity_plot, caption="强度分布图")
        
        if result.psf_plot:
            st.image(result.psf_plot, caption="点扩散函数")
        
        # 数据导出
        st.subheader("数据导出")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("导出CSV"):
                csv_data = self.export_result_to_csv(result)
                st.download_button(
                    label="下载CSV",
                    data=csv_data,
                    file_name=f"result_{task_id}.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("导出JSON"):
                json_data = result.json()
                st.download_button(
                    label="下载JSON",
                    data=json_data,
                    file_name=f"result_{task_id}.json",
                    mime="application/json"
                )
```

## 数据库设计

### 1. 任务表 (扩展版)
```python
class TaskTable(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    title: str = Field(max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    task_type: TaskType = Field(default=TaskType.GENERAL)
    priority: Priority = Field(default=Priority.MEDIUM)
    status: Status = Field(default=Status.PENDING)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
    due_date: Optional[datetime] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON string
    
    # 科学计算字段
    parameters: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    results: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    computation_time: Optional[float] = Field(default=None)
    error_message: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    metadata: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
```

### 2. 计算结果表
```python
class ComputationResultTable(SQLModel, table=True):
    __tablename__ = "computation_results"
    
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    task_id: UUID = Field(foreign_key="tasks.id")
    result_type: str = Field(max_length=50)  # 结果类型
    data_path: Optional[str] = Field(max_length=500)  # 数据文件路径
    metadata: Optional[str] = Field(default=None, sa_column_kwargs={"type": "JSON"})
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 统计信息
    computation_time: Optional[float] = Field(default=None)
    rms_error: Optional[float] = Field(default=None)
    pv_error: Optional[float] = Field(default=None)
    strehl_ratio: Optional[float] = Field(default=None)
    
    # 可视化数据
    wavefront_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    intensity_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
    psf_plot: Optional[str] = Field(default=None, sa_column_kwargs={"type": "TEXT"})
```

## 扩展性设计

### 1. 计算引擎注册系统
```python
class EngineRegistry:
    """计算引擎注册表"""
    def __init__(self):
        self._engines: Dict[TaskType, ComputationEngine] = {}
    
    def register_engine(self, task_type: TaskType, engine: ComputationEngine):
        """注册计算引擎"""
        self._engines[task_type] = engine
    
    def get_engine(self, task_type: TaskType) -> Optional[ComputationEngine]:
        """获取计算引擎"""
        return self._engines.get(task_type)
    
    def get_supported_types(self) -> List[TaskType]:
        """获取支持的任务类型"""
        return list(self._engines.keys())

# 全局引擎注册表
engine_registry = EngineRegistry()

# 注册默认引擎
engine_registry.register_engine(TaskType.WAVEFRONT, WavefrontEngine())
```

### 2. 插件系统
```python
class ComputationPlugin(ABC):
    """计算插件基类"""
    name: str
    version: str
    description: str
    
    @abstractmethod
    def get_engine(self) -> ComputationEngine:
        """获取计算引擎"""
        pass
    
    @abstractmethod
    def get_parameter_schema(self) -> Dict[str, Any]:
        """获取参数模式"""
        pass

class PluginManager:
    """插件管理器"""
    def __init__(self):
        self._plugins: Dict[str, ComputationPlugin] = {}
    
    def load_plugin(self, plugin_path: str):
        """加载插件"""
        # 动态加载插件逻辑
        pass
    
    def register_plugin(self, plugin: ComputationPlugin):
        """注册插件"""
        self._plugins[plugin.name] = plugin
        engine = plugin.get_engine()
        engine_registry.register_engine(engine.supported_task_types[0], engine)
```

这个更新的架构设计专门针对科学计算任务，特别是波前衍射计算，提供了完整的计算引擎、结果处理、可视化展示和扩展支持。移除了FastAPI，专注于CLI和GUI两种界面，同时保持了高度的可扩展性。