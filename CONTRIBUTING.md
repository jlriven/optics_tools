# 贡献指南

感谢您对光学工具包项目的关注！我们欢迎各种形式的贡献。

## 贡献方式

### 🐛 报告问题
- 使用 [GitHub Issues](../../issues) 报告bug
- 提供详细的复现步骤
- 包含系统环境信息
- 附上相关日志或截图

### 💡 功能建议
- 在Issues中描述新功能需求
- 说明使用场景和预期效果
- 讨论实现方案

### 📝 改进文档
- 修正文档中的错误
- 添加使用示例
- 翻译文档到其他语言

### 🔧 代码贡献
- 修复bug
- 实现新功能
- 重构代码
- 添加测试

## 开发流程

### 1. 准备环境

```bash
# Fork项目并克隆
git clone https://github.com/your-username/optics_tools.git
cd optics_tools

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
pip install -e .  # 开发模式安装

# 安装开发工具
pip install black isort mypy pytest-cov pre-commit
```

### 2. 代码规范

我们使用以下工具确保代码质量：

#### 格式化
```bash
# 格式化代码
black optics_tools/ tests/
isort optics_tools/ tests/

# 检查格式
black --check optics_tools/ tests/
isort --check-only optics_tools/ tests/
```

#### 类型检查
```bash
# 类型检查
mypy optics_tools/
```

#### 代码质量
```bash
# 安装pre-commit钩子
pre-commit install

# 手动运行检查
pre-commit run --all-files
```

### 3. 创建分支

```bash
# 从main分支创建功能分支
git checkout main
git pull origin main
git checkout -b feature/your-feature-name

# 或修复bug分支
git checkout -b fix/issue-number-description
```

### 4. 开发流程

#### 测试驱动开发
1. **先写测试**: 为新功能编写测试用例
2. **实现功能**: 让测试通过
3. **重构代码**: 改进代码质量

#### 提交规范
使用约定式提交格式：

```bash
# 功能
git commit -m "feat: add wavefront computation engine"

# 修复
git commit -m "fix: resolve database connection pool issue"

# 文档
git commit -m "docs: update installation guide"

# 样式
git commit -m "style: format code with black"

# 重构
git commit -m "refactor: simplify task service logic"

# 测试
git commit -m "test: add integration tests for ssh service"
```

### 5. 运行测试

```bash
# 运行所有测试
python -m pytest

# 运行特定测试
python -m pytest tests/unit/
python -m pytest tests/integration/

# 生成覆盖率报告
python -m pytest --cov=optics_tools --cov-report=html

# 运行类型检查
mypy optics_tools/

# 运行代码格式检查
black --check optics_tools/
isort --check-only optics_tools/
```

## 代码审查

### Pull Request流程

1. **推送分支**
```bash
git push origin feature/your-feature-name
```

2. **创建PR**
- 在GitHub上创建Pull Request
- 填写PR模板
- 关联相关Issues

3. **代码审查**
- 自动化检查通过
- 至少一个维护者审查
- 根据反馈修改代码

4. **合并代码**
- 所有检查通过后合并
- 删除功能分支

### PR检查清单

- [ ] 代码通过所有自动化测试
- [ ] 新功能有对应的测试用例
- [ ] 文档已更新（如果需要）
- [ ] 代码格式符合项目规范
- [ ] 类型检查通过
- [ ] 提交信息符合规范
- [ ] 没有合并冲突
- [ ] 功能已在本地测试通过

## 项目结构

### 目录说明

```
optics_tools/
├── domain/           # 领域层 - 核心业务逻辑
├── service/          # 服务层 - 应用服务
├── infrastructure/   # 基础设施层 - 数据库、存储等
├── computation/      # 计算层 - 科学计算引擎
├── presentation/     # 表现层 - CLI、GUI、API
└── tests/           # 测试
```

### 添加新功能

#### 1. 领域层
```python
# optics_tools/domain/entities/my_entity.py
class MyEntity:
    def __init__(self, name: str):
        self.name = name
```

#### 2. 服务层
```python
# optics_tools/service/my_service.py
class MyService:
    def create_entity(self, name: str) -> MyEntity:
        return MyEntity(name)
```

#### 3. 测试
```python
# tests/unit/service/test_my_service.py
def test_create_entity():
    service = MyService()
    entity = service.create_entity("test")
    assert entity.name == "test"
```

## 添加计算引擎

### 1. 创建引擎
```python
# optics_tools/computation/engines/my_engine.py
from ..base_engine import ComputationEngine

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
        if progress_callback:
            progress_callback(0.5, "Computing...")
        
        result = perform_computation(parameters)
        
        if progress_callback:
            progress_callback(1.0, "Complete")
            
        return result
```

### 2. 注册引擎
```python
# optics_tools/computation/engine_registry.py
from .engines.my_engine import MyEngine

def register_my_engine():
    registry = get_engine_registry()
    registry.register_engine("my_computation_type", MyEngine)
```

### 3. 添加测试
```python
# tests/unit/computation/test_my_engine.py
def test_my_engine():
    engine = MyEngine()
    result = engine.compute({"param": "value"})
    assert "result" in result
```

## 性能考虑

### 数据库操作
- 使用连接池
- 批量操作时使用事务
- 适当使用索引
- 避免N+1查询问题

### 计算密集型操作
- 考虑异步处理
- 实现进度回调
- 合理缓存结果
- 使用NumPy向量化操作

### 内存管理
- 及时释放大对象
- 使用生成器处理大数据集
- 监控内存使用情况

## 发布流程

### 版本号规范
遵循语义化版本控制 (SemVer)：
- `MAJOR.MINOR.PATCH`
- 主版本：不兼容的API变更
- 次版本：向后兼容的新功能
- 修订版本：向后兼容的问题修复

### 发布步骤
1. 更新版本号
2. 更新CHANGELOG.md
3. 创建Git标签
4. 构建发布包
5. 上传到PyPI

## 社区

### 沟通渠道
- GitHub Issues: 问题报告和功能请求
- GitHub Discussions: 一般讨论
- 邮件列表: [待定]

### 行为准则
- 尊重所有参与者
- 保持友好和建设性的交流
- 接受建设性的反馈
- 专注于对社区最有利的事情

## 获得帮助

如果您在贡献过程中遇到问题：

1. 查看现有的Issues和文档
2. 搜索相关的问题和讨论
3. 在Issues中提问
4. 联系项目维护者

---

感谢您的贡献！您的参与让这个项目变得更好。