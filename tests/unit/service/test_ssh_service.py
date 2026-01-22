"""
SSH服务测试
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
import tempfile
import os

from optics_tools.service.ssh_service import (
    SSHConfig,
    RemoteCommand,
    CommandResult,
    SSHExecutionService,
    SSHConnectionPool
)


class TestSSHConfig:
    """SSH配置测试"""

    @pytest.fixture
    def basic_config(self):
        """基础配置"""
        return SSHConfig(
            host="test.example.com",
            username="testuser",
            password="testpass"
        )

    def test_ssh_config_creation(self, basic_config):
        """测试SSH配置创建"""
        assert basic_config.host == "test.example.com"
        assert basic_config.username == "testuser"
        assert basic_config.password == "testpass"
        assert basic_config.port == 22

    def test_ssh_config_with_custom_port(self):
        """测试自定义端口配置"""
        config = SSHConfig(
            host="test.example.com",
            username="testuser",
            password="testpass",
            port=2222
        )
        assert config.port == 2222

    def test_ssh_config_with_key_file(self):
        """测试密钥文件配置"""
        config = SSHConfig(
            host="test.example.com",
            username="testuser",
            key_file="/path/to/key",
            passphrase="keypass"
        )
        assert config.key_file == "/path/to/key"
        assert config.passphrase == "keypass"


class TestRemoteCommand:
    """远程命令测试"""

    def test_remote_command_creation(self):
        """测试远程命令创建"""
        cmd = RemoteCommand(
            command="ls -la",
            working_dir="/home/user",
            environment={"PATH": "/usr/bin:/bin"},
            timeout=120,
            capture_output=True
        )

        assert cmd.command == "ls -la"
        assert cmd.working_dir == "/home/user"
        assert cmd.environment == {"PATH": "/usr/bin:/bin"}
        assert cmd.timeout == 120
        assert cmd.capture_output is True

        # 测试默认值
        default_cmd = RemoteCommand("echo hello")
        assert default_cmd.command == "echo hello"
        assert default_cmd.working_dir is None
        assert default_cmd.environment is None
        assert default_cmd.timeout == 300
        assert default_cmd.capture_output is True


class TestCommandResult:
    """命令结果测试"""

    def test_command_result_creation(self):
        """测试命令结果创建"""
        start_time = datetime.now()
        end_time = datetime.now()

        result = CommandResult(
            command="test command",
            exit_code=0,
            stdout="output line",
            stderr="error line",
            start_time=start_time,
            end_time=end_time,
            success=True
        )

        assert result.command == "test command"
        assert result.exit_code == 0
        assert result.stdout == "output line"
        assert result.stderr == "error line"
        assert result.start_time == start_time
        assert result.end_time == end_time
        assert result.success is True
        assert result.duration >= 0

    def test_command_result_failed(self):
        """测试失败命令结果"""
        start_time = datetime.now()
        end_time = datetime.now()

        result = CommandResult(
            command="failed command",
            exit_code=1,
            stdout="",
            stderr="error",
            start_time=start_time,
            end_time=end_time,
            success=False
        )

        assert result.exit_code == 1
        assert result.success is False


@pytest.fixture
def ssh_config():
    """SSH配置fixture"""
    return SSHConfig(
        host="test.example.com",
        username="testuser",
        password="testpass",
        port=22,
        timeout=30
    )


class TestSSHExecutionService:
    """SSH执行服务测试"""

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_ssh_service_connection_success(self, mock_ssh_client, ssh_config):
        """测试SSH服务连接成功"""
        mock_client = Mock()
        mock_client.connect.return_value = None
        mock_ssh_client.return_value = mock_client

        service = SSHExecutionService(ssh_config)
        result = service.connect()

        assert result is True
        mock_client.connect.assert_called_once()
        mock_client.set_missing_host_key_policy.assert_called_once()

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_ssh_service_connection_failure(self, mock_ssh_client, ssh_config):
        """测试SSH服务连接失败"""
        mock_client = Mock()
        mock_client.connect.side_effect = Exception("Connection failed")
        mock_ssh_client.return_value = mock_client

        service = SSHExecutionService(ssh_config)
        result = service.connect()

        assert result is False

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_ssh_service_connection_with_key_file(self, mock_ssh_client):
        """测试SSH服务使用私钥连接"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.pem') as f:
            f.write("fake private key")
            key_file = f.name

        try:
            config_with_key = SSHConfig(
                host="test.example.com",
                username="testuser",
                key_file=key_file,
                passphrase="testpass"
            )

            mock_client = Mock()
            mock_client.connect.return_value = None
            mock_ssh_client.return_value = mock_client

            service = SSHExecutionService(config_with_key)
            result = service.connect()

            assert result is True
            call_kwargs = mock_client.connect.call_args.kwargs
            assert 'key_filename' in call_kwargs
            assert call_kwargs['key_filename'] == key_file
            assert call_kwargs['passphrase'] == 'testpass'
        finally:
            if os.path.exists(key_file):
                os.unlink(key_file)

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_execute_command_success(self, mock_ssh_client, ssh_config):
        """测试命令执行成功"""
        mock_client = Mock()

        mock_stdin = Mock()
        mock_stdout = Mock()
        mock_stderr = Mock()
        mock_channel = Mock()

        mock_stdout.read.return_value = b"command output"
        mock_stderr.read.return_value = b"error output"
        mock_channel.recv_exit_status.return_value = 0
        mock_stdout.channel = mock_channel

        mock_client.exec_command.return_value = (mock_stdin, mock_stdout, mock_stderr)
        mock_ssh_client.return_value = mock_client

        service = SSHExecutionService(ssh_config)
        service.client = mock_client  # 直接设置模拟客户端

        command = RemoteCommand("ls -la", timeout=30)
        result = service.execute_command(command)

        assert result.command == "ls -la"
        assert result.stdout == "command output"
        assert result.stderr == "error output"
        assert result.exit_code == 0
        assert result.success is True
        assert result.start_time is not None
        assert result.end_time is not None

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_execute_command_failure(self, mock_ssh_client, ssh_config):
        """测试命令执行失败"""
        mock_client = Mock()

        mock_stdin = Mock()
        mock_stdout = Mock()
        mock_stderr = Mock()
        mock_channel = Mock()

        mock_stdout.read.return_value = b""
        mock_stderr.read.return_value = b"Command not found"
        mock_channel.recv_exit_status.return_value = 127
        mock_stdout.channel = mock_channel

        mock_client.exec_command.return_value = (mock_stdin, mock_stdout, mock_stderr)
        mock_ssh_client.return_value = mock_client

        service = SSHExecutionService(ssh_config)
        service.client = mock_client

        command = RemoteCommand("invalid_command", timeout=30)
        result = service.execute_command(command)

        assert result.command == "invalid_command"
        assert result.stdout == ""
        assert result.stderr == "Command not found"
        assert result.exit_code == 127
        assert result.success is False

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_execute_command_with_working_dir(self, mock_ssh_client, ssh_config):
        """测试带工作目录的命令执行"""
        mock_client = Mock()

        mock_stdin = Mock()
        mock_stdout = Mock()
        mock_stderr = Mock()
        mock_channel = Mock()

        mock_stdout.read.return_value = b"success"
        mock_stderr.read.return_value = b""
        mock_channel.recv_exit_status.return_value = 0
        mock_stdout.channel = mock_channel

        mock_client.exec_command.return_value = (mock_stdin, mock_stdout, mock_stderr)
        mock_ssh_client.return_value = mock_client

        service = SSHExecutionService(ssh_config)
        service.client = mock_client

        command = RemoteCommand("ls -la", working_dir="/home/user", timeout=30)
        result = service.execute_command(command)

        assert result.success is True
        mock_client.exec_command.assert_called_once()
        call_args = mock_client.exec_command.call_args.args[0]
        assert "cd /home/user" in call_args

    @patch('optics_tools.service.ssh_service.paramiko.SSHClient')
    def test_execute_command_with_environment(self, mock_ssh_client, ssh_config):
        """测试带环境变量的命令执行"""
        mock_client = Mock()

        mock_stdin = Mock()
        mock_stdout = Mock()
        mock_stderr = Mock()
        mock_channel = Mock()

        mock_stdout.read.return_value = b"success"
        mock_stderr.read.return_value = b""
        mock_channel.recv_exit_status.return_value = 0
        mock_stdout.channel = mock_channel

        mock_client.exec_command.return_value = (mock_stdin, mock_stdout, mock_stderr)
        mock_ssh_client.return_value = mock_client

        service = SSHExecutionService(ssh_config)
        service.client = mock_client

        command = RemoteCommand(
            "ls -la",
            environment={"PATH": "/usr/bin", "VAR": "value"},
            timeout=30
        )
        result = service.execute_command(command)

        assert result.success is True
        call_args = mock_client.exec_command.call_args.args[0]
        assert "export PATH='/usr/bin'" in call_args
        assert "VAR='value'" in call_args

    def test_disconnect(self, ssh_config):
        """测试断开连接"""
        service = SSHExecutionService(ssh_config)
        mock_client = Mock()
        service.client = mock_client

        service.disconnect()

        mock_client.close.assert_called_once()
        assert service.client is None

    def test_context_manager(self, ssh_config):
        """测试上下文管理器"""
        service = SSHExecutionService(ssh_config)
        service.connect = Mock(return_value=True)
        service.disconnect = Mock()

        with service:
            pass

        service.connect.assert_called_once()
        service.disconnect.assert_called_once()


