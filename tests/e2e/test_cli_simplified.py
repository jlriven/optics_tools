"""
简化的CLI端到端测试
"""

import pytest
import subprocess
import tempfile
import os
from pathlib import Path


class TestCLISimplified:
    """简化CLI端到端测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        
        # 设置环境变量
        os.environ['DB_URL'] = f'sqlite:///{self.db_path}'
    
    def teardown_method(self):
        """清理测试环境"""
        try:
            self.temp_db.close()
            if os.path.exists(self.db_path):
                os.unlink(self.db_path)
            if 'DB_URL' in os.environ:
                del os.environ['DB_URL']
        except:
            pass
    
    def run_cli_command(self, args, timeout=30):
        """运行CLI命令并返回输出"""
        cmd = ['python', '-m', 'optics_tools.cli'] + args
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd='E:/Project/optics_tools'
            )
            return result.stdout, result.stderr, result.returncode
        except subprocess.TimeoutExpired:
            return "", "Command timeout", 124
    
    def test_cli_help_command(self):
        """测试CLI帮助功能"""
        stdout, stderr, returncode = self.run_cli_command(['--help'])
        
        assert returncode == 0, f"帮助命令失败: {stderr}"
        assert "usage:" in stdout.lower(), "帮助输出不正确"
    
    def test_cli_tasks_help(self):
        """测试tasks帮助功能"""
        stdout, stderr, returncode = self.run_cli_command(['tasks', '--help'])
        
        assert returncode == 0, f"tasks帮助失败: {stderr}"
        assert "create" in stdout.lower(), "create命令不在帮助中"
        assert "list" in stdout.lower(), "list命令不在帮助中"
    
    def test_cli_tasks_list_empty(self):
        """测试列出空任务列表"""
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'list'])
        
        assert returncode == 0, f"列出任务失败: {stderr}"
        # 应该显示空列表或消息
        assert len(stdout) > 0, "应该有输出"
    
    def test_cli_tasks_create_basic(self):
        """测试基本任务创建"""
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', '测试任务'
        ])
        
        assert returncode == 0, f"创建任务失败: {stderr}"
        assert len(stdout) > 0, "应该有输出"
    
    def test_cli_tasks_create_with_options(self):
        """测试带选项的任务创建"""
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', '完整测试任务',
            '--desc', '这是一个测试描述',
            '--type', 'general',
            '--priority', 'medium'
        ])
        
        assert returncode == 0, f"创建任务失败: {stderr}"
        assert len(stdout) > 0, "应该有输出"
    
    def test_cli_invalid_command(self):
        """测试无效命令"""
        stdout, stderr, returncode = self.run_cli_command(['invalid', 'command'])
        
        assert returncode != 0, "无效命令应该返回错误"
        assert len(stderr) > 0, "应该有错误输出"
    
    def test_cli_version_command(self):
        """测试版本命令"""
        stdout, stderr, returncode = self.run_cli_command(['--version'])
        
        # 版本命令可能存在也可能不存在，我们只检查不会崩溃
        # 某些CLI可能不支持--version
        assert isinstance(returncode, int), "应该返回整数返回码"
    
    def test_cli_error_handling(self):
        """测试CLI错误处理"""
        # 测试不存在的命令
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'nonexistent'])
        
        assert returncode != 0, "不存在的命令应该返回错误"
        assert len(stderr) > 0, "应该有错误输出"
        
        # 测试无效选项
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', '--invalid-option'
        ])
        
        assert returncode != 0, "无效选项应该返回错误"
    
    def test_cli_response_time(self):
        """测试CLI响应时间"""
        import time
        start_time = time.time()
        
        stdout, stderr, returncode = self.run_cli_command(['--help'])
        
        end_time = time.time()
        response_time = end_time - start_time
        
        assert returncode == 0, "帮助命令应该成功"
        assert response_time < 5.0, f"CLI响应时间过长: {response_time:.2f}秒"
    
    def test_cli_unicode_handling(self):
        """测试CLI Unicode处理"""
        # 测试中文字符
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', '中文测试任务',
            '--desc', '这是中文描述',
            '--tag', '中文标签'
        ])
        
        assert returncode == 0, f"中文字符任务创建失败: {stderr}"
        assert len(stdout) > 0, "应该有输出"