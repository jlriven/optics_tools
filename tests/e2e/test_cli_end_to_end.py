"""
CLI端到端测试
"""

import pytest
import subprocess
import tempfile
import os
from pathlib import Path
import json
import time
from datetime import datetime, timezone

from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.database.connection import DatabaseManager
from optics_tools.service.task_service import TaskService


class TestCLIEndToEnd:
    """CLI端到端测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        
        # 环境变量设置
        os.environ['OPTICS_TOOLS_DB_PATH'] = f'sqlite:///{self.db_path}'
        
        # 等待数据库初始化
        time.sleep(0.1)
    
    def teardown_method(self):
        """清理测试环境"""
        try:
            self.temp_db.close()
            if os.path.exists(self.db_path):
                os.unlink(self.db_path)
            if 'OPTICS_TOOLS_DB_PATH' in os.environ:
                del os.environ['OPTICS_TOOLS_DB_PATH']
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
    
    def test_cli_task_create_list_show_workflow(self):
        """测试完整的任务工作流：创建->列表->显示"""
        task_title = "CLI端到端测试任务"
        task_desc = "这是一个通过CLI创建的测试任务"
        
        # 1. 创建任务
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', task_title,
            '--desc', task_desc,
            '--type', 'wavefront',
            '--priority', 'high',
            '--tag', 'test'
        ])
        
        assert returncode == 0, f"创建任务失败: {stderr}"
        assert "created" in stdout.lower() or "创建成功" in stdout, "任务创建消息不正确"
        
# 提取任务ID（假设输出中包含）
        task_id_line = [line for line in stdout.split('\n') if 'task_id' in line.lower()]
        assert len(task_id_line) > 0, "未找到任务ID"
        
        # 更安全的方式提取ID
        if ':' in task_id_line[0]:
            task_id = task_id_line[0].split(':')[1].strip()
        else:
            # 尝试从整行提取UUID格式的ID
            import re
            uuid_match = re.search(r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{3}-[89ab][a-f0-9]{12}', task_id_line[0])
            if uuid_match:
                task_id = uuid_match.group(0)
            else:
                # 回退到原方法
                task_id = task_id_line[0].split(':')[1].strip() if ':' in task_id_line[0] else task_id_line[0]
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'show', task_id.strip()])
        
        assert returncode == 0, f"显示任务详情失败: {stderr}"
        assert task_title in stdout, "任务标题不在详情中"
        assert task_desc in stdout, "任务描述不在详情中"
        assert "wavefront" in stdout.lower(), "任务类型不正确"
        assert "high" in stdout.lower(), "任务优先级不正确"
    
    def test_cli_task_complete_workflow(self):
        """测试任务完成工作流"""
        task_title = "CLI完成测试任务"
        
        # 1. 创建任务
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', task_title,
            '--type', 'general',
            '--priority', 'medium'
        ])
        
        assert returncode == 0, f"创建任务失败: {stderr}"
        
        # 提取任务ID
        task_id_line = [line for line in stdout.split('\n') if 'task_id' in line.lower()]
        assert len(task_id_line) > 0, "未找到任务ID"
        
        task_id = task_id_line[0].split(':')[1].strip() if ':' in task_id_line[0] else task_id_line[0]
        
        # 2. 启动任务
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'start', task_id.strip()])
        
        assert returncode == 0, f"启动任务失败: {stderr}"
        
        # 3. 完成任务
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'complete', task_id.strip()])
        
        assert returncode == 0, f"完成任务失败: {stderr}"
        assert "completed" in stdout.lower(), "任务未标记为完成"
        
        # 4. 验证任务状态
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'show', task_id.strip()])
        
        assert returncode == 0, f"查询任务状态失败: {stderr}"
        assert "completed" in stdout.lower(), "任务状态不是完成"
    
    def test_cli_task_search_workflow(self):
        """测试任务搜索功能"""
        # 创建多个测试任务
        tasks = [
            ("光学计算任务", "关于光学衍射的计算"),
            ("数据处理任务", "图像处理和分析"),
            ("波前分析", "波前参数分析"),
            ("高斯光束", "高斯分布的Fresnel衍射")
        ]
        
        for title, desc in tasks:
            stdout, stderr, returncode = self.run_cli_command([
                'tasks', 'create', title,
                '--desc', desc,
                '--type', 'wavefront',
                '--tag', 'optical'
            ])
            assert returncode == 0, f"创建任务失败: {stderr}"
        
        # 搜索"光学"
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'list', '--search', '光学'])
        
        assert returncode == 0, f"搜索任务失败: {stderr}"
        assert len([line for line in stdout.split('\n') if '光学' in line]) >= 2, "搜索结果不正确"
        
        # 搜索"波前"
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'list', '--search', '波前'])
        
        assert returncode == 0, f"搜索波前任务失败: {stderr}"
        assert len([line for line in stdout.split('\n') if '波前' in line]) >= 2, "搜索波前结果不正确"
    
    def test_cli_task_filter_workflow(self):
        """测试任务过滤功能"""
        # 创建不同类型和优先级的任务
        high_priority_task = "高优先级任务"
        low_priority_task = "低优先级任务"
        general_task = "通用任务"
        wavefront_task = "波前任务"
        
        # 创建任务
        for title, priority, task_type in [
            (high_priority_task, Priority.HIGH, TaskType.WAVEFRONT),
            (low_priority_task, Priority.LOW, TaskType.GENERAL),
            (general_task, Priority.MEDIUM, TaskType.GENERAL),
            (wavefront_task, Priority.MEDIUM, TaskType.WAVEFRONT)
        ]:
            stdout, stderr, returncode = self.run_cli_command([
                'tasks', 'create', title,
                '--priority', priority.value,
                '--type', task_type.value
            ])
            assert returncode == 0, f"创建{title}失败: {stderr}"
        
        # 测试按优先级过滤
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'list', '--priority', 'high'])
        
        assert returncode == 0, f"按优先级过滤失败: {stderr}"
        assert high_priority_task in stdout, "高优先级任务未找到"
        assert low_priority_task not in stdout, "低优先级任务不应在结果中"
        
        # 测试按类型过滤
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'list', '--type', 'wavefront'])
        
        assert returncode == 0, f"按类型过滤失败: {stderr}"
        assert wavefront_task in stdout, "波前任务未找到"
        assert general_task not in stdout, "通用任务不应在结果中"
    
    def test_cli_error_handling(self):
        """测试CLI错误处理"""
        # 测试无效命令
        stdout, stderr, returncode = self.run_cli_command(['invalid', 'command'])
        
        assert returncode != 0, "无效命令应该返回错误代码"
        
        # 测试无效的任务ID
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'show', 'invalid-task-id'
        ])
        
        assert returncode != 0, "无效任务ID应该返回错误"
        assert "not found" in stderr.lower() or "error" in stderr.lower(), "错误消息不正确"
        
        # 测试空任务标题
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', ''
        ])
        
        assert returncode != 0, "空标题应该返回错误"
        assert "required" in stderr.lower() or "empty" in stderr.lower(), "错误消息不正确"
    
    def test_cli_help_functionality(self):
        """测试帮助功能"""
        # 测试主帮助
        stdout, stderr, returncode = self.run_cli_command(['--help'])
        
        assert returncode == 0, f"主帮助失败: {stderr}"
        assert "usage:" in stdout.lower(), "帮助输出不正确"
        
        # 测试tasks命令帮助
        stdout, stderr, returncode = self.run_cli_command(['tasks', '--help'])
        
        assert returncode == 0, f"tasks帮助失败: {stderr}"
        assert "create" in stdout.lower(), "create命令不在帮助中"
        assert "list" in stdout.lower(), "list命令不在帮助中"
        assert "show" in stdout.lower(), "show命令不在帮助中"
    
    def test_cli_performance_basic(self):
        """测试CLI基本性能"""
        start_time = time.time()
        
        # 创建并立即完成任务
        stdout, stderr, returncode = self.run_cli_command([
            'tasks', 'create', '性能测试任务',
            '--type', 'general',
            '--priority', 'low'
        ])
        assert returncode == 0, "创建性能测试任务失败"
        
        task_id_line = [line for line in stdout.split('\n') if 'task_id' in line.lower()]
        task_id = task_id_line[0].split(':')[1].strip() if ':' in task_id_line[0] else task_id_line[0]
        
        self.run_cli_command(['tasks', 'complete', task_id.strip()])
        
        # 列表任务验证
        stdout, stderr, returncode = self.run_cli_command(['tasks', 'list'])
        
        assert returncode == 0, "列出任务失败"
        assert "性能测试任务" in stdout
        assert "completed" in stdout, "任务未标记为完成"
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # 基本性能检查（应该在5秒内完成）
        assert total_time < 5.0, f"CLI响应时间过长: {total_time:.2f}秒"