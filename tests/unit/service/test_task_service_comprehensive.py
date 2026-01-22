"""
TaskService的全面单元测试
"""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, patch, call
from uuid import uuid4

from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.repositories.task_repository import TaskRepository
from optics_tools.domain.exceptions.task_exceptions import TaskNotFoundError, TaskValidationError


class MockTaskRepository(TaskRepository):
    """模拟TaskRepository实现"""
    
    def __init__(self):
        self.tasks = {}
    
    def create(self, task: Task) -> Task:
        self.tasks[str(task.id)] = task
        return task
    
    def find_by_id(self, task_id) -> Task:
        task_id = str(task_id)
        task = self.tasks.get(task_id)
        if not task:
            raise TaskNotFoundError(f"Task with id {task_id} not found")
        return task
    
    def find_all(self, filters=None) -> list[Task]:
        return list(self.tasks.values())
    
    def find_paginated(self, filters=None, skip=0, limit=100) -> tuple[list[Task], int]:
        tasks = list(self.tasks.values())
        total = len(tasks)
        return tasks[skip:skip+limit], total
    
    def update(self, task: Task) -> Task:
        task_id = str(task.id)
        if task_id not in self.tasks:
            raise TaskNotFoundError(f"Task with id {task_id} not found")
        self.tasks[task_id] = task
        return task
    
    def delete(self, task_id) -> bool:
        task_id = str(task_id)
        if task_id not in self.tasks:
            raise TaskNotFoundError(f"Task with id {task_id} not found")
        del self.tasks[task_id]
        return True
    
    def count(self, filters=None) -> int:
        return len(self.tasks)
    
    def find_by_status(self, status: str) -> list[Task]:
        status_enum = Status(status)
        return [task for task in self.tasks.values() if task.status == status_enum]
    
    def find_by_type(self, task_type: str) -> list[Task]:
        type_enum = TaskType(task_type)
        return [task for task in self.tasks.values() if task.task_type == type_enum]
    
    def find_by_tags(self, tags: list[str]) -> list[Task]:
        return [task for task in self.tasks.values() 
                if task.tags and any(tag in task.tags for tag in tags)]
    
    def search(self, query: str) -> list[Task]:
        query = query.lower()
        return [task for task in self.tasks.values() 
                if query in task.title.lower() or query in (task.description or "").lower()]


