"""
TaskRepositoryImpl的集成测试
"""

import pytest
from datetime import datetime, timezone, timedelta
from uuid import uuid4

from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.database.models import TaskTable
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.repositories.task_repository import TaskFilter


class TestTaskRepositoryIntegration:
    """TaskRepository集成测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 使用内存SQLite数据库进行测试
        import tempfile
        import os
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from optics_tools.infrastructure.database.connection import DatabaseManager
        
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        
        # 创建数据库引擎
        self.engine = create_engine(f'sqlite:///{self.db_path}', echo=False)
        
        # 创建会话工厂
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # 创建表
        TaskTable.metadata.create_all(self.engine)
        
        # 创建仓储（使用DatabaseManager）
        from optics_tools.infrastructure.database.connection import DatabaseManager
        self.db_manager = DatabaseManager(f'sqlite:///{self.db_path}')
        self.repo = TaskRepositoryImpl(self.db_manager)
    
    def teardown_method(self):
        """清理测试环境"""
        import os
        try:
            self.temp_db.close()
            if os.path.exists(self.db_path):
                os.unlink(self.db_path)
        except:
            pass
    
    def test_create_and_find_task(self):
        """测试创建和查找任务"""
        # 创建任务
        task = Task(
            title="集成测试任务",
            description="这是一个集成测试任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            tags=["光学", "测试"]
        )
        
        # 保存任务
        created_task = self.repo.create(task)
        
        assert created_task.title == task.title
        assert created_task.description == task.description
        assert created_task.task_type == task.task_type
        assert created_task.priority == task.priority
        assert created_task.tags == task.tags
        assert created_task.id == task.id
        assert created_task.status == Status.PENDING
        
        # 查找任务
        found_task = self.repo.find_by_id(task.id)
        assert found_task is not None
        assert found_task.id == task.id
        assert found_task.title == task.title
    
    def test_update_task(self):
        """测试更新任务"""
        # 创建任务
        task = Task(
            title="原始任务",
            description="原始描述",
            task_type=TaskType.GENERAL,
            priority=Priority.LOW
        )
        created_task = self.repo.create(task)
        
        # 更新任务
        updated_task = self.repo.update(created_task)
        
        # 修改字段
        updated_task.title = "更新后的任务"
        updated_task.description = "更新后的描述"
        updated_task.priority = Priority.HIGH
        updated_task.tags = ["更新", "标签"]
        
        # 保存更新
        final_task = self.repo.update(updated_task)
        
        # 验证更新
        assert final_task.title == "更新后的任务"
        assert final_task.description == "更新后的描述"
        assert final_task.priority == Priority.HIGH
        assert final_task.tags == ["更新", "标签"]
    
    def test_delete_task(self):
        """测试删除任务"""
        # 创建任务
        task = Task(title="待删除任务")
        created_task = self.repo.create(task)
        
        # 确认任务存在
        found_task = self.repo.find_by_id(task.id)
        assert found_task is not None
        
        # 删除任务
        delete_result = self.repo.delete(task.id)
        assert delete_result is True
        
        # 确认任务不存在
        found_task = self.repo.find_by_id(task.id)
        assert found_task is None
    
    def test_find_all_with_pagination(self):
        """测试分页查找所有任务"""
        # 创建多个任务
        tasks = []
        for i in range(10):
            task = Task(title=f"任务{i}")
            created_task = self.repo.create(task)
            tasks.append(created_task)
        
        # 测试分页
        all_tasks, total = self.repo.find_paginated(skip=0, limit=5)
        assert len(all_tasks) == 5
        assert total == 10
        
        # 第二页
        second_page, total = self.repo.find_paginated(skip=5, limit=5)
        assert len(second_page) == 5
        assert total == 10
        
        # 验证分页结果不重复
        first_ids = {task.id for task in all_tasks}
        second_ids = {task.id for task in second_page}
        assert len(first_ids.intersection(second_ids)) == 0
    
    def test_find_by_status(self):
        """测试按状态查找任务"""
        # 创建不同状态的任务
        pending_task = Task(title="待处理任务")
        created_pending = self.repo.create(pending_task)
        
        # 手动创建并更新任务为进行中状态
        in_progress_task = Task(title="进行中任务")
        created_in_progress = self.repo.create(in_progress_task)
        created_in_progress.start()
        updated_in_progress = self.repo.update(created_in_progress)
        
        # 查找待处理任务
        pending_tasks = self.repo.find_by_status(Status.PENDING.value)
        assert len(pending_tasks) >= 1
        assert any(task.id == created_pending.id for task in pending_tasks)
        
        # 查找进行中任务
        in_progress_tasks = self.repo.find_by_status(Status.IN_PROGRESS.value)
        assert len(in_progress_tasks) >= 1
        assert any(task.id == created_in_progress.id for task in in_progress_tasks)
    
    def test_find_by_type(self):
        """测试按类型查找任务"""
        # 创建不同类型的任务
        general_task = Task(title="通用任务", task_type=TaskType.GENERAL)
        wavefront_task = Task(title="波前任务", task_type=TaskType.WAVEFRONT)
        
        created_general = self.repo.create(general_task)
        created_wavefront = self.repo.create(wavefront_task)
        
        # 查找通用任务
        general_tasks = self.repo.find_by_type(TaskType.GENERAL.value)
        assert len(general_tasks) >= 1
        assert any(task.id == created_general.id for task in general_tasks)
        
        # 查找波前任务
        wavefront_tasks = self.repo.find_by_type(TaskType.WAVEFRONT.value)
        assert len(wavefront_tasks) >= 1
        assert any(task.id == created_wavefront.id for task in wavefront_tasks)
    
    def test_find_by_priority(self):
        """测试按优先级查找任务"""
        # 创建不同优先级的任务
        low_task = Task(title="低优先级任务", priority=Priority.LOW)
        high_task = Task(title="高优先级任务", priority=Priority.HIGH)
        
        created_low = self.repo.create(low_task)
        created_high = self.repo.create(high_task)
        
        # 查找低优先级任务
        low_tasks = self.repo.find_by_priority(Priority.LOW.value)
        assert len(low_tasks) >= 1
        assert any(task.id == created_low.id for task in low_tasks)
        
        # 查找高优先级任务
        high_tasks = self.repo.find_by_priority(Priority.HIGH.value)
        assert len(high_tasks) >= 1
        assert any(task.id == created_high.id for task in high_tasks)
    
    def test_search_tasks(self):
        """测试搜索任务"""
        # 创建任务
        task1 = Task(title="光学计算任务", description="关于光的计算")
        task2 = Task(title="数据处理任务", description="处理图像数据")
        task3 = Task(title="其他任务", description="不包含关键词")
        
        created1 = self.repo.create(task1)
        created2 = self.repo.create(task2)
        created3 = self.repo.create(task3)
        
        # 搜索"光学"
        optical_results = self.repo.search("光学")
        assert len(optical_results) >= 1
        assert any(task.id == created1.id for task in optical_results)
        
        # 搜索"数据"
        data_results = self.repo.search("数据")
        assert len(data_results) >= 1
        assert any(task.id == created2.id for task in data_results)
        
        # 搜索"任务"
        task_results = self.repo.search("任务")
        assert len(task_results) >= 3  # 所有任务都包含"任务"
    
    def test_count_tasks(self):
        """测试统计任务数量"""
        # 创建一些任务
        initial_count = self.repo.count()
        
        # 创建更多任务
        for i in range(5):
            task = Task(title=f"统计测试任务{i}")
            self.repo.create(task)
        
        final_count = self.repo.count()
        assert final_count == initial_count + 5
    
    def test_complex_filters(self):
        """测试复杂过滤条件"""
        # 创建不同类型的任务
        base_time = datetime.now(timezone.utc)
        
        # 创建任务1：高优先级、波前类型、昨天创建
        task1 = Task(
            title="高优先级波前任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            tags=["光学", "高优先级"]
        )
        created1 = self.repo.create(task1)
        
        # 手动设置创建时间为昨天
        from optics_tools.infrastructure.database.models import TaskTable
        with self.repo._get_session() as session:
            db_task = session.query(TaskTable).filter(TaskTable.id == created1.id).first()
            db_task.created_at = base_time - timedelta(days=1)
            session.commit()
        
        # 创建任务2：今天创建的通用任务
        task2 = Task(
            title="今日通用任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            tags=["通用"]
        )
        created2 = self.repo.create(task2)
        
        # 测试过滤器
        filters = TaskFilter(
            priority=Priority.HIGH.value,
            task_type=TaskType.WAVEFRONT.value,
            tags=["光学"],
            created_after=base_time - timedelta(days=2),
            created_before=base_time
        )
        
        filtered_tasks, total = self.repo.find_paginated(filters)
        assert len(filtered_tasks) == 1
        assert total == 1
        assert filtered_tasks[0].id == created1.id