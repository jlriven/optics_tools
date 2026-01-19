# 安装指南

## 系统要求

- **Python**: 3.8 或更高版本
- **操作系统**: Windows、macOS、Linux
- **内存**: 至少 2GB RAM
- **存储**: 至少 1GB 可用空间

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd optics_tools
```

### 2. 创建虚拟环境（推荐）

#### Windows
```cmd
python -m venv venv
venv\Scripts\activate
```

#### macOS/Linux
```bash
python -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 验证安装

```bash
# 运行测试验证
python -m pytest

# 运行演示程序
python main.py
```

## 可选依赖

### 科学计算库
某些高级功能需要额外的科学计算库：

```bash
# 光学计算库
pip install poppy prysm zernike

# 高级可视化
pip install seaborn bokeh

# 系统监控
pip install psutil
```

### 开发工具
如果您计划参与开发，安装开发工具：

```bash
pip install black isort mypy pytest-cov
```

## 配置

### 环境变量
创建 `.env` 文件（可选）：

```env
# 数据库配置
DATABASE_URL=sqlite:///optics_tools.db

# 日志级别
LOG_LEVEL=INFO

# SSH配置
SSH_KEY_PATH=~/.ssh/id_rsa
```

### 数据库设置
首次运行时会自动创建数据库：

```bash
python main.py
```

## 验证安装

### 1. 运行测试
```bash
python -m pytest -v
```

应该看到所有测试通过：
```
============================= test session starts ==================
collected 80 items

........................................................ [ 90%]
........                                                                 [100%]
============================== 80 passed in 1.51s ==================
```

### 2. 测试CLI
```bash
python -m optics_tools.cli --help
```

### 3. 测试GUI
```bash
python -m optics_tools.gui
```
然后在浏览器中访问 http://localhost:8501

## 故障排除

### 常见问题

#### 1. Python版本不兼容
**错误**: `Python 3.8+ is required`

**解决方案**: 升级Python到3.8或更高版本

#### 2. 依赖安装失败
**错误**: `Failed building wheel for package-name`

**解决方案**: 
```bash
# 升级pip
pip install --upgrade pip

# 安装编译工具（Ubuntu/Debian）
sudo apt-get install python3-dev build-essential

# 或使用conda
conda install package-name
```

#### 3. 数据库连接错误
**错误**: `Database connection failed`

**解决方案**: 
```bash
# 检查数据库权限
chmod 755 data/

# 重新初始化数据库
rm -f optics_tools.db
python main.py
```

#### 4. GUI无法启动
**错误**: `Port 8501 is already in use`

**解决方案**: 
```bash
# 查找占用端口的进程
netstat -tulpn | grep 8501

# 杀死进程或使用不同端口
streamlit run optics_tools/gui/main.py --server.port 8502
```

### 获取帮助

如果遇到问题：

1. 查看日志文件：`logs/optics_tools.log`
2. 运行诊断测试：`python -m pytest tests/ -v`
3. 查看已知问题：[GitHub Issues]
4. 提交新问题：[GitHub Issues]

## 卸载

### 完全卸载
```bash
# 停用虚拟环境
deactivate

# 删除项目目录
rm -rf optics_tools/

# 清理缓存（可选）
pip cache purge
```

---

**注意**: 安装过程中如遇到问题，请参考故障排除部分或提交Issue。