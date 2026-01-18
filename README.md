# 光学工具包 (Optics Tools)

一个基于Python的光学计算和任务管理系统，支持波前衍射等科学计算任务。

## 功能特性

- 🔬 **科学计算**: 支持波前衍射、光线追踪等光学计算
- 📋 **任务管理**: 完整的任务生命周期管理
- 💻 **CLI界面**: 基于Typer的命令行工具
- 🖥️ **GUI界面**: 基于Streamlit的Web界面
- 🔌 **插件系统**: 高度可扩展的架构
- 📊 **数据可视化**: 丰富的图表和统计分析

## 技术栈

- **Python 3.8+**
- **SQLModel**: ORM + 数据验证
- **Typer**: CLI框架
- **Streamlit**: Web GUI
- **NumPy/SciPy**: 科学计算
- **Matplotlib**: 数据可视化

## 项目结构

```
TaskManager/
├── optics_tools/              # 源代码目录
│   ├── domain/               # 领域层
│   ├── service/              # 服务层
│   ├── computation/          # 计算层
│   ├── infrastructure/       # 基础设施层
│   ├── presentation/         # 表现层
│   └── cli.py / gui.py       # 入口文件
├── docs/                    # 文档
├── tests/                   # 测试
├── config/                  # 配置文件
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
python optics_tools/main.py --init-db
```

### 3. 使用CLI

```bash
# 查看帮助
python optics_tools/cli.py --help

# 创建任务
python optics_tools/cli.py tasks create "波前衍射计算" --type wavefront

# 列出任务
python optics_tools/cli.py tasks list

# 提交计算
python optics_tools/cli.py compute submit <task-id>
```

### 4. 使用GUI

```bash
# 启动Web界面
python optics_tools/gui.py
```

然后访问 http://localhost:8501

## 核心功能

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

### 任务管理

```python
from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task_type import TaskType
from optics_tools.domain.entities.priority import Priority

# 创建任务服务
task_service = TaskService()

# 创建计算任务
task = task_service.create_task(
    title="波前衍射计算",
    task_type=TaskType.WAVEFRONT,
    priority=Priority.HIGH,
    parameters=params.dict()
)

# 开始计算
task_service.start_task(task.id)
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

系统采用分层架构：

- **Domain Layer**: 业务实体和规则
- **Service Layer**: 业务逻辑处理
- **Computation Layer**: 科学计算引擎
- **Infrastructure Layer**: 数据存储和基础设施
- **Presentation Layer**: CLI和GUI界面

支持事件驱动的扩展架构，具有良好的可扩展性和可测试性。

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 发起 Pull Request

## 许可证

MIT License

## 联系方式

- 项目主页: [GitHub链接]
- 问题反馈: [Issues链接]
- 邮箱: [邮箱地址]