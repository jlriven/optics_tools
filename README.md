# 光学工具包 (Optics Tools)

一个基于Python的光学计算和任务管理系统，支持波前衍射等科学计算任务。

## 功能特性

- 🔬 **科学计算**: 支持波前衍射、光线追踪、FFT分析等光学计算
- 📋 **任务管理**: 完整的任务生命周期管理（创建、启动、暂停、完成、取消、失败）
- 💻 **CLI界面**: 基于Typer的现代命令行工具
- 🖥️ **GUI界面**: 基于Streamlit的Web界面
- 🔌 **插件系统**: 高度可扩展的架构
- 📊 **数据可视化**: 丰富的图表和统计分析
- 🔐 **SSH支持**: 远程服务器执行和管理
- 🎯 **事件驱动**: 基于事件的扩展架构
- 🗄️ **数据持久化**: SQLModel + SQLite/PostgreSQL
- ✅ **测试覆盖**: 完整的单元测试、集成测试、端到端测试

## 技术栈

- **Python 3.8+**
- **SQLModel**: ORM + 数据验证
- **Typer**: CLI框架
- **Streamlit**: Web GUI
- **NumPy/SciPy**: 科学计算
- **Matplotlib/Plotly**: 数据可视化
- **Alembic**: 数据库迁移
- **Paramiko**: SSH连接
- **Pytest**: 测试框架

## 项目结构

```
optics_tools/
├── optics_tools/              # 源代码目录
│   ├── domain/               # 领域层
│   │   ├── entities/        # 实体类（Task, Result等）
│   │   ├── repositories/    # 仓储接口
│   │   ├── events/          # 事件系统
│   │   ├── exceptions/      # 异常定义
│   │   └── extensions/      # 插件接口
│   ├── service/              # 服务层
│   │   ├── task_service.py  # 任务服务
│   │   ├── computation_service.py # 计算服务
│   │   ├── ssh_service.py   # SSH服务
│   │   └── dto/            # 数据传输对象
│   ├── computation/          # 计算层
│   │   ├── engines/         # 计算引擎
│   │   ├── models/          # 计算模型
│   │   ├── processors/      # 数据处理器
│   │   └── utils/           # 工具函数
│   ├── infrastructure/       # 基础设施层
│   │   ├── database/        # 数据库
│   │   ├── repositories/    # 仓储实现
│   │   ├── config/          # 配置管理
│   │   └── storage/         # 文件存储
│   ├── presentation/         # 表现层
│   │   ├── cli/             # 命令行界面
│   │   ├── gui/             # Web界面
│   │   └── api/             # API客户端
│   ├── cli.py               # CLI入口
│   ├── gui.py               # GUI入口
│   └── __init__.py
├── tests/                   # 测试
│   ├── unit/                # 单元测试
│   ├── integration/         # 集成测试
│   └── e2e/                # 端到端测试
├── main.py                 # 应用演示入口
├── requirements.txt         # 依赖包
└── README.md               # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python main.py
```

这将：
- 初始化配置系统
- 设置日志
- 创建数据库表
- 运行演示程序

### 3. 使用CLI

```bash
# 查看帮助
python -m optics_tools.cli --help

# 创建任务
python -m optics_tools.cli tasks create "波前衍射计算" --type wavefront

# 列出任务
python -m optics_tools.cli tasks list

# 开始任务
python -m optics_tools.cli tasks start <task-id>

# 完成任务
python -m optics_tools.cli tasks complete <task-id>
```

### 4. 使用GUI

```bash
# 启动Web界面
python -m optics_tools.gui
```

然后访问 http://localhost:8501

### 5. 运行测试

```bash
# 运行所有测试
python -m pytest

# 运行特定测试
python -m pytest tests/unit/
python -m pytest tests/integration/

# 生成覆盖率报告
python -m pytest --cov=optics_tools
```

## 核心功能

### 任务管理

