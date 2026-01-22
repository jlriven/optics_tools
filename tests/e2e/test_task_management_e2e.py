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
from optics_tools.domain.exceptions.task_exceptions import TaskNotFoundError


class TestTaskManagementEndToEnd:
    """任务管理端到端测试类"""

    def setup_method(self):
        """设置测试环境"""
        from sqlmodel import Session, SQLModel, create_engine
        from sqlalchemy.pool import StaticPool

        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool
        )
        SQLModel.metadata.create_all(self.engine)
        self.session = Session(self.engine)

        self.task_repo = TaskRepositoryImpl(self.session)
        self.result_repo = ResultRepositoryImpl(self.session)

        self.task_service = TaskService(self.task_repo)
        self.engine_registry = get_engine_registry()
        self.computation_service = ComputationService(self.task_repo, self.result_repo, self.engine_registry)

    def teardown_method(self):
        """清理测试环境"""
        try:
            self.session.close()
            self.engine.dispose()
        except:
            pass

    def test_complete_task_lifecycle(self):
        """测试完整任务生命周期"""
        created_task = self.task_service.create_task(
            title="完整生命周期测试",
            description="测试从创建到完成的完整流程",
            task_type=TaskType.GENERAL,
            priority=Priority.HIGH,
            parameters={"test_param": "lifecycle_test"}
        )
        assert created_task.status == Status.PENDING
        assert created_task.id is not None

        started_task = self.task_service.start_task(created_task.id)
        assert started_task.status == Status.IN_PROGRESS
        assert started_task.started_at is not None

        time.sleep(0.1)

        completed_task = self.task_service.complete_task(created_task.id, computation_time=5.5)
        assert completed_task.status == Status.COMPLETED
        assert completed_task.completed_at is not None
        assert completed_task.computation_time is not None
        assert completed_task.computation_time >= 0

    def test_task_status_transitions(self):
        """测试任务状态转换"""
        created_task = self.task_service.create_task(
            title="状态转换测试",
            description="测试任务状态的正确转换",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            parameters={}
        )

        assert created_task.status == Status.PENDING

        in_progress_task = self.task_service.start_task(created_task.id)
        assert in_progress_task.status == Status.IN_PROGRESS

        paused_task = self.task_service.pause_task(created_task.id)
        assert paused_task.status == Status.PAUSED

        resumed_task = self.task_service.resume_task(created_task.id)
        assert resumed_task.status == Status.IN_PROGRESS

        completed_task = self.task_service.complete_task(created_task.id, computation_time=3.2)
        assert completed_task.status == Status.COMPLETED

    def test_task_priority_filtering(self):
        """测试任务优先级过滤"""
        tasks = []
        priorities = [Priority.LOW, Priority.MEDIUM, Priority.HIGH]

        for priority in priorities:
            task = self.task_service.create_task(
                title=f"优先级{priority.value}任务",
                description=f"测试{priority.value}优先级",
                task_type=TaskType.GENERAL,
                priority=priority,
                parameters={}
            )
            tasks.append(task)

        high_priority_tasks = self.task_repo.find_by_priority("high")
        assert len(high_priority_tasks) >= 1

    def test_task_type_filtering(self):
        """测试任务类型过滤"""
        task1 = self.task_service.create_task(
            title="通用任务",
            description="通用任务测试",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            parameters={}
        )

        task2 = self.task_service.create_task(
            title="波前任务",
            description="波前任务测试",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.MEDIUM,
            parameters={}
        )

        general_tasks = self.task_repo.find_by_type(TaskType.GENERAL.value)
        wavefront_tasks = self.task_repo.find_by_type(TaskType.WAVEFRONT.value)

        assert len(general_tasks) >= 1
        assert len(wavefront_tasks) >= 1

    def test_task_search_functionality(self):
        """测试任务搜索功能"""
        task1 = self.task_service.create_task(
            title="数据分析任务",
            description="分析光学系统数据",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            parameters={}
        )

        task2 = self.task_service.create_task(
            title="波前计算任务",
            description="计算波前相位",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            parameters={}
        )

        search_results = self.task_repo.search("数据分析")
        assert len(search_results) >= 1

    def test_task_pagination(self):
        """测试任务分页"""
        tasks = []
        for i in range(10):
            task = self.task_service.create_task(
                title=f"分页测试任务{i}",
                description=f"任务{i}的描述",
                task_type=TaskType.GENERAL,
                priority=Priority.LOW,
                parameters={}
            )
            tasks.append(task)

        page1_tasks = self.task_repo.find_paginated(skip=0, limit=5)
        assert len(page1_tasks) >= 1
        assert len(page1_tasks) <= 5

        page2_tasks = self.task_repo.find_paginated(skip=5, limit=5)
        assert len(page2_tasks) >= 1
        assert len(page2_tasks) <= 5

    def test_task_metadata_management(self):
        """测试任务元数据管理"""
        metadata = {
            "experiment_id": "EXP-001",
            "equipment": "telescope_1",
            "date": datetime.now(timezone.utc).isoformat(),
            "custom_field": "custom_value"
        }

        task = self.task_service.create_task(
            title="元数据测试任务",
            description="测试任务元数据",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            parameters=metadata
        )

        retrieved_task = self.task_service.get_task_by_id(task.id)
        assert retrieved_task.parameters == metadata

    def test_task_statistics_and_reporting(self):
        """测试任务统计和报告"""
        for i in range(5):
            self.task_service.create_task(
                title=f"统计任务{i}",
                description=f"用于统计的任务{i}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM if i < 3 else Priority.HIGH,
                parameters={}
            )

        stats = self.task_service.get_task_statistics()

        assert "total_tasks" in stats
        assert "by_status" in stats
        assert stats["total_tasks"] >= 5

    def test_error_handling_and_robustness(self):
        """测试错误处理和健壮性"""
        from optics_tools.domain.exceptions.task_exceptions import TaskNotFoundError

        invalid_id = uuid4()

        with pytest.raises(TaskNotFoundError):
            self.task_service.get_task_by_id(invalid_id)

        with pytest.raises(TaskNotFoundError):
            self.task_service.start_task(invalid_id)

        with pytest.raises(TaskNotFoundError):
            self.task_service.complete_task(invalid_id, computation_time=10.0)
