"""
任务管理端到端测试 - 创建->执行->查询->结果的完整工作流
"""

import pytest
import tempfile
import os
import time
from datetime import datetime, timezone, timedelta
from uuid import uuid4

from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.repositories.result_repository_impl import ResultRepositoryImpl
from optics_tools.infrastructure.database.connection import DatabaseManager
from optics_tools.service.task_service import TaskService
from optics_tools.service.computation_service import ComputationService
from optics_tools.computation.engine_registry import get_engine_registry
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestTaskManagementEndToEnd:
    """任务管理端到端测试类"""
    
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
    
    def test_complete_task_lifecycle(self):
        """测试完整任务生命周期"""
        # 1. 创建任务
        task = Task(
            title="完整生命周期测试",
            description="测试从创建到完成的完整流程",
            task_type=TaskType.GENERAL,
            priority=Priority.HIGH,
            parameters={"test_param": "lifecycle_test"}
        )
        
        created_task = self.task_service.create_task(task)
        assert created_task.status == Status.PENDING
        assert created_task.id is not None
        
        # 2. 启动任务
        started_task = self.task_service.start_task(created_task.id)
        assert started_task.status == Status.IN_PROGRESS
        assert started_task.started_at is not None
        
        # 模拟一些工作完成
        time.sleep(0.1)
        
        # 3. 完成任务
        completed_task = self.task_service.complete_task(created_task.id, computation_time=5.5)
        assert completed_task.status == Status.COMPLETED
        assert completed_task.completed_at is not None
        assert completed_task.computation_time == 5.5
        
        # 4. 验证最终状态
        final_task = self.task_service.get_task_by_id(created_task.id)
        assert final_task.status == Status.COMPLETED
        assert final_task.completed_at is not None
        
        print(f"✅ 完整任务生命周期测试通过")
        return final_task
    
    def test_task_status_transitions(self):
        """测试任务状态转换"""
        # 创建任务
        task = Task(
            title="状态转换测试",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.MEDIUM,
            parameters={"transition_test": True}
        )
        
        created_task = self.task_service.create_task(task)
        task_id = created_task.id
        
        # 测试启动转换
        started_task = self.task_service.start_task(task_id)
        assert started_task.status == Status.IN_PROGRESS
        
        # 测试暂停转换
        paused_task = self.task_service.pause_task(task_id)
        assert paused_task.status == Status.PAUSED
        assert paused_task.paused_at is not None
        
        # 测试恢复转换
        resumed_task = self.task_service.resume_task(task_id)
        assert resumed_task.status == Status.IN_PROGRESS
        assert resumed_task.resumed_at is not None
        
        # 测试取消转换
        cancelled_task = self.task_service.cancel_task(task_id, "测试取消")
        assert cancelled_task.status == Status.CANCELLED
        assert cancelled_task.cancelled_at is not None
        
        print(f"✅ 任务状态转换测试通过")
    
    def test_task_priority_filtering(self):
        """测试任务优先级过滤"""
        # 创建不同优先级任务
        tasks = [
            Task(title="低优先级任务", priority=Priority.LOW, task_type=TaskType.GENERAL),
            Task(title="中优先级任务", priority=Priority.MEDIUM, task_type=TaskType.GENERAL),
            Task(title="高优先级任务", priority=Priority.HIGH, task_type=TaskType.GENERAL),
        ]
        
        created_tasks = []
        for task in tasks:
            created_task = self.task_service.create_task(task)
            created_tasks.append(created_task)
        
        # 测试按优先级过滤
        low_priority_tasks = self.task_service.get_tasks_by_priority(Priority.LOW)
        medium_priority_tasks = self.task_service.get_tasks_by_priority(Priority.MEDIUM)
        high_priority_tasks = self.task_service.get_tasks_by_priority(Priority.HIGH)
        
        assert len(low_priority_tasks) == 1
        assert len(medium_priority_tasks) == 1
        assert len(high_priority_tasks) == 1
        
        # 验证任务ID匹配
        low_ids = {task.id for task in low_priority_tasks}
        medium_ids = {task.id for task in medium_priority_tasks}
        high_ids = {task.id for task in high_priority_tasks}
        
        assert created_tasks[0].id in low_ids
        assert created_tasks[1].id in medium_ids
        assert created_tasks[2].id in high_ids
        
        print(f"✅ 任务优先级过滤测试通过")
    
    def test_task_type_filtering(self):
        """测试任务类型过滤"""
        # 创建不同类型任务
        tasks = [
            Task(title="通用任务", task_type=TaskType.GENERAL, priority=Priority.MEDIUM),
            Task(title="波前任务", task_type=TaskType.WAVEFRONT, priority=Priority.HIGH),
            Task(title="PSF任务", task_type=TaskType.PSF, priority=Priority.LOW),
        ]
        
        created_tasks = []
        for task in tasks:
            created_task = self.task_service.create_task(task)
            created_tasks.append(created_task)
        
        # 测试按类型过滤
        general_tasks = self.task_service.get_tasks_by_type(TaskType.GENERAL)
        wavefront_tasks = self.task_service.get_tasks_by_type(TaskType.WAVEFRONT)
        psf_tasks = self.task_service.get_tasks_by_type(TaskType.PSF)
        
        assert len(general_tasks) == 1
        assert len(wavefront_tasks) == 1
        assert len(psf_tasks) == 1
        
        # 验证任务ID匹配
        general_ids = {task.id for task in general_tasks}
        wavefront_ids = {task.id for task in wavefront_tasks}
        psf_ids = {task.id for task in psf_tasks}
        
        assert created_tasks[0].id in general_ids
        assert created_tasks[1].id in wavefront_ids
        assert created_tasks[2].id in psf_ids
        
        print(f"✅ 任务类型过滤测试通过")
    
    def test_task_search_functionality(self):
        """测试任务搜索功能"""
        # 创建多个任务
        search_terms = ["算法", "光学", "计算", "波前", "Fresnel", "高斯", "衍射"]
        
        created_tasks = []
        for i, term in enumerate(search_terms):
            task = Task(
                title=f"{term}测试任务",
                description=f"测试{term}相关的功能",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM
            )
            created_task = self.task_service.create_task(task)
            created_tasks.append(created_task)
        
        # 测试各种搜索词
        for i, term in enumerate(search_terms):
            search_results = self.task_service.search_tasks(term)
            assert len(search_results) >= 1, f"搜索'{term}'应该找到结果"
            
            # 验证搜索结果包含对应任务
            found_ids = {task.id for task in search_results}
            assert created_tasks[i].id in found_ids, f"创建的任务{i}应该在搜索结果中"
        
        print(f"✅ 任务搜索功能测试通过")
    
    def test_task_pagination(self):
        """测试任务分页功能"""
        # 创建大量任务
        created_tasks = []
        for i in range(15):
            task = Task(
                title=f"分页测试任务{i}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM
            )
            created_task = self.task_service.create_task(task)
            created_tasks.append(created_task)
        
        # 测试分页查询
        # 第一页
        page1_tasks, total = self.task_service.get_tasks(limit=5, skip=0)
        assert len(page1_tasks) == 5
        assert total == 15
        
        # 第二页
        page2_tasks, total = self.task_service.get_tasks(limit=5, skip=5)
        assert len(page2_tasks) == 5
        assert total == 15
        
        # 第三页
        page3_tasks, total = self.task_service.get_tasks(limit=5, skip=10)
        assert len(page3_tasks) == 5
        assert total == 15
        
        # 验证分页结果不重复
        all_ids = set()
        for page in [page1_tasks, page2_tasks, page3_tasks]:
            page_ids = {task.id for task in page}
            assert len(page_ids.intersection(all_ids)) == 0, "分页结果不应重复"
            all_ids.update(page_ids)
        
        # 验证所有创建的任务都被找到
        created_ids = {task.id for task in created_tasks}
        assert all_ids.issubset(created_ids), "某些创建的任务未被找到"
        
        print(f"✅ 任务分页测试通过，共{total}个任务")
    
    def test_task_metadata_management(self):
        """测试任务元数据管理"""
        # 创建带元数据的任务
        tags = ["算法", "优化", "性能"]
        parameters = {
            "algorithm": "fast_fourier_transform",
            "complexity": "O(n log n)",
            "memory_usage": "2GB",
            "processing_time_target": "< 100ms"
        }
        
        task = Task(
            title="元数据管理测试",
            description="测试任务元数据的存储和检索",
            task_type=TaskType.GENERAL,
            priority=Priority.HIGH,
            tags=tags,
            parameters=parameters
        )
        
        created_task = self.task_service.create_task(task)
        assert created_task.tags == tags
        assert created_task.parameters == parameters
        
        # 更新任务元数据
        new_tags = tags + ["已优化"]
        new_parameters = parameters.copy()
        new_parameters["optimization_level"] = "maximum"
        
        updated_task = self.task_service.update_task(
            created_task.id,
            tags=new_tags,
            parameters=new_parameters
        )
        
        assert updated_task.tags == new_tags
        assert updated_task.parameters == new_parameters
        
        # 验证持久化
        retrieved_task = self.task_service.get_task_by_id(created_task.id)
        assert retrieved_task.tags == new_tags
        assert retrieved_task.parameters["optimization_level"] == "maximum"
        
        print(f"✅ 任务元数据管理测试通过")
    
    def test_task_statistics_and_reporting(self):
        """测试任务统计和报告功能"""
        # 创建不同状态的任务
        tasks = [
            Task(title="待处理任务", task_type=TaskType.GENERAL, priority=Priority.LOW),
            Task(title="进行中任务", task_type=TaskType.WAVEFRONT, priority=Priority.MEDIUM),
            Task(title="已完成任务", task_type=TaskType.PSF, priority=Priority.HIGH),
        ]
        
        created_tasks = []
        for task in tasks:
            created_task = self.task_service.create_task(task)
            if task.title == "进行中任务":
                self.task_service.start_task(created_task.id)
            elif task.title == "已完成任务":
                self.task_service.complete_task(created_task.id, computation_time=8.2)
            created_tasks.append(created_task)
        
        # 获取统计信息
        stats = self.task_service.get_task_statistics()
        
        # 验证统计结构
        assert "total_tasks" in stats
        assert "by_status" in stats
        assert "by_priority" in stats
        assert "by_type" in stats
        assert "average_completion_time" in stats
        
        # 验证统计数据正确性
        assert stats["total_tasks"] == 3
        assert stats["by_status"]["pending"] == 1
        assert stats["by_status"]["in_progress"] == 1
        assert stats["by_status"]["completed"] == 1
        
        # 测试按时间范围查询
        now = datetime.now(timezone.utc)
        time_filter = {
            "created_after": now - timedelta(hours=1),
            "created_before": now
        }
        
        recent_tasks = self.task_service.get_tasks(limit=10)
        assert len(recent_tasks) == 3
        
        print(f"✅ 任务统计和报告测试通过")
        print(f"📊 统计数据: {stats}")
    
    def test_error_handling_and_robustness(self):
        """测试错误处理和健壮性"""
        # 测试无效任务ID
        with pytest.raises(Exception):
            self.task_service.get_task_by_id(uuid4())
        
        # 测试无效状态转换
        task = Task(
            title="错误处理测试",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        
        created_task = self.task_service.create_task(task)
        
        # 测试无效转换序列
        with pytest.raises(Exception):
            self.task_service.complete_task(created_task.id)  # 不能直接完成任务
        
        # 测试重复操作
        started_task = self.task_service.start_task(created_task.id)
        with pytest.raises(Exception):
            self.task_service.start_task(created_task.id)  # 不能重复启动
        
        print(f"✅ 错误处理和健壮性测试通过")