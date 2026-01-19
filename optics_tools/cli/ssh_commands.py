"""
SSH远程执行CLI命令
"""

import typer
from typing import Optional
import json
import sys
from pathlib import Path

from ..service.ssh_service import SSHExecutionService, SSHConfig, RemoteCommand
from ..infrastructure.config.settings import get_config


app = typer.Typer(help="SSH远程执行命令")


@app.command()
def connect(
    host: str = typer.Argument(..., help="SSH服务器地址"),
    username: str = typer.Argument(..., help="SSH用户名"),
    port: int = typer.Option(22, help="SSH端口"),
    password: Optional[str] = typer.Option(None, help="SSH密码"),
    key_file: Optional[str] = typer.Option(None, help="SSH私钥文件路径"),
    command: Optional[str] = typer.Option(None, help="要执行的命令"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="交互式模式")
):
    """连接SSH服务器并执行命令"""
    
    # 创建SSH配置
    ssh_config = SSHConfig(
        host=host,
        port=port,
        username=username,
        password=password,
        key_file=key_file
    )
    
    # 创建SSH服务
    ssh_service = SSHExecutionService(ssh_config)
    
    try:
        if command:
            # 执行单个命令
            cmd = RemoteCommand(command=command, timeout=300)
            result = ssh_service.execute_command(cmd)
            
            print(f"命令: {result.command}")
            print(f"退出码: {result.exit_code}")
            print(f"执行时间: {result.duration:.2f}秒")
            
            if result.stdout:
                print(f"输出:\n{result.stdout}")
            
            if result.stderr:
                print(f"错误:\n{result.stderr}")
                
            sys.exit(result.exit_code)
            
        elif interactive:
            # 交互式模式
            print(f"连接到 {host}:{port} - 交互式模式")
            print("输入 'exit' 断开连接")
            print("输入 'help' 查看可用命令")
            print("-" * 50)
            
            ssh_service.connect()
            
            while True:
                try:
                    user_input = input(f"{username}@{host}$ ").strip()
                    
                    if user_input.lower() in ['exit', 'quit']:
                        break
                    elif user_input.lower() == 'help':
                        print("可用命令:")
                        print("  upload <local> <remote> - 上传文件")
                        print("  download <remote> <local> - 下载文件") 
                        print("  exec <command> - 执行命令")
                        print("  exit - 断开连接")
                        continue
                    elif user_input.startswith('upload '):
                        parts = user_input.split(' ', 2)
                        if len(parts) == 3:
                            local_path, remote_path = parts[1], parts[2]
                            success = ssh_service.upload_file(local_path, remote_path)
                            print(f"上传{'成功' if success else '失败'}: {local_path} -> {remote_path}")
                        else:
                            print("用法: upload <local_path> <remote_path>")
                    elif user_input.startswith('download '):
                        parts = user_input.split(' ', 2)
                        if len(parts) == 3:
                            remote_path, local_path = parts[1], parts[2]
                            success = ssh_service.download_file(remote_path, local_path)
                            print(f"下载{'成功' if success else '失败'}: {remote_path} -> {local_path}")
                        else:
                            print("用法: download <remote_path> <local_path>")
                    elif user_input.startswith('exec '):
                        cmd = user_input[5:].strip()
                        cmd_obj = RemoteCommand(command=cmd, timeout=300)
                        result = ssh_service.execute_command(cmd_obj)
                        print(f"退出码: {result.exit_code}")
                        if result.stdout:
                            print(f"输出:\n{result.stdout}")
                        if result.stderr:
                            print(f"错误:\n{result.stderr}")
                    elif user_input:
                        # 执行普通命令
                        cmd_obj = RemoteCommand(command=user_input, timeout=300)
                        result = ssh_service.execute_command(cmd_obj)
                        if result.stdout:
                            print(result.stdout)
                        if result.stderr:
                            print(f"错误: {result.stderr}")
                            
                except KeyboardInterrupt:
                    print("\n使用 Ctrl+C 中断")
                    break
                except EOFError:
                    print("\n使用 Ctrl+D 断开连接")
                    break
                    
        else:
            print("请提供要执行的命令或使用 --interactive 进入交互模式")
            
    except Exception as e:
        print(f"SSH连接或执行失败: {e}")
        sys.exit(1)
    finally:
        ssh_service.disconnect()


@app.command()
def upload(
    host: str = typer.Argument(..., help="SSH服务器地址"),
    username: str = typer.Argument(..., help="SSH用户名"),
    local_path: str = typer.Argument(..., help="本地文件路径"),
    remote_path: str = typer.Argument(..., help="远程文件路径"),
    port: int = typer.Option(22, help="SSH端口"),
    password: Optional[str] = typer.Option(None, help="SSH密码"),
    key_file: Optional[str] = typer.Option(None, help="SSH私钥文件路径")
):
    """上传文件到远程服务器"""
    
    ssh_config = SSHConfig(
        host=host,
        port=port,
        username=username,
        password=password,
        key_file=key_file
    )
    
    with SSHExecutionService(ssh_config) as ssh_service:
        success = ssh_service.upload_file(local_path, remote_path)
        if success:
            typer.echo(f"文件上传成功: {local_path} -> {remote_path}")
        else:
            typer.echo(f"文件上传失败: {local_path} -> {remote_path}", err=True)
            raise typer.Exit(1)


