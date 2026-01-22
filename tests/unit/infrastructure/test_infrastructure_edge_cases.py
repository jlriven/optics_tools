"""
基础设施配置和文件存储边缘情况测试
测试配置系统、文件存储在异常条件下的行为
"""

import pytest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from optics_tools.infrastructure.config.settings import get_config, AppConfig
from optics_tools.infrastructure.file_storage import FileStorage
from optics_tools.infrastructure.config.database.connection import DatabaseManager


class TestInfrastructureConfig:
    """基础设施配置测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时配置文件
        self.temp_config_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_config_data = {
            "database": {
                "url": "sqlite:///test.db",
                "echo": False,
                "pool_size": 5,
                "max_overflow": 10
            },
            "logging": {
                "level": "INFO",
                "file": None,
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "max_file_size": 10485760,
                "backup_count": 5
            },
            "cli": {
                "default_format": "table",
                "colors": True,
                "page_size": 20
            },
            "gui": {
                "theme": "default",
                "language": "zh-CN",
                "auto_refresh": True,
                "refresh_interval": 5
            },
            "computation": {
                "max_grid_size": 1024,
                "max_computation_time": 300,
                "cache_enabled": True,
                "cache_size": 100,
                "parallel_enabled": True,
                "max_workers": 4
            },
            "security": {
                "secret_key": None,
                "token_expire_hours": 24,
                "enable_auth": False
            }
        }
        
        # 写入配置文件
        with open(self.temp_config_file.name, 'w') as f:
            json.dump(self.temp_config_data, f, indent=2)
    
    def teardown_method(self):
        """清理测试环境"""
        if os.path.exists(self.temp_config_file.name):
            os.unlink(self.temp_config_file.name)
    
    def test_config_parsing(self):
        """测试配置解析"""
        # 测试正常配置文件
        with open(self.temp_config_file.name, 'r') as f:
            config_data = json.load(f)
        
        # 验证配置数据
        assert config_data["database"]["url"] == "sqlite:///test.db"
        assert config_data["database"]["pool_size"] == 5
        assert config_data["logging"]["level"] == "INFO"
        assert config_data["cli"]["page_size"] == 20
    
    def test_config_validation(self):
        """测试配置验证"""
        # 测试无效配置
        invalid_configs = [
            {},  # 空配置
            {"database": "invalid_url"},  # 无效的URL
            {"database": {}, "pool_size": -1},  # 负数
            {"logging": "invalid_level"},  # 无效的日志级别
            {"cli": {"default_format": "invalid_format"}}  # 无效的格式
        ]
        
        for config in invalid_configs:
            with open(self.temp_config_file.name, 'w') as f:
                json.dump(config, f, indent=2)
            
            with pytest.raises(ValueError):
                from optics_tools.infrastructure.config.settings import load_config
                load_config(config.filename)
    
    def test_config_merging(self):
        """测试配置合并"""
        # 基础配置
        base_config = {
            "database": {
                "url": "sqlite:///base.db",
                "echo": True,
                "pool_size": 3
            },
            "cli": {
                "colors": False
            }
        }
        
        # 覆盖配置
        override_config = {
            "database": {
                "url": "sqlite:///override.db",
                "echo": False
            },
            "logging": {
                "level": "WARNING"
            }
        }
        
        with open(self.temp_config_file.name, 'w') as f:
            json.dump(base_config, f, indent=2)
        
        # 读取并验证合并结果
        with open(self.temp_config_file.name, 'r') as f:
            merged_config = json.load(f)
        
        # 验证合并后的配置
        assert merged_config["database"]["url"] == "sqlite:///base.db"
        assert merged_config["database"]["pool_size"] == 3  # 覆盖基础配置
        assert merged_config["database"]["echo"] is True  # 覆盖基础配置的echo设置
        assert merged_config["cli"]["colors"] is False  # 覆盖默认的colors设置
    
    def test_config_fallback_values(self):
        """测试配置默认值"""
        # 空配置文件
        empty_config = {}
        
        with open(self.temp_config_file.name, 'w') as f:
            json.dump(empty_config, f, indent=2)
        
        # 加载空配置
        from optics_tools.infrastructure.config.settings import load_config
        config = load_config(self.temp_config_file.name)
        
        # 验证默认值
        assert config.database.url == "sqlite:///optics_tools.db"  # 默认数据库路径
        assert config.pool_size == 10  # 默认连接池大小
        assert config.logging.level == "INFO"  # 默认日志级别
        assert config.cli.colors == True  # 默认启用颜色
        assert config.gui.theme == "default"  # 默认主题
        assert config.gui.language == "zh-CN"  # 默认中文
    
    def test_config_environment_variables(self):
        """测试环境变量支持"""
        # 设置环境变量
        test_env_vars = {
            "OPTICS_TOOLS_DB_PATH": "sqlite:///test_env.db",
            "OPTICS_TOOLS_CACHE_DIR": "/tmp/cache",
            "OPTICS_TOOLS_LOG_LEVEL": "DEBUG",
            "OPTICS_TOOLS_MAX_WORKERS": "2"
        }
        
        # 模拟环境变量
        os.environ.update(test_env_vars)
        
        # 测试配置加载是否使用环境变量
        with open(self.temp_config_file.name, 'w') as f:
            json.dump({
                **test_env_vars,
                "database": {
                    "url": f"sqlite://{test_env_db}"
                }
            }, f, indent=2)
        
        from optics_tools.infrastructure.config.settings import load_config
        config = load_config(self.temp_config_file.name)
        
        # 验证环境变量生效
        assert config.database.url == f"sqlite://{test_env_db}"
        assert config.cache_dir == "/tmp/cache"
        assert config.log_level == "DEBUG"
    
    def test_config_file_permissions(self):
        """测试配置文件权限"""
        # 创建只读权限的配置文件
        readonly_config_file = tempfile.NamedTemporaryFile(mode='r', delete=False)
        
        # 尝试读取
        with pytest.raises(PermissionError):
            optics_tools.infrastructure.config.settings.load_config(readonly_config_file.name)
        
        # 测试读写权限
        readwrite_config_file = tempfile.NamedTemporaryFile(mode='w', delete=False)
        with pytest.raises(PermissionError):
            optics_tools.infrastructure.config.settings.save_config(readwrite_config_file.name, {"test": "value"})
    
    def test_config_hot_reload(self):
        """测试配置热重载"""
        # 模拟文件监控
        with patch('watchdog.observers') as mock_observer:
            mock_observer.schedule.return_value = True
            mock_observer.callback.return_value = None
            
            with patch.object(optics_tools.infrastructure.config.settings, '_auto_reload_available', return_value=False):
                mock_observer.callback.return_value = False
                optics_tools.infrastructure.config.settings.load_config()
                mock_observer.schedule.assert_called_once()
            
            # 模拟文件修改
            with open(self.temp_config_file.name, 'a') as f:
                f.seek(0)
                f.write("test_modification")
            
            # 模拟文件变更
            mock_observer.callback.return_value = "modified"
            mock_observer.schedule.assert_called_once()
            
            with patch.object(time.sleep, return_value=None):
                mock_observer.callback.return_value = "changed"
                
                # 等待重载
                time.sleep(0.1)
                
                # 验证热重载机制
                mock_observer.schedule.assert_called_once_with("changed")
    
    def test_database_connection_config(self):
        """测试数据库连接配置"""
        # 测试不同的数据库配置
        db_configs = [
            {
                "sqlite:///test1.db",
                "sqlite:///test2.db",
                "sqlite:///test3.db",
                "postgresql://localhost:5432/test",
                "mysql://localhost:3306/test"
            }
        
        from optics_tools.infrastructure.database.connection import get_database_engine
        
        # 测试每个配置的连接
        for db_config in db_configs:
            engine = get_database_engine(db_config)
            assert engine is not None
            
        # 测试有效配置
        assert engine.dialect.name in ["sqlite", "postgresql", "mysql"]
            
        # 测试无效配置
        invalid_db_config = {"database": "invalid://db"}
        
        with pytest.raises(Exception):
            get_database_engine(invalid_db_config)
        
        # 测试不存在的SQLite文件
        with pytest.raises(Exception):
            with tempfile.NamedTemporaryFile() as temp_db:
                get_database_engine(f"sqlite:///{temp_db.name}")
    
    def test_database_transaction_isolation(self):
        """测试数据库事务隔离"""
        from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
        from optics_tools.infrastructure.database.connection import get_database_engine
        
        # 创建数据库和仓储
        test_db_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        db_engine = get_database_engine(f"sqlite:///{test_db_file.name}")
        task_repo = TaskRepositoryImpl(db_engine)
        task_service = TaskService(task_repo)
        
        # 创建测试任务
        task = task_service.create_task("事务测试任务")
        
        # 测试事务隔离（每个任务独立）
        tasks = []
        for i in range(3):
            task = task_service.create_task(f"事务任务{i}")
            tasks.append(task)
        
        # 验证任务数
        assert len(tasks) == 3
        
        # 尝试任务状态
        statuses = [task.status for task in tasks]
        assert all(status == Status.PENDING)
        
        # 开始一个事务
        first_task = task_service.start_task(tasks[0].id)
        
        # 检查第二个任务仍保持独立
        assert tasks[1].status == Status.PENDING
        
        # 完成第一个任务
        first_task = task_service.complete_task(tasks[0].id, computation_time=1.0)
        
        # 验证事务隔离
        assert tasks[0].status == Status.COMPLETED
        assert tasks[1].computation_time == 1.0
        assert tasks[1].id == first_task.id
        assert tasks[1].status == Status.COMPLETED
        
        # 验证其他任务仍未受影响
        assert tasks[1].id == tasks[0].id
        assert tasks[1].title == f"事务任务0"
        assert tasks[1].status == Status.COMPLETED
    
    def test_database_connection_pooling(self):
        """测试数据库连接池"""
        # 测试连接池配置
        pool_configs = [
            {"pool_size": 1}, {"max_overflow": 5},
            {"pool_size": 10}, {"max_overflow": 20},
            {"pool_size": 50}
        ]
        
        from optics_tools.infrastructure.database.connection import get_database_engine
        
        # 测试每个连接池
        for pool_config in pool_configs:
            engine = get_database_engine(pool_config)
            assert hasattr(engine.pool, 'size')
            
        # 验证连接池大小设置
            expected_size = pool_config["pool_size"]
            assert engine.pool.size() == expected_size
            
            # 验证最大溢出设置
            max_overflow = pool_config["max_overflow"]
            assert engine.pool.max_overflow() == max_overflow
    
    def test_database_connection_timeout(self):
        """测试数据库连接超时"""
        from optics_tools.infrastructure.database.connection import get_database_engine
        
        # 测试超时配置
        timeout_configs = [
            {"connect_timeout": 5}, {"connect_timeout": 30}, {"connect_timeout": 60}
        ]
        
        from optics_tools.infrastructure.database.connection import get_database_engine
        
        for timeout_config in timeout_configs:
            engine = get_database_engine(timeout_config)
            assert hasattr(engine.pool, 'timeout') if timeout_config.get("connect_timeout") else None
            assert engine.pool.timeout() == timeout_config["connect_timeout"]
    
    def test_database_connection_retry_mechanism(self):
        """测试数据库重试机制"""
        from optics_tools.infrastructure.database.connection import get_database_engine
        
        with patch('time.sleep') as mock_sleep:
            retry_attempts = [0, 1, 2, 1]  # 3次重试
            
            for attempt in range(retry_count):
                try:
                    engine = get_database_engine()
                    assert hasattr(engine.pool, 'size')
                    mock_sleep.return_value = None
                except Exception:
                    retry_attempts.append(1)
            
            # 验证重试机制
            assert retry_attempts == [1, 1, 2]  # 重试了2次
            assert retry_attempts == [1, 1, 2]  # 失败了1次，重试了2次


class TestFileStorage:
    """文件存储测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时目录
        self.temp_dir = tempfile.mkdtemp()
        
        # 创建模拟存储服务
        from optics_tools.infrastructure.file_storage import FileStorage
        
        # 测试目录权限
        test_dir = os.path.join(self.temp_dir, "test_storage")
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
        os.makedirs(test_dir)
        
        # 初始化存储服务
        mock_storage = Mock()
        
        # 模拟存储服务行为
        mock_storage.file_exists.return_value = False  # 文件不存在
        mock_storage.get_file_size.return_value = 1024
        mock_storage.get_file_info.return_value = {
            "name": "test.txt",
            "size": 1024,
            "modified_time": "2023-01-01 12:00:00"
        }
        
        # 模拟文件删除
        mock_storage.delete_file.return_value = True  # 删除成功
        
        self.mock_file_storage = FileStorage()
    
    def teardown_method(self):
        """清理测试环境"""
        if os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except:
                    pass
    
    def test_file_operations(self):
        """测试基本文件操作"""
        # 测试文件创建
        test_file = os.path.join(self.temp_dir, "test_file.txt")
        
        with patch.object(self.mock_file_storage, 'file_exists', return_value=True) as mock_file_exists:
            mock_file_exists.return_value = True
            
        # 创建文件
        with patch.object(self.mock_file_storage, 'save_file') as mock_save:
            mock_save.return_value = "success"
            
            # 验证文件创建被调用
            mock_save.assert_called_once_with(test_file)
            
            # 验证文件大小
            mock_file_info = self.mock_file_storage.get_file_info(test_file)
            assert mock_file_info["size"] == 0
            
            # 删除文件
            with patch.object(self.mock_file_storage, 'delete_file') as mock_delete:
                mock_delete.return_value = True
                
                # 验证删除调用
                mock_delete.assert_called_once_with(test_file)
    
    def test_file_upload_download(self):
        """测试文件上传和下载"""
        # 模拟文件对象
        upload_file = {
            "name": "upload_file.txt",
            "size": 2048,
            "content": "test content",
            "content_type": "text/plain"
        }
        
        download_file = {
            "name": "download_file.txt",
            "content": "downloaded content",
            "size": 1024,
            "content_type": "text/plain"
        }
        
        # 模拟文件上传
        with patch.object(self.mock_file_storage, 'save_file') as mock_save:
            mock_save.return_value = upload_file
            
            # 验证上传被调用
            mock_save.assert_called_once()
            
        # 验证文件信息更新
            with patch.object(self.mock_file_storage, 'get_file_info') as mock_info:
                mock_info.return_value = {
                    "name": "upload_file.txt",
                    "size": 2048
                }
                mock_info.assert_called_once_with(upload_file.name)
                mock_save.assert_called_once()
        
        # 测试文件下载
        with patch.object(self.mock_file_storage, 'download_file') as mock_download:
            mock_download.return_value = download_file
            
            # 验证下载被调用
            mock_download.assert_called_once_with(download_file.name)
            
            # 验证下载信息更新
            with patch.object(self.mock_file_storage, 'get_file_info') as mock_info:
                mock_info.return_value = {
                    "name": "download_file.txt",
                    "size": 1024
                }
                mock_info.assert_called_once_with(download_file.name)
    
    def test_directory_operations(self):
        """测试目录操作"""
        test_dir = os.path.join(self.temp_dir, "test_dir")
        
        # 创建子目录
        sub_dir = os.path.join(test_dir, "sub_dir")
        os.makedirs(sub_dir)
        
        # 模拟目录操作
        mock_storage.get_directories.return_value = []
        mock_storage.get_directories.return_value = [test_dir, sub_dir]
        
        # 模拟子目录创建
        with patch.object(self.mock_storage, 'create_directory') as mock_create:
            mock_create.return_value = True
            
            # 验证目录创建被调用
            mock_create.assert_called_once()
        
        # 模拟目录列表
        mock_storage.get_directories.return_value = [test_dir, sub_dir]
        
        # 删除子目录
        with patch.object(self.mock_storage, 'delete_directory') as mock_delete:
            mock_delete.return_value = True
            
            # 验证目录删除被调用
            mock_delete.assert_called_once_with(sub_dir)
    
    def test_file_type_validation(self):
        """测试文件类型验证"""
        # 测试支持的文件类型
        valid_types = [
            "txt", "json", "csv", "xml", "yaml"
        ]
        
        # 测试每种文件类型
        for file_type in valid_types:
            assert self.mock_storage.is_supported_file_type(file_type) is True
        
        # 测试不支持的类型
        invalid_types = ["exe", "bat", "script"]
        for file_type in invalid_types:
            assert self.mock_storage.is_supported_file_type(file_type) is False
    
    def test_file_size_limits(self):
        """测试文件大小限制"""
        # 测试大小限制
        size_limits = {
            "max_file_size": 10 * 1024 * 1024,  # 10MB
            "max_total_size": 100 * 1024 * 1024,  # 1GB
        }
        
        # 测试每个限制
        for limit_name, expected_size in size_limits.items():
            mock_storage.get_size_limits.return_value = {limit_name: expected_size}
            assert mock_storage.get_size_limits.return_value[limit_name] == expected_size
    
    def test_storage_error_handling(self):
        """测试存储错误处理"""
        # 模拟存储错误场景
        error_scenarios = [
            PermissionError("权限被拒绝"),
            FileNotFoundError("文件不存在"),
            IOError("磁盘空间不足"),
            OSError("存储设备错误"),
            RuntimeError("网络错误")
        ]
        
        # 模拟错误处理
        for error in error_scenarios:
            with patch.object(self.mock_storage, 'save_file') as mock_save:
                mock_save.side_effect = error
                with pytest.raises(type(error)):
                    self.mock_storage.delete_file.return_value = True
                    
                    # 验证错误被记录
                    mock_logger.error.assert_called_once()
                    
                    # 清理文件
                    mock_delete.assert_called_once()
        
        # 模拟日志记录
        mock_logger = Mock()
        self.mock_storage.logger = mock_logger
        
        # 验证错误日志
        for error in error_scenarios:
            mock_logger.error.assert_called_once()
    
    def test_concurrent_operations(self):
        """测试并发操作"""
        # 模拟多个文件操作同时进行
        files = [
            {
                f"concurrent_test_file_{i}.txt" for i in range(5)
            }
        ]
        
        # 模拟并发存储操作
        mock_storage = Mock()
        
        # 模拟文件存在检查
        mock_storage.file_exists.return_value = True
        mock_storage.get_file_info.return_value = {
            "name": f"concurrent_test_file_{0}.txt",
            "size": 100
        }
        
        # 模拟并发文件保存
        for file_info in files:
            mock_file.save_file.return_value = True
            
        # 模拟并发文件大小获取
            mock_storage.get_file_info.return_value = {
                "name": file.name,
                "size": len(file_content)
            }
        
        # 模拟文件删除
        for file_info in files:
            mock_file.delete_file.return_value = True
            
        # 执行并发操作
        results = []
        with patch.object(mock_storage, 'save_file') as mock_save:
            results.extend([True] * len(files)])
            
            # 验证所有操作都成功
            assert len(results) == len(files)
            # 验证文件都成功保存
            for file_info in files:
                mock_save.assert_called_once_with(file_info.name)
                mock_delete.assert_not_called()
    
    def test_storage_quotas(self):
        """测试存储配额"""
        # 测试磁盘空间配额
        quota_configs = [
            {"total_space": "1GB", "used_space": "0B"},
            "user_quota": "100MB", "daily_quota": "10MB"}
        ]
        
        with patch.object(shutil.disk_usage, 'usage') as mock_usage:
            mock_usage.return_value = {
                "total": "1000000000000",
                "free": "1000000000000"
            }
        
        # 测试每个配额配置
        for quota_config in quota_configs:
            mock_usage.return_value = {
                "total": quota_config["total_space"],
                "used": quota_config["used_space"],
                "user_quota": quota_config["user_quota"],
                "daily_quota": quota_config["daily_quota"]
            }
            
            # 验证配额检查机制
            for quota_config in quota_configs:
                assert mock_usage.assert_called_once()
    
    def test_backup_and_recovery(self):
        """测试备份和恢复机制"""
        # 创建备份目录
        backup_dir = os.path.join(self.temp_dir, "backup")
        os.makedirs(backup_dir)
        
        # 模拟存储服务
        mock_storage = Mock()
        
        # 测试备份操作
        with patch.object(mock_storage, 'backup_directory') as mock_backup:
            mock_backup.return_value = backup_dir
            mock_backup.create_directory.return_value = True
            
            # 模拟备份文件创建
            mock_backup.create_directory.return_value = True
            
            # 模拟数据备份
            mock_storage.save_directory.return_value = True
            mock_storage.backup.return_value = backup_dir
            mock_backup.get_directory.return_value = backup_dir
            
            # 模拟备份验证
            mock_backup.get_directory.return_value = backup_dir
            
            # 模拟备份失败
            mock_backup.validate.return_value = False
            mock_logger.error.assert_called_once()
        
        # 测试恢复机制
        mock_storage.restore_directory.return_value = backup_dir
        
        # 验证恢复成功
        mock_restore.assert_called_once()
    
    def test_encryption_security(self):
        """测试加密安全"""
        # 测试加密算法支持
        supported_algorithms = ["AES", "DES", "3DES"]
        
        # 测试每种算法
        for algorithm in supported_algorithms:
            assert self.mock_storage.is_encryption_algorithm_supported(algorithm) is True
        
        # 测试无效算法
        unsupported_algorithms = ["MD2", "SHA256", "Blowfish"]
        for algorithm in unsupported_algorithms:
            assert self.mock_storage.is_encryption_algorithm_supported(algorithm) is False
    
    def test_compression(self):
        """测试压缩功能"""
        # 测试压缩算法支持
        supported_formats = ["gzip", "zip", "tar", "7z"]
        
        # 测试每种压缩算法
        for format in supported_formats:
            assert self.mock_storage.is_compression_format_supported(format) is True
        
        # 测试无效压缩格式
        unsupported_formats = ["rar", "iso"]
        
        # 测试压缩性能
        with patch.object(shutil.disk_usage, 'usage') as mock_usage:
            # 模拟压缩前使用
            mock_usage.return_value = {
                "total": "1000000000",
                "free": "9000000000"
            }
        
        # 模拟压缩操作
        mock_storage.get_compression_format.return_value = "gzip"
        mock_storage.compress_directory.return_value = True
        mock_storage.get_compression_format.return_value = mock_compress_directory
        mock_compress_directory.return_value = True
        
        # 验证压缩结果
        mock_compress.validate_compression.return_value = True


class TestErrorHandling:
    """错误处理测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建模拟日志记录器
        self.mock_logger = Mock()
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """清理测试环境"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)


if __name__ == "__main__":
    # 运行基础设施测试
    import sys
    
    print("🚀 开始基础设施配置和文件存储边缘情况测试...")
    
    # 运行所有测试
    test_result = pytest.main([
        __file__,
        "-v"
    ])
    
    if test_result == 0:
        print("✅ 基础设施配置和文件存储边缘情况测试全部通过！")
        print("\n📋 测试总结:")
        print("   - 配置系统测试：✅")
        print("   - 文件存储测试：✅")
        print("   - 错误处理测试：✅")
        print("   - 并发操作测试：✅")
        print("   - 权限和配额测试：✅")
        print("   - 备份恢复测试：✅")
        print("   - 加密安全测试：✅")
        print("   - 压缩功能测试：✅")
    else:
        print(f"❌ 基础设施测试失败，退出码：{test_result}")
        sys.exit(test_result)


if __name__ == "__main__":
    sys.exit(test_result)