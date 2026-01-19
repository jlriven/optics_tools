"""
配置管理测试
"""
import pytest
import os
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
from optics_tools.infrastructure.config.settings import (
    DatabaseConfig,
    LoggingConfig,
    CLIConfig,
    GUIConfig,
    ComputationConfig,
    SecurityConfig,
    AppConfig,
    ConfigManager,
    get_config_manager,
    get_config,
    init_config
)


class TestConfigClasses:
    """配置类测试"""

    def test_database_config_defaults(self):
        """测试数据库配置默认值"""
        config = DatabaseConfig()
        assert config.url == "sqlite:///./tasks.db"
        assert config.echo is False
        assert config.pool_size == 5
        assert config.max_overflow == 10

    def test_logging_config_defaults(self):
        """测试日志配置默认值"""
        config = LoggingConfig()
        assert config.level == "INFO"
        assert config.file is None
        assert config.format == "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        assert config.max_file_size == 10 * 1024 * 1024
        assert config.backup_count == 5

    def test_cli_config_defaults(self):
        """测试CLI配置默认值"""
        config = CLIConfig()
        assert config.default_format == "table"
        assert config.colors is True
        assert config.page_size == 20

    def test_gui_config_defaults(self):
        """测试GUI配置默认值"""
        config = GUIConfig()
        assert config.theme == "default"
        assert config.language == "zh-CN"
        assert config.auto_refresh is True
        assert config.refresh_interval == 5

    def test_computation_config_defaults(self):
        """测试计算配置默认值"""
        config = ComputationConfig()
        assert config.max_grid_size == 1024
        assert config.max_computation_time == 300
        assert config.cache_enabled is True
        assert config.cache_size == 100
        assert config.parallel_enabled is True
        assert config.max_workers == 4

    def test_security_config_defaults(self):
        """测试安全配置默认值"""
        config = SecurityConfig()
        assert config.secret_key is None
        assert config.token_expire_hours == 24
        assert config.enable_auth is False

    def test_app_config_creation(self):
        """测试应用配置创建"""
        db_config = DatabaseConfig(url="sqlite:///:memory:")
        logging_config = LoggingConfig(level="DEBUG")
        cli_config = CLIConfig(default_format="json")
        gui_config = GUIConfig(theme="dark")
        computation_config = ComputationConfig(max_grid_size=2048)
        security_config = SecurityConfig(secret_key="test_key")

        app_config = AppConfig(
            database=db_config,
            logging=logging_config,
            cli=cli_config,
            gui=gui_config,
            computation=computation_config,
            security=security_config
        )

        assert app_config.database.url == "sqlite:///:memory:"
        assert app_config.logging.level == "DEBUG"
        assert app_config.cli.default_format == "json"
        assert app_config.gui.theme == "dark"
        assert app_config.computation.max_grid_size == 2048
        assert app_config.security.secret_key == "test_key"


