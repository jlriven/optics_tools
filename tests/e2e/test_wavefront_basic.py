"""
简化波前计算测试
"""

import pytest
import tempfile
import os
import time
from datetime import datetime, timezone

from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.repositories.result_repository_impl import ResultRepositoryImpl
from optics_tools.infrastructure.database.connection import DatabaseManager
from optics_tools.service.task_service import TaskService
from optics_tools.service.computation_service import ComputationService
from optics_tools.computation.engine_registry import get_engine_registry
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult


class TestWavefrontBasic:
    """简化波前计算测试"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        
        # 初始化数据库和仓储
        self.db_manager = DatabaseManager(f'sqlite:///{self.db_path}')
        self.task_repo = TaskRepositoryImpl(self.db_manager)
        self.result_repo = ResultRepositoryImpl(self.db_manager)
        
        # 初始化服务
        self.task_service = TaskService(self.task_repo)
        self.engine_registry = get_engine_registry()
        self.computation_service = ComputationService(
            self.task_repo,
            self.result_repo,
            self.engine_registry
        )
    
    def teardown_method(self):
        """清理测试环境"""
        try:
            self.temp_db.close()
            if os.path.exists(self.db_path):
                os.unlink(self.db_path)
        except:
            pass
    
    def create_simple_task(self, title_suffix=""):
        """创建简单任务"""
        task_title = f"波前计算测试{title_suffix}"
        task_desc = "测试波前计算"
        
        parameters = {
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "focal_length": 100.0,
            "grid_size": 32,  # 小网格以加快测试
            "zernike_coefficients": []
        }
        
        task = Task(
            title=task_title,
            description=task_desc,
            task_type=TaskType.WAVEFRONT,
            priority=Priority.MEDIUM,
            parameters=parameters
        )
        
        return self.task_service.create_task(task)
    
    def test_task_creation_and_start(self):
        """测试任务创建和启动"""
        # 创建任务
        task = self.create_simple_task("创建和启动")
        
        # 启动任务
        started_task = self.task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        assert started_task.started_at is not None
        
        # 验证任务状态
        found_task = self.task_service.get_task_by_id(task.id)
        assert found_task.status == Status.IN_PROGRESS
        assert found_task.id == task.id
        
        print(f"✅ 任务创建和启动测试通过")
    
    def test_task_completion(self):
        """测试任务完成"""
        # 创建并启动任务
        task = self.create_simple_task("完成")
        self.task_service.start_task(task.id)
        
        # 完成任务
        completed_task = self.task_service.complete_task(task.id)
        assert completed_task.status == Status.COMPLETED
        assert completed_task.completed_at is not None
        
        # 验证计算时间
        assert completed_task.computation_time >= 0
        
        print(f"✅ 任务完成测试通过")
    
    def test_task_cancellation(self):
        """测试任务取消"""
        # 创建并启动任务
        task = self.create_simple_task("取消")
        self.task_service.start_task(task.id)
        
        # 取消任务
        cancelled_task = self.task_service.cancel_task(task.id, "测试取消")
        assert cancelled_task.status == Status.CANCELLED
        assert cancelled_task.cancelled_at is not None
        assert cancelled_task.error_message == "测试取消"
        
        print(f"✅ 任务取消测试通过")
    
    def test_task_listing(self):
        """测试任务列表"""
        # 创建多个任务
        task1 = self.create_simple_task("列表1")
        task2 = self.create_simple_task("列表2")
        task3 = self.create_simple_task("列表3")
        
        # 获取任务列表
        tasks, total = self.task_service.get_tasks(limit=10, skip=0)
        assert len(tasks) >= 3
        assert total >= 3
        
        # 验证任务在列表中
        task_ids = [task.id for task in tasks]
        assert task1.id in task_ids
        assert task2.id in task_ids
        assert task3.id in task_ids
        
        print(f"✅ 任务列表测试通过，共找到{len(tasks)}个任务")
    
    def test_task_search(self):
        """测试任务搜索"""
        # 创建特定任务
        task = self.create_simple_task("搜索")
        
        # 搜索任务
        search_results = self.task_service.search_tasks("搜索")
        assert len(search_results) >= 1
        
        # 验证搜索结果
        found_task_ids = [task.id for task in search_results]
        assert task.id in found_task_ids
        
        print(f"✅ 任务搜索测试通过，找到{len(search_results)}个结果")
    
    def test_computation_service_basics(self):
        """测试计算服务基本功能"""
        # 获取统计信息
        stats = self.computation_service.get_computation_statistics()
        
        # 验证统计结构
        required_keys = [
            "total_computations",
            "completed_computations",
            "failed_computations",
            "cancelled_computations",
            "running_computations",
            "average_computation_time"
        ]
        
        for key in required_keys:
            assert key in stats, f"统计信息缺少{key}"
        
        # 验证统计值类型
        assert isinstance(stats["total_computations"], int)
        assert isinstance(stats["completed_computations"], int)
        
        print(f"✅ 计算服务基本测试通过")
    
    def test_result_repository_basics(self):
        """测试结果仓储基本功能"""
        # 创建任务
        task = self.create_simple_task("结果仓储")
        self.task_service.start_task(task.id)
        self.task_service.complete_task(task.id)
        
        # 查找任务结果
        results = self.result_repo.find_by_task_id(task.id)
        assert len(results) >= 1
        
        # 获取所有结果
        all_results = self.result_repo.find_all()
        assert len(all_results) >= 1
        
        print(f"✅ 结果仓储测试通过，共{len(all_results)}个结果")
    
    def test_service_integration(self):
        """测试服务集成"""
        # 创建任务
        task = self.create_simple_task("集成")
        
        # 通过TaskService完成整个工作流
        self.task_service.start_task(task.id)
        self.task_service.complete_task(task.id)
        
        # 验证最终状态
        final_task = self.task_service.get_task_by_id(task.id)
        assert final_task.status == Status.COMPLETED
        
        # 检查是否有计算结果
        results = self.result_repo.find_by_task_id(task.id)
        assert len(results) > 0
        
        print(f"✅ 服务集成测试通过")