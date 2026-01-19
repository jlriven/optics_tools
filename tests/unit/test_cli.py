"""
CLI模块测试
"""
import pytest
from unittest.mock import patch, MagicMock
import sys
import os
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    import optics_tools.cli
    CLI_MODULE = optics_tools.cli
except ImportError as e:
    print(f"Failed to import optics_tools.cli: {e}")
    CLI_MODULE = None


class TestCLI:
    """CLI模块测试类"""

    @pytest.fixture
    def mock_argv(self):
        """模拟命令行参数"""
        return MagicMock()

    def test_cli_import(self):
        """测试CLI模块导入"""
        assert CLI_MODULE is not None

    def test_cli_main_block_exists(self):
        """测试CLI模块有main执行块"""
        # 检查CLI模块是否有if __name__ == "__main__"块
        import inspect
        source = inspect.getsource(CLI_MODULE)

        assert 'if __name__ == "__main__":' in source
        assert 'app()' in source

    def test_cli_relative_import(self):
        """测试CLI模块的相对导入"""
        # 检查CLI模块是否有相对导入
        import inspect
        source = inspect.getsource(CLI_MODULE)

        assert 'from .presentation.cli.main import app' in source

    def test_cli_script_shebang(self):
        """测试CLI脚本的shebang"""
        import inspect

        # 检查文件内容
        source = inspect.getsource(CLI_MODULE)
        assert source.startswith('#!/usr/bin/env python3')

    def test_cli_module_docstring(self):
        """测试CLI模块文档字符串"""
        assert CLI_MODULE.__doc__ == "\n光学工具包CLI入口\n"

    def test_cli_imports(self):
        """测试CLI模块导入"""
        # 验证关键导入
        assert hasattr(CLI_MODULE, 'sys')
        assert hasattr(CLI_MODULE, 'app')