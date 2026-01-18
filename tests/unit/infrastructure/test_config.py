"""
配置管理测试
"""

import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import patch

from optics_tools.infrastructure.config.settings import (
    ConfigManager,
    DatabaseConfig,
    LoggingConfig,
    CLIConfig,
    GUIConfig,
    ComputationConfig,
    SecurityConfig,
    AppConfig,
    get_config_manager,
    get_config,
    init_config,
)


class TestConfigManager:
    """ConfigManager测试类"""

    @pytest.fixture
    def temp_config_file(self):
        """创建临时配置文件"""
        config_content = """
database:
  url: "sqlite:///test.db"
  echo: true
  pool_size: 10
logging:
  level: "DEBUG"
  file: "test.log"
cli:
  default_format: "json"
  colors: false
gui:
  theme: "dark"
  language: "en"
computation:
  max_grid_size: 2048
  max_computation_time: 600
security:
  enable_auth: true
"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(config_content)
            f.flush() # 确保写入磁盘
            yield f.name

        os.unlink(f.name)

    def test_default_config_creation(self):
        """测试默认配置创建"""
        manager = ConfigManager()
        config = manager.config

        assert isinstance(config, AppConfig)
        assert isinstance(config.database, DatabaseConfig)
        assert isinstance(config.logging, LoggingConfig)
        assert isinstance(config.cli, CLIConfig)
        assert isinstance(config.gui, GUIConfig)
        assert isinstance(config.computation, ComputationConfig)
        assert isinstance(config.security, SecurityConfig)

        # Check default values
        assert config.database.url == "sqlite:///./tasks.db"
        assert config.database.echo is False
        assert config.database.pool_size == 5
        assert config.logging.level == "INFO"
        assert config.cli.default_format == "table"
        assert config.cli.colors is True
        assert config.gui.theme == "default"
        assert config.gui.language == "zh-CN"
        assert config.computation.max_grid_size == 1024
        assert config.computation.max_computation_time == 300
        assert config.security.enable_auth is False

    def test_config_from_file(self, temp_config_file):
        """测试从文件加载配置"""
        manager = ConfigManager(temp_config_file)
        config = manager.config
        
        print(f"DEBUG: manager.config_file = {manager.config_file}")
        print(f"DEBUG: config.database.url = {config.database.url}")
        
        assert config.database.url == "sqlite:///test.db"
        assert config.database.echo is True
        assert config.database.pool_size == 10
        assert config.logging.level == "DEBUG"
        assert config.logging.file == "test.log"
        assert config.cli.default_format == "json"
        assert config.cli.colors is False
        assert config.gui.theme == "dark"
        assert config.gui.language == "en"
        assert config.computation.max_grid_size == 2048
        assert config.computation.max_computation_time == 600
        assert config.security.enable_auth is True

    def test_get_config_value(self):
        """测试获取配置值"""
        manager = ConfigManager()

        # Test nested access
        assert manager.get("database.url") == "sqlite:///./tasks.db"
        assert manager.get("database.echo") is False
        assert manager.get("logging.level") == "INFO"
        assert manager.get("cli.default_format") == "table"

        # Test default value
        assert manager.get("nonexistent.key", "default") == "default"
        assert manager.get("nonexistent.key") is None

    def test_set_config_value(self):
        """测试设置配置值"""
        manager = ConfigManager()

        # Test setting existing values
        manager.set("database.url", "sqlite:///new.db")
        assert manager.get("database.url") == "sqlite:///new.db"

        manager.set("logging.level", "ERROR")
        assert manager.get("logging.level") == "ERROR"

        # Test setting invalid key
        with pytest.raises(ValueError):
            manager.set("nonexistent.key", "value")

    def test_save_config(self):
        """测试保存配置"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "test_config.yaml"

            manager = ConfigManager()
            manager.set("database.url", "sqlite:///save_test.db")
            manager.save(str(config_file))

            # Verify file was created and contains expected content
            assert config_file.exists()

            # Load and verify content
            new_manager = ConfigManager(str(config_file))
            assert new_manager.get("database.url") == "sqlite:///save_test.db"

    def test_reload_config(self, temp_config_file):
        """测试重新加载配置"""
        manager = ConfigManager(temp_config_file)
        original_url = manager.get("database.url")

        # Modify config externally
        import yaml

        with open(temp_config_file, "r") as f:
            config_data = yaml.safe_load(f)

        config_data["database"]["url"] = "sqlite:///modified.db"

        with open(temp_config_file, "w") as f:
            yaml.dump(config_data, f)

        # Reload and verify
        manager.reload()
        assert manager.get("database.url") == "sqlite:///modified.db"
        assert manager.get("database.url") != original_url


class TestGlobalConfigFunctions:
    """全局配置函数测试"""

    def test_get_config_manager_singleton(self):
        """测试获取全局配置管理器单例"""
        manager1 = get_config_manager()
        manager2 = get_config_manager()

        assert manager1 is manager2

    def test_get_config(self):
        """测试获取全局配置"""
        config = get_config()
        assert isinstance(config, AppConfig)

    def test_init_config(self):
        """测试初始化配置"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write("database:\n  url: 'sqlite:///init_test.db'\n")
            config_file = f.name

        try:
            init_config(config_file)
            config = get_config()
            assert config.database.url == "sqlite:///init_test.db"
        finally:
            os.unlink(config_file)


class TestEnvironmentVariableOverrides:
    """环境变量覆盖测试"""

    @patch.dict(
        os.environ,
        {
            "DATABASE_URL": "sqlite:///env_test.db",
            "DB_ECHO": "true",
            "LOG_LEVEL": "WARNING",
            "LOG_FILE": "env.log",
            "CLI_DEFAULT_FORMAT": "yaml",
            "CLI_COLORS": "false",
            "GUI_THEME": "light",
            "GUI_LANGUAGE": "en",
            "MAX_GRID_SIZE": "2048",
            "MAX_COMPUTATION_TIME": "600",
            "CACHE_ENABLED": "true",
            "ENABLE_AUTH": "true",
        },
    )
    def test_environment_variable_overrides(self):
        """测试环境变量覆盖配置"""
        manager = ConfigManager()
        config = manager.config

        assert config.database.url == "sqlite:///env_test.db"
        assert config.database.echo is True
        assert config.logging.level == "WARNING"
        assert config.logging.file == "env.log"
        assert config.cli.default_format == "yaml"
        assert config.cli.colors is False
        assert config.gui.theme == "light"
        assert config.gui.language == "en"
        assert config.computation.max_grid_size == 2048
        assert config.computation.max_computation_time == 600
        assert config.computation.cache_enabled is True
        assert config.security.enable_auth is True