```python
from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task_type import TaskType
from optics_tools.domain.entities.priority import Priority
from optics_tools.domain.entities.status import Status

# 创建任务服务
task_service = TaskService()

# 创建计算任务
task = task_service.create_task(
    title="波前衍射计算",
    description="计算光学系统的波前衍射分布",
    task_type=TaskType.WAVEFRONT,
    priority=Priority.HIGH,
    tags=["光学", "衍射", "科学计算"],
    parameters={
        "wavelength": 632.8,
        "aperture_diameter": 10.0,
        "grid_size": 512
    }
)

# 任务生命周期管理
task_service.start_task(task.id)           # 开始任务
task_service.pause_task(task.id)           # 暂停任务  
task_service.resume_task(task.id)          # 恢复任务
task_service.complete_task(task.id, 123.45) # 完成任务，指定计算时间

# 查询任务
all_tasks = task_service.get_tasks()
high_priority_tasks = task_service.get_tasks_by_priority(Priority.HIGH)
wavefront_tasks = task_service.get_tasks_by_type(TaskType.WAVEFRONT)
search_results = task_service.search_tasks("衍射")

# 获取统计信息
stats = task_service.get_task_statistics()
print(f"总任务数: {stats['total_tasks']}")
print(f"按状态分布: {stats['by_status']}")
```

### 波前衍射计算

```python
from optics_tools.computation.engines.wavefront_engine import WavefrontEngine
from optics_tools.computation.models.wavefront_params import WavefrontParameters

# 设置参数
params = WavefrontParameters(
    wavelength=632.8,
    aperture_diameter=10.0,
    focal_length=100.0,
    grid_size=512,
    zernike_coefficients=[0.1, -0.05, 0.02]
)

# 执行计算
engine = WavefrontEngine()
result = engine.compute(params.dict())

# 查看结果
print(f"RMS误差: {result.rms_error}")
print(f"PV误差: {result.pv_error}")
print(f"Strehl比: {result.strehl_ratio}")
```

### SSH远程执行

```python
from optics_tools.service.ssh_service import SSHService

# 创建SSH服务
ssh_service = SSHService()

# 连接远程服务器
ssh_service.connect(
    hostname="remote.server.com",
    username="user",
    key_filename="path/to/private/key"
)

# 远程执行命令
result = ssh_service.execute_command("python compute_script.py")
print(f"输出: {result.stdout}")

# 上传/下载文件
ssh_service.upload_file("local_script.py", "/remote/path/script.py")
ssh_service.download_file("/remote/results.dat", "local_results.dat")
```

## 扩展开发

### 添加新的计算引擎

```python
from optics_tools.computation.engines.base_engine import ComputationEngine

class CustomEngine(ComputationEngine):
    @property
    def name(self) -> str:
        return "Custom Computation Engine"
    
    def compute(self, parameters, progress_callback=None):
        # 实现自定义计算逻辑
        pass
```

### 添加插件

```python
from optics_tools.domain.extensions.plugin_interface import Plugin

class MyPlugin(Plugin):
    def initialize(self, context):
        # 插件初始化逻辑
        pass
```

## 架构设计

系统采用分层架构 + 事件驱动设计：

### 分层架构
- **Domain Layer**: 核心业务逻辑和实体
  - Task、Result等实体类
  - 业务规则和验证
  - 仓储接口定义
  - 事件系统接口

- **Service Layer**: 应用服务和业务流程
  - TaskService：任务管理
  - ComputationService：计算服务
  - SSHService：远程执行服务
  - 事务管理和协调

- **Infrastructure Layer**: 基础设施实现
  - SQLModel数据库实现
  - 文件存储系统
  - 配置管理
  - 外部服务集成

- **Presentation Layer**: 用户界面
  - CLI命令行界面（Typer）
  - Web GUI界面（Streamlit）
  - API客户端

- **Computation Layer**: 科学计算引擎
  - 波前衍射引擎
  - 光线追踪引擎
  - FFT分析引擎
  - 可扩展的计算框架

