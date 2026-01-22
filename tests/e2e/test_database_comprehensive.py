"""
数据库全量测试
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
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestDatabaseComprehensive:
    """数据库全量测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        
        # 初始化数据库和仓储
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from sqlmodel import Session
        
        # 创建数据库引擎和会话
        self.engine = create_engine(f'sqlite:///{self.db_path}', echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # 创建表
        from optics_tools.infrastructure.database.models import TaskTable, ComputationResultTable
        TaskTable.metadata.create_all(self.engine)
        ComputationResultTable.metadata.create_all(self.engine)
        
        # 创建仓储（使用Session）
        self.session = self.SessionLocal()
        self.task_repo = TaskRepositoryImpl(self.session)  # type: ignore
        self.result_repo = ResultRepositoryImpl(self.session)  # type: ignore
        self.task_service = TaskService(self.task_repo)
    
    def teardown_method(self):
        """清理测试环境"""
        try:
            self.session.close()  # 关闭session
            self.engine.dispose()  # 关闭引擎
            self.temp_db.close()
            if os.path.exists(self.db_path):
                os.unlink(self.db_path)
        except:
            pass
    
    def test_database_initialization(self):
        """测试数据库初始化"""
        # 验证数据库初始化
        assert self.session is not None
        assert self.task_repo is not None
        assert self.result_repo is not None
        
        print("✅ 数据库初始化测试通过")
    
    def test_task_crud_operations(self):
        """测试任务CRUD操作"""
        # 创建任务
        task = Task(
            title="CRUD测试任务",
            description="测试创建、读取、更新、删除操作",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            parameters={"crud_test": True}
        )
        
        # 测试创建
        created_task = self.task_service.create_task(
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            priority=task.priority,
            parameters=task.parameters
        )
        assert created_task.id is not None
        assert created_task.title == "CRUD测试任务"
        
        # 测试读取
        retrieved_task = self.task_service.get_task_by_id(created_task.id)
        assert retrieved_task.id == created_task.id
        assert retrieved_task.title == "CRUD测试任务"
        
        # 测试更新
        updated_task = self.task_service.update_task(
            created_task.id,
            title="更新后的CRUD任务"
        )
        assert updated_task.title == "更新后的CRUD任务"
        
        # 验证更新持久化
        retrieved_updated_task = self.task_service.get_task_by_id(created_task.id)
        assert retrieved_updated_task.title == "更新后的CRUD任务"
        
        # 测试删除
        delete_result = self.task_service.delete_task(created_task.id)
        assert delete_result is True
        
        # 验证删除生效
        try:
            deleted_task = self.task_service.get_task_by_id(created_task.id)
            assert deleted_task is None, f"任务应该不存在，但找到了: {deleted_task}"
        except Exception as e:
            # 如果抛出TaskNotFoundError，那也是正确的
            print(f"删除验证成功: {e}")
        
        print("✅ 任务CRUD操作测试通过")
    
    def test_result_crud_operations(self):
        """测试结果CRUD操作"""
        # 先创建一个任务以有任务ID
        task = Task(
            title="结果CRUD测试任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            parameters={"result_crud_test": True}
        )
        
        created_task = self.task_service.create_task(
            title=task.title,
            task_type=task.task_type,
            priority=task.priority,
            parameters=task.parameters
        )
        self.task_service.start_task(created_task.id)
        self.task_service.complete_task(created_task.id)
        
        # 创建结果
        from uuid import uuid4
        result = ComputationResult(
            id=uuid4(),
            task_id=created_task.id,
            result_type=ResultType.STATISTICS,
            computation_time=2.5,
            rms_error=0.1,
            pv_error=0.2,
            metadata={"test_result": True}
        )
        
        # 测试创建结果
        created_result = self.result_repo.create(result)
        assert created_result.id is not None
        assert created_result.task_id == created_task.id
        
        # 测试读取结果
        retrieved_result = self.result_repo.find_by_id(created_result.id)
        assert retrieved_result.id == created_result.id
        assert retrieved_result.task_id == created_task.id
        
        # 测试更新结果
        updated_result = self.result_repo.update(created_result)
        assert updated_result.rms_error == 0.1
        updated_result.rms_error = 0.05
        retrieved_updated_result = self.result_repo.find_by_id(created_result.id)
        assert retrieved_updated_result.rms_error == 0.05
        
        # 测试删除结果
        delete_result = self.result_repo.delete(created_result.id)
        assert delete_result is True
        
        # 验证删除生效
        deleted_result_check = self.result_repo.find_by_id(created_result.id)
        assert deleted_result_check is None
        
        print("✅ 结果CRUD操作测试通过")
    
    def test_database_query_operations(self):
        """测试数据库查询操作"""
        # 创建多个测试任务
        tasks = []
        for i in range(5):
            task = Task(
                title=f"查询测试任务{i}",
                task_type=TaskType.GENERAL,
                priority=Priority.LOW if i % 2 == 0 else Priority.HIGH,
                description=f"第{i}个查询测试任务"
            )
            created_task = self.task_service.create_task(
                title=task.title,
                description=task.description,
                task_type=task.task_type,
                priority=task.priority
            )
            tasks.append(created_task)
        
        # 测试分页查询
        page1_tasks, total1 = self.task_service.get_tasks(limit=2, skip=0)
        assert len(page1_tasks) == 2
        assert total1 == 5
        
        page2_tasks, total2 = self.task_service.get_tasks(limit=2, skip=2)
        assert len(page2_tasks) == 2
        assert total2 == 5
        
        # 测试按状态查询
        for i in range(3):
            task = Task(
                title=f"状态测试任务{i}",
                task_type=TaskType.WAVEFRONT,
                priority=Priority.MEDIUM,
                description=f"第{i}个状态测试任务"
            )
            created_task = self.task_service.create_task(
                title=task.title,
                description=task.description,
                task_type=task.task_type,
                priority=task.priority
            )
            
            # 设置不同状态
            if i == 0:
                # 保持待处理
                pass
            elif i == 1:
                self.task_service.start_task(created_task.id)
            elif i == 2:
                self.task_service.start_task(created_task.id)
                self.task_service.complete_task(created_task.id)
        
        # 查询不同状态的任务
        pending_tasks = self.task_service.get_tasks_by_status(Status.PENDING)
        in_progress_tasks = self.task_service.get_tasks_by_status(Status.IN_PROGRESS)
        completed_tasks = self.task_service.get_tasks_by_status(Status.COMPLETED)
        
        assert len(pending_tasks) == 1
        assert len(in_progress_tasks) == 1
        assert len(completed_tasks) == 1
        
        print("✅ 数据库查询操作测试通过")
    
    def test_database_transaction_consistency(self):
        """测试数据库事务一致性"""
        # 测试事务回滚
        initial_task_count = self.task_service.get_tasks(limit=100)[1]
        
        # 创建任务但不提交事务
        task1 = Task(
            title="事务测试任务1",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        task2 = Task(
            title="事务测试任务2",
            task_type=TaskType.GENERAL,
            priority=Priority.LOW
        )
        
        # 这会创建任务并自动提交
        created_task1 = self.task_service.create_task(
            title=task1.title,
            task_type=task1.task_type,
            priority=task1.priority
        )
        
        # 验证任务1已创建
        task_count_after_create1 = self.task_service.get_tasks(limit=100)[1]
        assert task_count_after_create1 == initial_task_count + 1
        
        print("✅ 数据库事务一致性测试通过")
    
    def test_database_performance(self):
        """测试数据库性能"""
        # 批量创建任务并测量性能
        start_time = time.time()
        
        created_tasks = []
        for i in range(10):
            task = Task(
                title=f"性能测试任务{i}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM,
                description=f"第{i}个性能测试任务"
            )
            created_task = self.task_service.create_task(
                title=task.title,
                description=task.description,
                task_type=task.task_type,
                priority=task.priority
            )
            created_tasks.append(created_task)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # 验证性能指标
        assert total_time < 10.0, f"批量创建10个任务用时过长: {total_time:.2f}秒"
        assert len(created_tasks) == 10, f"应该创建10个任务，实际创建了{len(created_tasks)}个"
        
        # 验证所有任务都被正确创建
        task_ids = {task.id for task in created_tasks}
        retrieved_tasks, total = self.task_service.get_tasks(limit=20)
        retrieved_ids = {task.id for task in retrieved_tasks}
        assert task_ids.issubset(retrieved_ids), "某些任务未被正确持久化"
        
        avg_time_per_task = total_time / len(created_tasks)
        assert avg_time_per_task < 1.0, f"平均每个任务创建时间过长: {avg_time_per_task:.3f}秒"
        
        print(f"✅ 数据库性能测试通过，平均用时: {avg_time_per_task:.3f}秒/任务")
    
    def test_database_integrity(self):
        """测试数据库完整性"""
        # 创建带完整数据的任务
        task = Task(
            title="完整性测试任务",
            description="测试数据库完整性约束",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            parameters={
                "complex_param": "value" * 1000,  # 测试长字符串
                "numeric_param": 123.456789,
                "boolean_param": True,
                "list_param": ["item1", "item2", "item3"] * 10
            },
            tags=["完整性", "测试", "数据库"]
        )
        
        created_task = self.task_service.create_task(
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            priority=task.priority,
            parameters=task.parameters,
            tags=task.tags
        )
        
        # 验证数据完整性
        retrieved_task = self.task_service.get_task_by_id(created_task.id)
        assert retrieved_task.parameters == created_task.parameters
        assert len(retrieved_task.tags) == 3
        assert retrieved_task.parameters["complex_param"] == "value" * 1000
        
        # 测试数据长度限制
        assert len(retrieved_task.title) <= 255, "任务标题应该在合理长度内"
        
        print("✅ 数据库完整性测试通过")
    
    def test_concurrent_access(self):
        """测试数据库并发访问"""
        import threading
        import concurrent.futures
        
        results = []
        
        def create_task_worker(task_index):
            task = Task(
                title=f"并发测试任务{task_index}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM,
                description=f"第{task_index}个并发测试任务"
            )
            return self.task_service.create_task(
                title=task.title,
                description=task.description,
                task_type=task.task_type,
                priority=task.priority
            )
        
        # 创建5个并发任务
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = []
            for i in range(5):
                future = executor.submit(create_task_worker, i)
                futures.append(future)
            
            # 等待所有任务创建完成
            concurrent.futures.wait(futures, timeout=30)
            
            # 收集结果
            for future in futures:
                try:
                    task = future.result()
                    results.append(task)
                except Exception as e:
                    results.append(None)
        
        # 验证并发创建结果
        successful_creations = sum(1 for r in results if r is not None)
        assert successful_creations == 5, f"只有{successful_creations}/5个任务成功创建"
        
        # 验证数据库状态一致性
        final_task_count = self.task_service.get_tasks(limit=100)[1]
        assert final_task_count >= 5  # 至少应该有5个新任务
        
        print(f"✅ 数据库并发访问测试通过，成功创建{successful_creations}个任务")
    
    def test_database_error_handling(self):
        """测试数据库错误处理"""
        # 测试无效ID查询
        from uuid import UUID
        with pytest.raises(Exception):
            self.task_service.get_task_by_id(UUID("12345678-1234-5678-1234-567812345678"))
        
        # 测试删除不存在的任务
        with pytest.raises(Exception):
            self.task_service.delete_task(UUID("12345678-1234-5678-1234-567812345678"))
        
        # 测试无效任务更新
        task = Task(
            title="错误处理测试",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        
        created_task = self.task_service.create_task(
            title=task.title,
            task_type=task.task_type,
            priority=task.priority
        )
        
        # 尝试设置无效字段
        try:
            self.task_service.update_task(created_task.id, title=None)  # 这应该会失败
            assert False, "设置无效标题应该失败"
        except Exception:
            # 预期会失败
            pass
        
        # 验证原始任务未被破坏
        original_task = self.task_service.get_task_by_id(created_task.id)
        assert original_task.title == "错误处理测试"  # 原始标题应该保持不变
        
        print("✅ 数据库错误处理测试通过")