"""
任务工作流集成测试
"""
import pytest
from uuid import uuid4
from datetime import datetime, timedelta, timezone

from optics_tools.infrastructure.database.connection import DatabaseManager
from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task import Task
from optics_tools.domain.entities.status import Status
from optics_tools.domain.entities.priority import Priority
from optics_tools.domain.entities.task_type import TaskType


class TestTaskWorkflow:
    """任务工作流集成测试"""
    
    @pytest.fixture(scope="function")
    def test_db(self):
        """创建测试数据库"""
        db_manager = DatabaseManager("sqlite:///test_workflow.db")
        db_manager.initialize()
        yield db_manager
        db_manager.close()
    
    @pytest.fixture
    def task_repository(self, test_db):
        """创建任务仓储实例"""
        return TaskRepositoryImpl(test_db)
    
    @pytest.fixture
    def task_service(self, task_repository):
        """创建任务服务实例"""
        return TaskService(task_repository)
    
    def test_complete_task_workflow(self, task_service):
        """测试完整的任务工作流"""
        # 1. 创建任务
        task = task_service.create_task(
            title="集成测试任务",
            description="这是一个集成测试任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            due_date=datetime.now(timezone.utc) + timedelta(days=3),
            tags=["光学", "衍射", "计算"],
            parameters={
                "wavelength": 632.8,
                "aperture_diameter": 10.0,
                "focal_length": 100.0,
                "grid_size": 512
            }
        )
        
        assert task.status == Status.PENDING
        assert task.title == "集成测试任务"
        assert task.task_type == TaskType.WAVEFRONT
        assert task.priority == Priority.HIGH
        
        # 2. 获取任务
        retrieved_task = task_service.get_task_by_id(task.id)
        assert retrieved_task.id == task.id
        assert retrieved_task.title == task.title
        
        # 3. 开始任务
        started_task = task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        assert started_task.started_at is not None
        
        # 4. 更新任务
        updated_task = task_service.update_task(
            task.id,
            description="更新后的描述",
            tags=["光学", "衍射", "计算", "更新"]
        )
        assert updated_task.description == "更新后的描述"
        assert "更新" in updated_task.tags
        
        # 5. 完成任务
        completed_task = task_service.complete_task(
            task.id,
            computation_time=123.45
        )
        assert completed_task.status == Status.COMPLETED
        assert completed_task.completed_at is not None
        assert completed_task.computation_time == 123.45
        
        # 6. 获取任务列表
        tasks, total = task_service.get_tasks()
        assert len(tasks) >= 1
        assert total >= 1
        
        # 7. 按状态过滤
        pending_tasks = task_service.get_tasks_by_status(Status.PENDING)
        completed_tasks = task_service.get_tasks_by_status(Status.COMPLETED)
        assert len(completed_tasks) >= 1
        assert len(pending_tasks) >= 0  # May be 0 if this was the only task
        
        # 8. 按类型过滤
        wavefront_tasks = task_service.get_tasks_by_type(TaskType.WAVEFRONT)
        assert len(wavefront_tasks) >= 1
        
        # 9. 按标签过滤
        tagged_tasks = task_service.get_tasks_by_tags(["光学"])
        assert len(tagged_tasks) >= 1
        
        # 10. 搜索任务
        search_results = task_service.search_tasks("集成")
        assert len(search_results) >= 1
        
        # 11. 获取统计信息
        stats = task_service.get_task_statistics()
        assert "by_status" in stats
        assert "by_type" in stats
        assert "by_priority" in stats
        assert "total_tasks" in stats
        assert stats["total_tasks"] >= 1
    
    def test_task_cancellation_workflow(self, task_service):
        """测试任务取消工作流"""
        # 创建并开始任务
        task = task_service.create_task(
            title="可取消的任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        
        started_task = task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        
        # 取消任务
        cancelled_task = task_service.cancel_task(
            task.id,
            reason="用户主动取消"
        )
        
        assert cancelled_task.status == Status.CANCELLED
        assert cancelled_task.error_message == "用户主动取消"
        
        # 验证任务无法再次完成
        with pytest.raises(Exception):
            task_service.complete_task(task.id)
    
    def test_task_failure_workflow(self, task_service):
        """测试任务失败工作流"""
        # 创建并开始任务
        task = task_service.create_task(
            title="可能失败的任务",
            task_type=TaskType.GENERAL,
            priority=Priority.LOW
        )
        
        started_task = task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        
        # 设置任务失败
        failed_task = task_service.fail_task(
            task.id,
            error_message="计算参数错误"
        )
        
        assert failed_task.status == Status.FAILED
        assert failed_task.error_message == "计算参数错误"
        
        # 验证任务无法再次完成
        with pytest.raises(Exception):
            task_service.complete_task(task.id)
    
    def test_task_pause_resume_workflow(self, task_service):
        """测试任务暂停恢复工作流"""
        # 创建并开始任务
        task = task_service.create_task(
            title="可暂停的任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        
        started_task = task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        
        # 暂停任务
        paused_task = task_service.pause_task(task.id)
        assert paused_task.status == Status.PAUSED
        
        # 恢复任务
        resumed_task = task_service.resume_task(task.id)
        assert resumed_task.status == Status.IN_PROGRESS
        
        # 最终完成任务
        completed_task = task_service.complete_task(task.id)
        assert completed_task.status == Status.COMPLETED
    
    def test_bulk_task_operations(self, task_service):
        """测试批量任务操作"""
        # 创建多个任务
        task_ids = []
        for i in range(5):
            task = task_service.create_task(
                title=f"批量任务 {i+1}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM if i % 2 == 0 else Priority.HIGH
            )
            task_ids.append(task.id)
        
        # 获取所有任务
        all_tasks, total = task_service.get_tasks(limit=100)
        assert len(all_tasks) >= 5
        assert total >= 5
        
        # 开始所有任务
        for task_id in task_ids:
            task_service.start_task(task_id)
        
        # 完成所有任务
        for task_id in task_ids:
            task_service.complete_task(task_id, computation_time=10.0 + task_ids.index(task_id))
        
        # 验证统计信息
        stats = task_service.get_task_statistics()
        assert stats["by_status"]["completed"] >= 5
        assert stats["total_tasks"] >= 5
        
        # 清理：删除所有创建的任务
        for task_id in task_ids:
            task_service.delete_task(task_id)
        
        # 验证删除
        remaining_tasks, total = task_service.get_tasks()
        remaining_task_ids = [task.id for task in remaining_tasks]
        for deleted_task_id in task_ids:
            assert deleted_task_id not in remaining_task_ids
