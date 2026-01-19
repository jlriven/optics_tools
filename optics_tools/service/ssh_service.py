"""
SSH远程执行服务
"""

import os
import paramiko
from typing import Optional, Dict, Any, List
from pathlib import Path
import logging
from datetime import datetime


class SSHConfig:
    """SSH连接配置"""
    def __init__(self, host: str, username: str, port: int = 22, 
                 password: Optional[str] = None, key_file: Optional[str] = None, 
                 passphrase: Optional[str] = None, timeout: int = 30):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.key_file = key_file
        self.passphrase = passphrase
        self.timeout = timeout


class RemoteCommand:
    """远程命令"""
    def __init__(self, command: str, working_dir: Optional[str] = None, 
                 environment: Optional[Dict[str, str]] = None, timeout: int = 300, 
                 capture_output: bool = True):
        self.command = command
        self.working_dir = working_dir
        self.environment = environment
        self.timeout = timeout
        self.capture_output = capture_output


class CommandResult:
    """命令执行结果"""
    def __init__(self, command: str, exit_code: int, stdout: str, stderr: str, 
                 start_time: datetime, end_time: datetime, success: bool):
        self.command = command
        self.exit_code = exit_code
        self.stdout = stdout
        self.stderr = stderr
        self.start_time = start_time
        self.end_time = end_time
        self.success = success
    
    @property
    def duration(self) -> float:
        """执行时长（秒）"""
        return (self.end_time - self.start_time).total_seconds()


