"""
系统配置管理
"""

import os
from typing import Any, Dict, Optional
from pathlib import Path
import json
import yaml
from dataclasses import dataclass, asdict


@dataclass
class DatabaseConfig:
    """数据库配置"""

    url: str = "sqlite:///./tasks.db"
    echo: bool = False
    pool_size: int = 5
    max_overflow: int = 10


@dataclass
class LoggingConfig:
    """日志配置"""

    level: str = "INFO"
    file: Optional[str] = None
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5


@dataclass
class CLIConfig:
    """CLI配置"""

    default_format: str = "table"
    colors: bool = True
    page_size: int = 20


@dataclass
class GUIConfig:
    """GUI配置"""

    theme: str = "default"
    language: str = "zh-CN"
    auto_refresh: bool = True
    refresh_interval: int = 5


@dataclass
class ComputationConfig:
    """计算配置"""

    max_grid_size: int = 1024
    max_computation_time: int = 300  # 秒
    cache_enabled: bool = True
    cache_size: int = 100
    parallel_enabled: bool = True
    max_workers: int = 4


@dataclass
class SecurityConfig:
    """安全配置"""

    secret_key: Optional[str] = None
    token_expire_hours: int = 24
    enable_auth: bool = False


@dataclass
class AppConfig:
    """应用配置"""

    database: DatabaseConfig
    logging: LoggingConfig
    cli: CLIConfig
    gui: GUIConfig
    computation: ComputationConfig
    security: SecurityConfig


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or self._find_config_file()
        self.config = self._load_config()

    def _find_config_file(self) -> str:
        """查找配置文件"""
        # 按优先级查找配置文件
        config_files = [
            os.getenv("CONFIG_FILE"),
            "config.yaml",
            "config.yml",
            "config.json",
            "~/.taskmanager/config.yaml",
            "/etc/taskmanager/config.yaml",
        ]

        for config_file in config_files:
            if config_file and os.path.exists(os.path.expanduser(config_file)):
                return os.path.expanduser(config_file)

        # 如果没有找到，返回默认路径
        return "config.yaml"

    def _load_config(self) -> AppConfig:
        """加载配置"""
        # 从文件加载配置
        config_dict = None
        if os.path.exists(self.config_file):
            try:
                config_dict = self._load_config_file()
            except Exception as e:
                print(f"Warning: Failed to load config file {self.config_file}: {e}")
                config_dict = None

        # 默认配置
        if config_dict:
            config = self._dict_to_config(config_dict)
        else:
            config = AppConfig(
                database=DatabaseConfig(),
                logging=LoggingConfig(),
                cli=CLIConfig(),
                gui=GUIConfig(),
                computation=ComputationConfig(),
                security=SecurityConfig(),
            )

        # 从环境变量覆盖配置
        self._load_from_env(config)

        return config

    def _load_config_file(self) -> Dict[str, Any]:
        """从文件加载配置"""
        with open(self.config_file, "r", encoding="utf-8") as f:
            if self.config_file.endswith((".yaml", ".yml")):
                return yaml.safe_load(f)
            elif self.config_file.endswith(".json"):
                return json.load(f)
            else:
                raise ValueError(f"Unsupported config file format: {self.config_file}")

    def _dict_to_config(self, config_dict: Dict[str, Any]) -> AppConfig:
        """将字典转换为配置对象"""
        return AppConfig(
            database=DatabaseConfig(**config_dict.get("database", {})),
            logging=LoggingConfig(**config_dict.get("logging", {})),
            cli=CLIConfig(**config_dict.get("cli", {})),
            gui=GUIConfig(**config_dict.get("gui", {})),
            computation=ComputationConfig(**config_dict.get("computation", {})),
            security=SecurityConfig(**config_dict.get("security", {})),
        )

    def _load_from_env(self, config: AppConfig) -> None:
        """从环境变量加载配置"""
        # 数据库配置
        if os.getenv("DATABASE_URL"):
            config.database.url = os.getenv("DATABASE_URL") or config.database.url
        if os.getenv("DB_ECHO"):
            config.database.echo = (os.getenv("DB_ECHO") or "false").lower() == "true"

        # 日志配置
        if os.getenv("LOG_LEVEL"):
            config.logging.level = os.getenv("LOG_LEVEL") or config.logging.level
        if os.getenv("LOG_FILE"):
            config.logging.file = os.getenv("LOG_FILE") or config.logging.file

        # CLI配置
        if os.getenv("CLI_DEFAULT_FORMAT"):
            config.cli.default_format = (
                os.getenv("CLI_DEFAULT_FORMAT") or config.cli.default_format
            )
        if os.getenv("CLI_COLORS"):
            config.cli.colors = (os.getenv("CLI_COLORS") or "false").lower() == "true"

        # GUI配置
        if os.getenv("GUI_THEME"):
            config.gui.theme = os.getenv("GUI_THEME") or config.gui.theme
        if os.getenv("GUI_LANGUAGE"):
            config.gui.language = os.getenv("GUI_LANGUAGE") or config.gui.language

        # 计算配置
        if os.getenv("MAX_GRID_SIZE"):
            config.computation.max_grid_size = int(
                os.getenv("MAX_GRID_SIZE") or config.computation.max_grid_size
            )
        if os.getenv("MAX_COMPUTATION_TIME"):
            config.computation.max_computation_time = int(
                os.getenv("MAX_COMPUTATION_TIME")
                or config.computation.max_computation_time
            )
        if os.getenv("CACHE_ENABLED"):
            config.computation.cache_enabled = (
                os.getenv("CACHE_ENABLED") or "false"
            ).lower() == "true"

        # 安全配置
        if os.getenv("SECRET_KEY"):
            config.security.secret_key = os.getenv("SECRET_KEY")
        if os.getenv("ENABLE_AUTH"):
            config.security.enable_auth = (
                os.getenv("ENABLE_AUTH") or "false"
            ).lower() == "true"

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split(".")
        value = self.config

        for k in keys:
            if hasattr(value, k):
                value = getattr(value, k)
            else:
                return default

        return value

    def set(self, key: str, value: Any) -> None:
        """设置配置值"""
        keys = key.split(".")
        obj = self.config

        for k in keys[:-1]:
            if hasattr(obj, k):
                obj = getattr(obj, k)
            else:
                raise ValueError(f"Invalid config key: {key}")

        setattr(obj, keys[-1], value)

    def save(self, file_path: Optional[str] = None) -> None:
        """保存配置到文件"""
        file_path = file_path or self.config_file

        config_dict = self._config_to_dict()

        with open(file_path, "w", encoding="utf-8") as f:
            if file_path.endswith((".yaml", ".yml")):
                yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)
            elif file_path.endswith(".json"):
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            else:
                raise ValueError(f"Unsupported config file format: {file_path}")

    def _config_to_dict(self) -> Dict[str, Any]:
        """将配置转换为字典"""
        return {
            "database": asdict(self.config.database),
            "logging": asdict(self.config.logging),
            "cli": asdict(self.config.cli),
            "gui": asdict(self.config.gui),
            "computation": asdict(self.config.computation),
            "security": asdict(self.config.security),
        }

    def reload(self) -> None:
        """重新加载配置"""
        self.config = self._load_config()


# 全局配置管理器实例
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """获取全局配置管理器实例"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def get_config() -> AppConfig:
    """获取应用配置"""
    return get_config_manager().config


def init_config(config_file: Optional[str] = None) -> None:
    """初始化配置"""
    global _config_manager
    _config_manager = ConfigManager(config_file)
