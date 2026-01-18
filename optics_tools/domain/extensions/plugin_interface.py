"""
插件接口
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class Plugin(ABC):
    """插件基类"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """插件名称"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """插件版本"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """插件描述"""
        pass
    
    @property
    def author(self) -> Optional[str]:
        """插件作者"""
        return None
    
    @property
    def dependencies(self) -> List[str]:
        """插件依赖"""
        return []
    
    @abstractmethod
    def initialize(self, context: 'PluginContext') -> None:
        """初始化插件"""
        pass
    
    @abstractmethod
    def shutdown(self) -> None:
        """关闭插件"""
        pass
    
    def get_info(self) -> Dict[str, Any]:
        """获取插件信息"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "dependencies": self.dependencies
        }


class PluginContext:
    """插件上下文"""
    
    def __init__(self, config: Dict[str, Any], logger: Any):
        self.config = config
        self.logger = logger
        self._services: Dict[str, Any] = {}
    
    def register_service(self, name: str, service: Any) -> None:
        """注册服务"""
        self._services[name] = service
    
    def get_service(self, name: str) -> Optional[Any]:
        """获取服务"""
        return self._services.get(name)
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """获取配置"""
        return self.config.get(key, default)


class PluginLifecycle:
    """插件生命周期状态"""
    UNLOADED = "unloaded"
    LOADING = "loading"
    LOADED = "loaded"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    ERROR = "error"


class PluginMetadata:
    """插件元数据"""
    
    def __init__(
        self,
        name: str,
        version: str,
        description: str,
        author: Optional[str] = None,
        dependencies: Optional[List[str]] = None,
        min_system_version: Optional[str] = None,
        max_system_version: Optional[str] = None,
        tags: Optional[List[str]] = None
    ):
        self.name = name
        self.version = version
        self.description = description
        self.author = author
        self.dependencies = dependencies or []
        self.min_system_version = min_system_version
        self.max_system_version = max_system_version
        self.tags = tags or []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "dependencies": self.dependencies,
            "min_system_version": self.min_system_version,
            "max_system_version": self.max_system_version,
            "tags": self.tags
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PluginMetadata':
        """从字典创建元数据"""
        return cls(
            name=data["name"],
            version=data["version"],
            description=data["description"],
            author=data.get("author"),
            dependencies=data.get("dependencies", []),
            min_system_version=data.get("min_system_version"),
            max_system_version=data.get("max_system_version"),
            tags=data.get("tags", [])
        )