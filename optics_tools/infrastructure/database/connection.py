"""
数据库连接管理
"""

import os
from typing import Generator
from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.orm import sessionmaker, Session as SQLASession


# 数据库URL配置
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tasks.db")

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("DB_ECHO", "False").lower() == "true",
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_database_engine(config=None):
    """获取数据库引擎"""
    if config is None:
        from ...infrastructure.config.settings import get_config
        config = get_config()

    # Handle both DatabaseConfig and AppConfig objects
    if hasattr(config, 'url'):
        # DatabaseConfig or similar with url attribute
        database_url = config.url
        echo = getattr(config, 'echo', False)
    else:
        # Fallback to environment
        database_url = DATABASE_URL
        echo = os.getenv("DB_ECHO", "False").lower() == "true"

    return create_engine(
        database_url,
        echo=echo,
        connect_args={"check_same_thread": False}
        if "sqlite" in database_url
        else {},
    )


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话

    Yields:
        Session: 数据库会话
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_db_and_tables() -> None:
    """创建数据库和表"""
    from .models import TaskTable, ComputationResultTable, ComputationConfigTable

    SQLModel.metadata.create_all(engine)


def get_engine():
    """获取数据库引擎"""
    return engine


def close_db_connections() -> None:
    """关闭所有数据库连接"""
    engine.dispose()


class DatabaseManager:
    """数据库管理器"""

    def __init__(self, database_url: str = DATABASE_URL):
        self.database_url = database_url
        self.engine = None
        self.session_factory = None

    def initialize(self) -> None:
        """初始化数据库连接"""
        self.engine = create_engine(
            self.database_url,
            echo=os.getenv("DB_ECHO", "False").lower() == "true",
            connect_args={"check_same_thread": False}
            if "sqlite" in self.database_url
            else {},
        )
        self.session_factory = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

        # 创建表
        from .models import TaskTable, ComputationResultTable, ComputationConfigTable

        SQLModel.metadata.create_all(self.engine)

    def get_session(self) -> Session:
        """获取数据库会话"""
        if not self.session_factory:
            self.initialize()
        return self.session_factory()

    def close(self) -> None:
        """关闭数据库连接"""
        if self.engine:
            self.engine.dispose()


# 全局数据库管理器实例
_db_manager: DatabaseManager = None


def get_db_manager() -> DatabaseManager:
    """获取全局数据库管理器实例"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager


def initialize_database(database_url: str = None) -> None:
    """初始化数据库"""
    global _db_manager
    if database_url:
        _db_manager = DatabaseManager(database_url)
    else:
        _db_manager = DatabaseManager()
    _db_manager.initialize()