### 事件驱动架构
- **事件总线**: 解耦组件间通信
- **领域事件**: TaskCreated、TaskStarted、TaskCompleted等
- **事件处理器**: 自动化响应业务事件
- **插件系统**: 基于接口的扩展机制

### 设计原则
- **SOLID原则**: 单一职责、开闭原则等
- **依赖注入**: 便于测试和扩展
- **接口隔离**: 清晰的抽象边界
- **测试驱动**: 80个测试用例覆盖核心功能

## 测试

项目采用完整的测试策略：

### 测试覆盖率
- **80个测试用例**（截至当前版本）
- **单元测试**: 核心业务逻辑测试
- **集成测试**: 数据库和服务集成测试
- **端到端测试**: 完整工作流测试

### 运行测试
```bash
# 运行所有测试
python -m pytest

# 运行特定测试套件
python -m pytest tests/unit/          # 单元测试
python -m pytest tests/integration/    # 集成测试
python -m pytest tests/e2e/           # 端到端测试

# 生成覆盖率报告
python -m pytest --cov=optics_tools --cov-report=html

# 运行特定测试
python -m pytest tests/unit/domain/test_task.py -v
```

### 测试分类
- **域层测试**: Task实体、业务规则
- **服务层测试**: TaskService、ComputationService
- **仓储层测试**: 数据库操作、查询功能
- **计算层测试**: 科学计算引擎
- **基础设施测试**: 配置、存储、连接

## 开发指南

### 环境设置
```bash
# 克隆项目
git clone <repository-url>
cd optics_tools

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt

# 运行测试确保环境正确
python -m pytest
```

### 代码规范
```bash
# 代码格式化
black optics_tools/
isort optics_tools/

# 类型检查
mypy optics_tools/

# 运行所有检查
python -m pytest  # 测试
black optics_tools/  # 格式化
mypy optics_tools/   # 类型检查
```

### 添加新功能
1. **添加测试**: 先写测试用例
2. **实现功能**: 满足测试要求
3. **更新文档**: README和代码注释
4. **运行测试**: 确保所有测试通过

### 添加新的计算引擎
```python
from optics_tools.computation.engines.base_engine import ComputationEngine

class MyEngine(ComputationEngine):
    @property
    def name(self) -> str:
        return "My Custom Engine"
    
    @property
    def supported_types(self) -> List[str]:
        return ["my_computation_type"]
    
    def compute(self, parameters: Dict[str, Any], 
                progress_callback=None) -> Dict[str, Any]:
        # 实现计算逻辑
        return {"result": "computation_result"}

# 注册引擎
from optics_tools.computation.engine_registry import get_engine_registry
registry = get_engine_registry()
registry.register_engine("my_computation_type", MyEngine())
```

## 项目状态

✅ **已完成功能**:
- 完整的任务管理系统（CRUD + 生命周期）
- 数据持久化（SQLModel + SQLite）
- 事件驱动架构
- CLI和GUI界面
- SSH远程执行
- 基础科学计算引擎
- 完整的测试覆盖（80个测试用例）

🚧 **进行中**:
- 更多科学计算引擎
- 高级可视化功能
- 性能优化

📋 **待规划**:
- 分布式计算支持
- Web API服务
- 更多光学算法
- 机器学习集成

## 文档

- 📖 [安装指南](INSTALL.md) - 详细的安装和配置说明
- 🤝 [贡献指南](CONTRIBUTING.md) - 如何参与项目开发
- 📋 [更新日志](CHANGELOG.md) - 版本更新记录
- 🔧 API文档 - [在线文档](待添加)

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 遵循代码规范和测试要求
4. 提交更改 (`git commit -m 'Add amazing feature'`)
5. 推送到分支 (`git push origin feature/amazing-feature`)
6. 发起 Pull Request

详细信息请参考 [贡献指南](CONTRIBUTING.md)。

## 许可证

MIT License

## 联系方式

- 项目主页: [GitHub链接]
- 问题反馈: [Issues链接]
- 邮箱: [邮箱地址]

---

**注意**: 这是一个活跃开发中的项目，欢迎贡献代码和建议！