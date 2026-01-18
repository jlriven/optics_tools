# Optics Tools Makefile

.PHONY: install build build-wheel build-nuitka test clean lint format help

# 安装依赖
install:
	poetry install

# 构建所有包
build: build-wheel build-nuitka

# 构建wheel包
build-wheel:
	poetry build -f wheel

# 使用Nuitka编译
build-nuitka:
	python3 build.py

# 运行测试
test:
	poetry run pytest -v --cov=optics_tools --cov-report=html --cov-report=term-missing

# 代码检查
lint:
	poetry run mypy optics_tools/
	poetry run flake8 optics_tools/

# 代码格式化
format:
	poetry run black optics_tools/
	poetry run isort optics_tools/

# 清理构建文件
clean:
	rm -rf dist/
	rm -rf build/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# 开发环境设置
dev-setup:
	poetry install --with dev
	pre-commit install

# 发布包
publish:
	poetry publish --build

# 运行CLI工具
cli:
	poetry run python optics_tools/cli.py

# 运行GUI工具
gui:
	poetry run python optics_tools/gui.py

# 初始化数据库
init-db:
	poetry run python optics_tools/init_db.py --init-db

# 帮助信息
help:
	@echo "Available targets:"
	@echo "  install       - Install dependencies with Poetry"
	@echo "  build         - Build all packages (wheel + Nuitka)"
	@echo "  build-wheel   - Build wheel package only"
	@echo "  build-nuitka  - Compile with Nuitka only"
	@echo "  test          - Run tests with coverage"
	@echo "  lint          - Run code linting"
	@echo "  format        - Format code with black and isort"
	@echo "  clean         - Clean build artifacts"
	@echo "  dev-setup     - Set up development environment"
	@echo "  publish       - Publish package to PyPI"
	@echo "  cli           - Run CLI tool"
	@echo "  gui           - Run GUI tool"
	@echo "  init-db       - Initialize database"
	@echo "  help          - Show this help"