class TestConfigManager:
    """配置管理器测试"""

    def test_config_manager_initialization(self):
        """测试配置管理器初始化"""
        manager = ConfigManager()
        assert manager.config is not None
        assert isinstance(manager.config, AppConfig)

    def test_config_manager_with_file(self):
        """测试带配置文件的配置管理器"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({
                "database": {"url": "sqlite:///:memory:"},
                "logging": {"level": "DEBUG"}
            }, f)
            config_file = f.name

        try:
            manager = ConfigManager(config_file)
            assert manager.config.database.url == "sqlite:///:memory:"
            assert manager.config.logging.level == "DEBUG"
        finally:
            os.unlink(config_file)

    def test_find_config_file_default(self):
        """测试查找默认配置文件"""
        manager = ConfigManager()
        config_file = manager._find_config_file()
        assert config_file == "config.yaml"

    @patch.dict(os.environ, {"CONFIG_FILE": "/custom/config.yaml"})
    def test_find_config_file_from_env(self):
        """测试从环境变量查找配置文件"""
        with patch('os.path.exists', return_value=True):
            manager = ConfigManager()
            config_file = manager._find_config_file()
            assert config_file == "/custom/config.yaml"

    def test_load_config_file_yaml(self):
        """测试加载YAML配置文件"""
        config_data = {
            "database": {"url": "sqlite:///:memory:"},
            "logging": {"level": "DEBUG"}
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            import yaml
            yaml.dump(config_data, f)
            config_file = f.name

        try:
            manager = ConfigManager(config_file=config_file)
            loaded_config = manager._load_config_file()
            assert loaded_config["database"]["url"] == "sqlite:///:memory:"
            assert loaded_config["logging"]["level"] == "DEBUG"
        finally:
            os.unlink(config_file)

    def test_load_config_file_json(self):
        """测试加载JSON配置文件"""
        config_data = {
            "database": {"url": "sqlite:///:memory:"},
            "logging": {"level": "DEBUG"}
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_file = f.name

        try:
            manager = ConfigManager(config_file=config_file)
            loaded_config = manager._load_config_file()
            assert loaded_config["database"]["url"] == "sqlite:///:memory:"
            assert loaded_config["logging"]["level"] == "DEBUG"
        finally:
            os.unlink(config_file)

    def test_load_config_file_unsupported_format(self):
        """测试不支持的配置文件格式"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("invalid format")
            config_file = f.name

        try:
            manager = ConfigManager()
            manager.config_file = config_file
            with pytest.raises(ValueError, match="Unsupported config file format"):
                manager._load_config_file()
        finally:
            os.unlink(config_file)

    def test_dict_to_config(self):
        """测试字典转配置"""
        config_dict = {
            "database": {"url": "sqlite:///:memory:", "echo": True},
            "logging": {"level": "DEBUG", "file": "/var/log/app.log"},
            "cli": {"default_format": "json", "colors": False},
            "gui": {"theme": "dark", "language": "en-US"},
            "computation": {"max_grid_size": 2048, "cache_enabled": False},
            "security": {"secret_key": "test_key", "enable_auth": True}
        }

        manager = ConfigManager()
        app_config = manager._dict_to_config(config_dict)

        assert app_config.database.url == "sqlite:///:memory:"
        assert app_config.database.echo is True
        assert app_config.logging.level == "DEBUG"
        assert app_config.logging.file == "/var/log/app.log"
        assert app_config.cli.default_format == "json"
        assert app_config.cli.colors is False
        assert app_config.gui.theme == "dark"
        assert app_config.gui.language == "en-US"
        assert app_config.computation.max_grid_size == 2048
        assert app_config.computation.cache_enabled is False
        assert app_config.security.secret_key == "test_key"
        assert app_config.security.enable_auth is True

    @patch.dict(os.environ, {
        "DATABASE_URL": "postgresql://user:pass@localhost/db",
        "DB_ECHO": "true",
        "LOG_LEVEL": "WARNING",
        "LOG_FILE": "/var/log/app.log",
        "CLI_DEFAULT_FORMAT": "json",
        "CLI_COLORS": "false",
        "GUI_THEME": "dark",
        "GUI_LANGUAGE": "en-US",
        "MAX_GRID_SIZE": "2048",
        "MAX_COMPUTATION_TIME": "600",
        "CACHE_ENABLED": "false",
        "SECRET_KEY": "env_secret_key",
        "ENABLE_AUTH": "true"
    })
    def test_load_from_env(self):
        """测试从环境变量加载配置"""
        manager = ConfigManager()
        config = AppConfig(
            database=DatabaseConfig(),
            logging=LoggingConfig(),
            cli=CLIConfig(),
            gui=GUIConfig(),
            computation=ComputationConfig(),
            security=SecurityConfig()
        )

        manager._load_from_env(config)

        assert config.database.url == "postgresql://user:pass@localhost/db"
        assert config.database.echo is True
        assert config.logging.level == "WARNING"
        assert config.logging.file == "/var/log/app.log"
        assert config.cli.default_format == "json"
        assert config.cli.colors is False
        assert config.gui.theme == "dark"
        assert config.gui.language == "en-US"
        assert config.computation.max_grid_size == 2048
        assert config.computation.max_computation_time == 600
        assert config.computation.cache_enabled is False
        assert config.security.secret_key == "env_secret_key"
        assert config.security.enable_auth is True

    def test_get_config_value(self):
        """测试获取配置值"""
        manager = ConfigManager()
        # Test database config
        url = manager.get("database.url")
        assert url == "sqlite:///./tasks.db"

        # Test logging config
        level = manager.get("logging.level")
        assert level == "INFO"

        # Test non-existent key
        nonexistent = manager.get("nonexistent.key", "default")
        assert nonexistent == "default"

    def test_set_config_value(self):
        """测试设置配置值"""
        manager = ConfigManager()

        # Set database URL
        manager.set("database.url", "sqlite:///:memory:")
        assert manager.config.database.url == "sqlite:///:memory:"

        # Set logging level
        manager.set("logging.level", "DEBUG")
        assert manager.config.logging.level == "DEBUG"

        # Set invalid key
        with pytest.raises(ValueError, match="Invalid config key"):
            manager.set("invalid.key", "value")

    def test_save_config_yaml(self):
        """测试保存YAML配置"""
        with tempfile.NamedTemporaryFile(suffix='.yaml', delete=False) as f:
            config_file = f.name

        try:
            manager = ConfigManager()
            # Modify some config
            manager.set("database.url", "sqlite:///:memory:")
            manager.set("logging.level", "DEBUG")

            manager.save(config_file)

            # Verify file was created and contains correct data
            assert os.path.exists(config_file)
            with open(config_file, 'r') as f:
                import yaml
                saved_config = yaml.safe_load(f)
                assert saved_config["database"]["url"] == "sqlite:///:memory:"
                assert saved_config["logging"]["level"] == "DEBUG"
        finally:
            if os.path.exists(config_file):
                os.unlink(config_file)

    def test_save_config_json(self):
        """测试保存JSON配置"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            config_file = f.name

        try:
            manager = ConfigManager()
            # Modify some config
            manager.set("database.url", "sqlite:///:memory:")
            manager.set("logging.level", "DEBUG")

            manager.save(config_file)

            # Verify file was created and contains correct data
            assert os.path.exists(config_file)
            with open(config_file, 'r') as f:
                saved_config = json.load(f)
                assert saved_config["database"]["url"] == "sqlite:///:memory:"
                assert saved_config["logging"]["level"] == "DEBUG"
        finally:
            if os.path.exists(config_file):
                os.unlink(config_file)

    def test_save_config_unsupported_format(self):
        """测试保存不支持格式的配置"""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
            config_file = f.name

        try:
            manager = ConfigManager()
            with pytest.raises(ValueError, match="Unsupported config file format"):
                manager.save(config_file)
        finally:
            if os.path.exists(config_file):
                os.unlink(config_file)

    def test_reload_config(self):
        """测试重新加载配置"""
        manager = ConfigManager()
        original_url = manager.config.database.url

        # Change config
        manager.set("database.url", "sqlite:///:memory:")
        assert manager.config.database.url == "sqlite:///:memory:"

        # Reload config
        manager.reload()
        assert manager.config.database.url == original_url


class TestGlobalConfigFunctions:
    """全局配置函数测试"""

    @patch('optics_tools.infrastructure.config.settings._config_manager', None)
    def test_get_config_manager_singleton(self):
        """测试配置管理器单例模式"""
        manager1 = get_config_manager()
        manager2 = get_config_manager()

        assert manager1 is manager2
        assert isinstance(manager1, ConfigManager)

    def test_get_config(self):
        """测试获取配置"""
        config = get_config()
        assert isinstance(config, AppConfig)
        assert isinstance(config.database, DatabaseConfig)
        assert isinstance(config.logging, LoggingConfig)

    @patch('optics_tools.infrastructure.config.settings._config_manager', None)
    def test_init_config(self):
        """测试初始化配置"""
        init_config()
        config = get_config()
        assert isinstance(config, AppConfig)

    @patch('optics_tools.infrastructure.config.settings._config_manager', None)
    def test_init_config_with_file(self):
        """测试使用指定文件初始化配置"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"database": {"url": "sqlite:///:memory:"}}, f)
            config_file = f.name

        try:
            init_config(config_file)
            config = get_config()
            assert config.database.url == "sqlite:///:memory:"
        finally:
            os.unlink(config_file)