class SSHExecutionService:
    """SSH远程执行服务"""
    
    def __init__(self, config: SSHConfig):
        """初始化SSH服务"""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.client: Optional[paramiko.SSHClient] = None
        
    def connect(self) -> bool:
        """建立SSH连接"""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # 准备连接参数
            connect_kwargs = {
                'hostname': self.config.host,
                'port': self.config.port,
                'username': self.config.username,
                'timeout': self.config.timeout,
                'allow_agent': False,
                'look_for_keys': False
            }
            
            # 使用密码或密钥认证
            if self.config.key_file and os.path.exists(self.config.key_file):
                connect_kwargs['key_filename'] = self.config.key_file
                if self.config.passphrase:
                    connect_kwargs['passphrase'] = self.config.passphrase
            elif self.config.password:
                connect_kwargs['password'] = self.config.password
            else:
                raise ValueError("必须提供密码或密钥文件进行SSH认证")
            
            self.client.connect(**connect_kwargs)
            self.logger.info(f"成功连接到SSH服务器: {self.config.host}:{self.config.port}")
            return True
            
        except Exception as e:
            self.logger.error(f"SSH连接失败: {e}")
            return False
    
    def disconnect(self) -> None:
        """断开SSH连接"""
        if self.client:
            try:
                self.client.close()
                self.logger.info("SSH连接已断开")
            except Exception as e:
                self.logger.error(f"断开SSH连接时出错: {e}")
            finally:
                self.client = None
    
    def execute_command(self, command: RemoteCommand) -> CommandResult:
        """执行远程命令"""
        if not self.client:
            if not self.connect():
                raise ConnectionError("无法建立SSH连接")
        
        start_time = datetime.now()
        
        try:
            # 构建完整命令
            full_command = command.command
            if command.working_dir:
                full_command = f"cd {command.working_dir} && {command.command}"
            
            # 设置环境变量
            if command.environment:
                env_vars = " ".join([f"{k}='{v}'" for k, v in command.environment.items()])
                full_command = f"export {env_vars} && {full_command}"
            
            self.logger.info(f"执行远程命令: {full_command}")
            
            # 执行命令
            stdin, stdout, stderr = self.client.exec_command(
                full_command,
                timeout=command.timeout
            )
            
            # 读取输出
            stdout_data = stdout.read().decode('utf-8') if command.capture_output else ""
            stderr_data = stderr.read().decode('utf-8') if command.capture_output else ""
            exit_code = stdout.channel.recv_exit_status()
            
            end_time = datetime.now()
            
            result = CommandResult(
                command=command.command,
                exit_code=exit_code,
                stdout=stdout_data,
                stderr=stderr_data,
                start_time=start_time,
                end_time=end_time,
                success=exit_code == 0
            )
            
            self.logger.info(f"命令执行完成，退出码: {exit_code}, 耗时: {result.duration:.2f}秒")
            return result
            
        except Exception as e:
            end_time = datetime.now()
            self.logger.error(f"命令执行失败: {e}")
            
            return CommandResult(
                command=command.command,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                start_time=start_time,
                end_time=end_time,
                success=False
            )
    
    def upload_file(self, local_path: str, remote_path: str) -> bool:
        """上传文件到远程服务器"""
        if not self.client:
            if not self.connect():
                return False
        
        try:
            sftp = self.client.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
            self.logger.info(f"文件上传成功: {local_path} -> {remote_path}")
            return True
        except Exception as e:
            self.logger.error(f"文件上传失败: {e}")
            return False
    
    def download_file(self, remote_path: str, local_path: str) -> bool:
        """从远程服务器下载文件"""
        if not self.client:
            if not self.connect():
                return False
        
        try:
            sftp = self.client.open_sftp()
            sftp.get(remote_path, local_path)
            sftp.close()
            self.logger.info(f"文件下载成功: {remote_path} -> {local_path}")
            return True
        except Exception as e:
            self.logger.error(f"文件下载失败: {e}")
            return False
    
    def execute_computation_task(
        self,
        task_id: str,
        python_script: str,
        parameters: Dict[str, Any],
        remote_work_dir: str = "/tmp/optics_computations"
    ) -> CommandResult:
        """执行光学计算任务"""
        # 确保远程工作目录存在
        mkdir_command = RemoteCommand(
            command=f"mkdir -p {remote_work_dir}",
            timeout=30
        )
        self.execute_command(mkdir_command)
        
        # 创建任务目录
        task_dir = f"{remote_work_dir}/task_{task_id}"
        mkdir_task_command = RemoteCommand(
            command=f"mkdir -p {task_dir}",
            timeout=30
        )
        self.execute_command(mkdir_task_command)
        
        # 上传Python脚本
        remote_script_path = f"{task_dir}/computation.py"
        with open(python_script, 'w', encoding='utf-8') as f:
            f.write(f"# 自动生成的计算脚本 - 任务ID: {task_id}\n")
            f.write("import json\n")
            f.write("import sys\n")
            f.write(f"parameters = {repr(parameters)}\n")
            f.write("# 在这里添加具体的计算逻辑\n")
            f.write("result = {'status': 'completed', 'parameters': parameters}\n")
            f.write("print(json.dumps(result))\n")
        
        self.upload_file(python_script, remote_script_path)
        
        # 执行计算
        exec_command = RemoteCommand(
            command=f"cd {task_dir} && python3 computation.py",
            timeout=3600,  # 1小时超时
            capture_output=True
        )
        
        return self.execute_command(exec_command)
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.disconnect()


class SSHConnectionPool:
    """SSH连接池"""
    
    def __init__(self, max_connections: int = 5):
        """初始化连接池"""
        self.max_connections = max_connections
        self.connections: Dict[str, SSHExecutionService] = {}
        self.logger = logging.getLogger(__name__)
    
    def get_connection(self, config: SSHConfig) -> SSHExecutionService:
        """获取或创建SSH连接"""
        connection_key = f"{config.host}:{config.port}:{config.username}"
        
        if connection_key not in self.connections:
            if len(self.connections) >= self.max_connections:
                self.logger.warning("SSH连接池已满，关闭最旧的连接")
                oldest_key = next(iter(self.connections))
                self.connections[oldest_key].disconnect()
                del self.connections[oldest_key]
            
            service = SSHExecutionService(config)
            self.connections[connection_key] = service
            self.logger.info(f"创建新的SSH连接: {connection_key}")
        
        return self.connections[connection_key]
    
    def close_all(self) -> None:
        """关闭所有连接"""
        for service in self.connections.values():
            service.disconnect()
        self.connections.clear()
        self.logger.info("所有SSH连接已关闭")
    
    def __del__(self):
        """析构函数"""
        self.close_all()