class TestTaskService:
    """TaskService测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        self.mock_repo = MockTaskRepository()
        self.task_service = TaskService(self.mock_repo)
    
    def test_create_task_basic(self):
        """测试基本任务创建"""
        task = self.task_service.create_task("测试任务")
        
        assert task.title == "测试任务"
        assert task.status == Status.PENDING
        assert task.priority == Priority.MEDIUM
        assert task.task_type == TaskType.GENERAL
        assert task.description is None
        assert task.tags == []
        assert task.parameters == {}
    
    def test_create_task_with_all_fields(self):
        """测试包含所有字段的任务创建"""
        due_date = datetime.now(timezone.utc) + timedelta(days=1)
        tags = ["光学", "计算"]
        parameters = {"wavelength": 632.8, "grid_size": 512}
        
        task = self.task_service.create_task(
            title="波前计算任务",
            description="这是一个光学波前计算任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            due_date=due_date,
            tags=tags,
            parameters=parameters
        )
        
        assert task.title == "波前计算任务"
        assert task.description == "这是一个光学波前计算任务"
        assert task.task_type == TaskType.WAVEFRONT
        assert task.priority == Priority.HIGH
        assert task.due_date == due_date
        assert task.tags == tags
        assert task.parameters == parameters
        assert task.status == Status.PENDING
    
    def test_create_task_empty_title(self):
        """测试空标题的任务创建应该失败"""
        with pytest.raises(TaskValidationError, match="Title is required"):
            self.task_service.create_task("")
    
    def test_create_task_whitespace_title(self):
        """测试空白标题的任务创建应该失败"""
        with pytest.raises(TaskValidationError, match="Title is required"):
            self.task_service.create_task("   ")
    
    def test_get_task_by_id(self):
        """测试根据ID获取任务"""
        task = self.task_service.create_task("测试任务")
        found_task = self.task_service.get_task_by_id(task.id)
        
        assert found_task.id == task.id
        assert found_task.title == task.title
    
    def test_get_task_by_id_not_found(self):
        """测试获取不存在的任务ID"""
        fake_uuid = uuid4()
        with pytest.raises(TaskNotFoundError, match=f"Task with id {fake_uuid} not found"):
            self.task_service.get_task_by_id(fake_uuid)
    
    def test_get_tasks_basic(self):
        """测试获取任务列表"""
        # 创建多个任务
        task1 = self.task_service.create_task("任务1")
        task2 = self.task_service.create_task("任务2")
        
        tasks, total = self.task_service.get_tasks()
        
        assert len(tasks) == 2
        assert total == 2
        task_ids = [task.id for task in tasks]
        assert task1.id in task_ids
        assert task2.id in task_ids
    
    def test_get_tasks_with_limit(self):
        """测试带限制的任务列表获取"""
        # 创建3个任务
        for i in range(3):
            self.task_service.create_task(f"任务{i}")
        
        tasks, total = self.task_service.get_tasks(limit=2)
        assert len(tasks) == 2
        assert total == 3
    
    def test_start_task(self):
        """测试启动任务"""
        task = self.task_service.create_task("测试任务")
        
        started_task = self.task_service.start_task(task.id)
        
        assert started_task.status == Status.IN_PROGRESS
        assert started_task.started_at is not None
    
    def test_start_task_not_found(self):
        """测试启动不存在的任务"""
        fake_uuid = uuid4()
        with pytest.raises(TaskNotFoundError):
            self.task_service.start_task(fake_uuid)
    
    def test_start_task_already_running(self):
        """测试启动已在运行的任务"""
        task = self.task_service.create_task("测试任务")
        self.task_service.start_task(task.id)
        
        with pytest.raises(ValueError, match="Cannot transition from in_progress to in_progress"):
            self.task_service.start_task(task.id)
    
    def test_complete_task(self):
        """测试完成任务"""
        task = self.task_service.create_task("测试任务")
        self.task_service.start_task(task.id)
        
        completed_task = self.task_service.complete_task(task.id, computation_time=123.45)
        
        assert completed_task.status == Status.COMPLETED
        assert completed_task.completed_at is not None
        assert completed_task.computation_time == 123.45
    
    def test_complete_task_not_started(self):
        """测试完成未启动的任务"""
        task = self.task_service.create_task("测试任务")
        
        with pytest.raises(ValueError, match="Cannot transition from pending to completed"):
            self.task_service.complete_task(task.id)
    
    def test_pause_task(self):
        """测试暂停任务"""
        task = self.task_service.create_task("测试任务")
        self.task_service.start_task(task.id)
        
        paused_task = self.task_service.pause_task(task.id)
        
        assert paused_task.status == Status.PAUSED
        assert paused_task.paused_at is not None
    
    def test_resume_task(self):
        """测试恢复任务"""
        task = self.task_service.create_task("测试任务")
        self.task_service.start_task(task.id)
        self.task_service.pause_task(task.id)
        
        resumed_task = self.task_service.resume_task(task.id)
        
        assert resumed_task.status == Status.IN_PROGRESS
    
    def test_cancel_task(self):
        """测试取消任务"""
        task = self.task_service.create_task("测试任务")
        
        cancelled_task = self.task_service.cancel_task(task.id, reason="用户取消")
        
        assert cancelled_task.status == Status.CANCELLED
        assert cancelled_task.error_message == "用户取消"
    
    def test_fail_task(self):
        """测试任务失败"""
        task = self.task_service.create_task("测试任务")
        self.task_service.start_task(task.id)
        
        failed_task = self.task_service.fail_task(task.id, error_message="计算错误")
        
        assert failed_task.status == Status.FAILED
        assert failed_task.error_message == "计算错误"
    
    def test_update_task(self):
        """测试更新任务"""
        task = self.task_service.create_task("原任务")
        
        updated_task = self.task_service.update_task(
            task.id,
            title="更新后的任务",
            description="更新后的描述",
            priority=Priority.HIGH
        )
        
        assert updated_task.title == "更新后的任务"
        assert updated_task.description == "更新后的描述"
        assert updated_task.priority == Priority.HIGH
    
    def test_delete_task(self):
        """测试删除任务"""
        task = self.task_service.create_task("待删除任务")
        
        result = self.task_service.delete_task(task.id)
        
        assert result is True
        with pytest.raises(TaskNotFoundError):
            self.task_service.get_task_by_id(task.id)
    
    def test_get_tasks_by_status(self):
        """测试根据状态获取任务"""
        task1 = self.task_service.create_task("任务1")
        task2 = self.task_service.create_task("任务2")
        
        self.task_service.start_task(task1.id)
        
        pending_tasks = self.task_service.get_tasks_by_status(Status.PENDING)
        in_progress_tasks = self.task_service.get_tasks_by_status(Status.IN_PROGRESS)
        
        assert len(pending_tasks) == 1
        assert pending_tasks[0].id == task2.id
        assert len(in_progress_tasks) == 1
        assert in_progress_tasks[0].id == task1.id
    
    def test_get_tasks_by_type(self):
        """测试根据类型获取任务"""
        task1 = self.task_service.create_task("任务1", task_type=TaskType.GENERAL)
        task2 = self.task_service.create_task("任务2", task_type=TaskType.WAVEFRONT)
        
        general_tasks = self.task_service.get_tasks_by_type(TaskType.GENERAL)
        wavefront_tasks = self.task_service.get_tasks_by_type(TaskType.WAVEFRONT)
        
        assert len(general_tasks) == 1
        assert general_tasks[0].id == task1.id
        assert len(wavefront_tasks) == 1
        assert wavefront_tasks[0].id == task2.id
    
    def test_get_tasks_by_priority(self):
        """测试根据优先级获取任务"""
        task1 = self.task_service.create_task("任务1", priority=Priority.LOW)
        task2 = self.task_service.create_task("任务2", priority=Priority.HIGH)
        
        low_tasks = self.task_service.get_tasks_by_priority(Priority.LOW)
        high_tasks = self.task_service.get_tasks_by_priority(Priority.HIGH)
        
        assert len(low_tasks) == 1
        assert low_tasks[0].id == task1.id
        assert len(high_tasks) == 1
        assert high_tasks[0].id == task2.id
    
    def test_search_tasks(self):
        """测试搜索任务"""
        task1 = self.task_service.create_task("光学计算任务", description="波前衍射计算")
        task2 = self.task_service.create_task("数据处理任务", description="图像处理")
        task3 = self.task_service.create_task("图像分析任务")
        
        # 搜索标题
        results = self.task_service.search_tasks("光学")
        assert len(results) == 1
        assert results[0].id == task1.id
        
        # 搜索描述
        results = self.task_service.search_tasks("图像")
        assert len(results) == 2
        assert any(task.id == task2.id for task in results)
        assert any(task.id == task3.id for task in results)
    
    def test_get_task_statistics(self):
        """测试获取任务统计信息"""
        # 创建不同状态的任务
        task1 = self.task_service.create_task("任务1", priority=Priority.HIGH)
        task2 = self.task_service.create_task("任务2", priority=Priority.LOW)
        task3 = self.task_service.create_task("任务3", task_type=TaskType.WAVEFRONT)
        
        self.task_service.start_task(task1.id)
        self.task_service.complete_task(task1.id)
        self.task_service.start_task(task2.id)
        
        stats = self.task_service.get_task_statistics()
        
        assert stats['total_tasks'] == 3
        assert stats['by_status'][Status.PENDING.value] == 1
        assert stats['by_status'][Status.IN_PROGRESS.value] == 1
        assert stats['by_status'][Status.COMPLETED.value] == 1
        assert stats['by_priority'][Priority.HIGH.value] == 1
        assert stats['by_priority'][Priority.LOW.value] == 1
        assert stats['by_priority'][Priority.MEDIUM.value] == 1
        assert stats['by_type'][TaskType.GENERAL.value] == 2
        assert stats['by_type'][TaskType.WAVEFRONT.value] == 1
    
    def test_get_pending_tasks(self):
        """测试获取待处理任务"""
        task1 = self.task_service.create_task("任务1")
        task2 = self.task_service.create_task("任务2")
        task3 = self.task_service.create_task("任务3")
        
        self.task_service.start_task(task2.id)
        
        pending_tasks = self.task_service.get_pending_tasks()
        
        assert len(pending_tasks) == 2
        assert any(task.id == task1.id for task in pending_tasks)
        assert any(task.id == task3.id for task in pending_tasks)
    
    def test_get_in_progress_tasks(self):
        """测试获取进行中任务"""
        task1 = self.task_service.create_task("任务1")
        task2 = self.task_service.create_task("任务2")
        
        self.task_service.start_task(task1.id)
        self.task_service.start_task(task2.id)
        
        in_progress_tasks = self.task_service.get_in_progress_tasks()
        
        assert len(in_progress_tasks) == 2
        assert any(task.id == task1.id for task in in_progress_tasks)
        assert any(task.id == task2.id for task in in_progress_tasks)
    
    def test_get_completed_tasks(self):
        """测试获取已完成任务"""
        task1 = self.task_service.create_task("任务1")
        task2 = self.task_service.create_task("任务2")
        
        self.task_service.start_task(task1.id)
        self.task_service.complete_task(task1.id)
        self.task_service.start_task(task2.id)
        self.task_service.complete_task(task2.id)
        
        completed_tasks = self.task_service.get_completed_tasks()
        
        assert len(completed_tasks) == 2
        assert any(task.id == task1.id for task in completed_tasks)
        assert any(task.id == task2.id for task in completed_tasks)
    
    def test_get_failed_tasks(self):
        """测试获取失败任务"""
        task1 = self.task_service.create_task("任务1")
        task2 = self.task_service.create_task("任务2")
        
        self.task_service.start_task(task1.id)
        self.task_service.fail_task(task1.id, "错误1")
        self.task_service.start_task(task2.id)
        self.task_service.fail_task(task2.id, "错误2")
        
        failed_tasks = self.task_service.get_failed_tasks()
        
        assert len(failed_tasks) == 2
        assert any(task.id == task1.id for task in failed_tasks)
        assert any(task.id == task2.id for task in failed_tasks)
    
    @patch('optics_tools.service.task_service.publish_event')
    def test_create_task_publishes_event(self, mock_publish):
        """测试创建任务时发布事件"""
        task = self.task_service.create_task("测试任务")
        
        # 验证事件发布
        mock_publish.assert_called_once()
        call_args = mock_publish.call_args[0][0]
        assert call_args.task_id == task.id
    
    @patch('optics_tools.service.task_service.publish_event')
    def test_start_task_publishes_event(self, mock_publish):
        """测试启动任务时发布事件"""
        task = self.task_service.create_task("测试任务")
        
        self.task_service.start_task(task.id)
        
        # 验证事件发布
        mock_publish.assert_called()
        # 至少应该有两个事件：TaskCreated和TaskStarted
        assert mock_publish.call_count >= 2