class TestSSHConnectionPool:
    """SSH连接池测试"""

    def test_get_new_connection(self):
        """测试获取新连接"""
        config = SSHConfig(
            host="test1.example.com",
            username="user1",
            password="pass1"
        )

        pool = SSHConnectionPool(max_connections=5)
        connection = pool.get_connection(config)

        assert connection is not None
        assert isinstance(connection, SSHExecutionService)
        assert "test1.example.com:22:user1" in pool.connections

    def test_reuse_existing_connection(self):
        """测试重用现有连接"""
        config = SSHConfig(
            host="test1.example.com",
            username="user1",
            password="pass1"
        )

        pool = SSHConnectionPool(max_connections=5)
        conn1 = pool.get_connection(config)
        conn2 = pool.get_connection(config)

        assert conn1 is conn2
        assert len(pool.connections) == 1

    def test_max_connections_limit(self):
        """测试最大连接数限制"""
        configs = [
            SSHConfig(host=f"test{i}.example.com", username="user", password="pass")
            for i in range(6)
        ]

        pool = SSHConnectionPool(max_connections=5)

        for config in configs[:5]:
            pool.get_connection(config)

        assert len(pool.connections) == 5

        # 添加第6个连接应该触发移除最旧的连接
        with patch.object(pool.connections[next(iter(pool.connections))], 'disconnect'):
            pool.get_connection(configs[5])

        assert len(pool.connections) == 5

    def test_close_all(self):
        """测试关闭所有连接"""
        config1 = SSHConfig(
            host="test1.example.com",
            username="user1",
            password="pass1"
        )
        config2 = SSHConfig(
            host="test2.example.com",
            username="user2",
            password="pass2"
        )

        pool = SSHConnectionPool(max_connections=5)
        pool.get_connection(config1)
        pool.get_connection(config2)

        assert len(pool.connections) == 2

        with patch('optics_tools.service.ssh_service.SSHExecutionService.disconnect') as mock_disconnect:
            pool.close_all()

            assert mock_disconnect.call_count == 2
            assert len(pool.connections) == 0