@app.command()
def download(
    host: str = typer.Argument(..., help="SSH服务器地址"),
    username: str = typer.Argument(..., help="SSH用户名"),
    remote_path: str = typer.Argument(..., help="远程文件路径"),
    local_path: str = typer.Argument(..., help="本地文件路径"),
    port: int = typer.Option(22, help="SSH端口"),
    password: Optional[str] = typer.Option(None, help="SSH密码"),
    key_file: Optional[str] = typer.Option(None, help="SSH私钥文件路径")
):
    """从远程服务器下载文件"""
    
    ssh_config = SSHConfig(
        host=host,
        port=port,
        username=username,
        password=password,
        key_file=key_file
    )
    
    with SSHExecutionService(ssh_config) as ssh_service:
        success = ssh_service.download_file(remote_path, local_path)
        if success:
            typer.echo(f"文件下载成功: {remote_path} -> {local_path}")
        else:
            typer.echo(f"文件下载失败: {remote_path} -> {local_path}", err=True)
            raise typer.Exit(1)


@app.command()
def compute(
    host: str = typer.Argument(..., help="SSH服务器地址"),
    username: str = typer.Argument(..., help="SSH用户名"),
    task_id: str = typer.Argument(..., help="任务ID"),
    script_file: str = typer.Argument(..., help="Python脚本文件路径"),
    parameters: Optional[str] = typer.Option(None, help="计算参数JSON字符串"),
    remote_dir: str = typer.Option("/tmp/optics_computations", help="远程工作目录"),
    port: int = typer.Option(22, help="SSH端口"),
    password: Optional[str] = typer.Option(None, help="SSH密码"),
    key_file: Optional[str] = typer.Option(None, help="SSH私钥文件路径")
):
    """在远程服务器执行计算任务"""
    
    # 解析参数
    try:
        params = json.loads(parameters) if parameters else {}
    except json.JSONDecodeError as e:
        typer.echo(f"参数解析失败: {e}", err=True)
        raise typer.Exit(1)
    
    # 验证脚本文件
    if not Path(script_file).exists():
        typer.echo(f"脚本文件不存在: {script_file}", err=True)
        raise typer.Exit(1)
    
    ssh_config = SSHConfig(
        host=host,
        port=port,
        username=username,
        password=password,
        key_file=key_file
    )
    
    with SSHExecutionService(ssh_config) as ssh_service:
        typer.echo(f"在远程服务器执行计算任务: {task_id}")
        result = ssh_service.execute_computation_task(
            task_id=task_id,
            python_script=script_file,
            parameters=params,
            remote_work_dir=remote_dir
        )
        
        typer.echo(f"任务ID: {task_id}")
        typer.echo(f"命令: {result.command}")
        typer.echo(f"退出码: {result.exit_code}")
        typer.echo(f"执行时间: {result.duration:.2f}秒")
        typer.echo(f"执行状态: {'成功' if result.success else '失败'}")
        
        if result.stdout:
            typer.echo(f"输出:\n{result.stdout}")
        
        if result.stderr:
            typer.echo(f"错误:\n{result.stderr}")
        
        if not result.success:
            raise typer.Exit(1)


@app.command()
def test_connection(
    host: str = typer.Argument(..., help="SSH服务器地址"),
    username: str = typer.Argument(..., help="SSH用户名"),
    port: int = typer.Option(22, help="SSH端口"),
    password: Optional[str] = typer.Option(None, help="SSH密码"),
    key_file: Optional[str] = typer.Option(None, help="SSH私钥文件路径")
):
    """测试SSH连接"""
    
    ssh_config = SSHConfig(
        host=host,
        port=port,
        username=username,
        password=password,
        key_file=key_file
    )
    
    ssh_service = SSHExecutionService(ssh_config)
    
    if ssh_service.connect():
        typer.echo(f"✓ SSH连接成功: {host}:{port}")
        
        # 测试简单命令
        test_cmd = RemoteCommand(command="echo 'SSH连接测试成功'", timeout=10)
        result = ssh_service.execute_command(test_cmd)
        
        if result.success:
            typer.echo(f"✓ 命令执行成功: {result.stdout.strip()}")
        else:
            typer.echo(f"✗ 命令执行失败: {result.stderr}", err=True)
        
        ssh_service.disconnect()
    else:
        typer.echo(f"✗ SSH连接失败: {host}:{port}", err=True)
        raise typer.Exit(1)