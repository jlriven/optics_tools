"""
任务服务测试 - 简化版本
"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime
from uuid import uuid4

from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.repositories.task_repository import TaskRepository
from optics_tools.domain.exceptions.task_exceptions import TaskNotFoundError, TaskValidationError


class TestTaskServiceSimplified:
    """简化的任务服务测试"""

    @pytest.fixture
    def task_service(self):
        """创建任务服务实例"""
        mock_repo = MagicMock(spec=TaskRepository)
        return TaskService(mock_repo)

    @pytest.fixture
    def sample_task_data(self):
        """创建示例任务数据"""
        return {
            "title": "Test Task",
            "description": "A test task description",
            "task_type": TaskType.WAVEFRONT,
            "priority": Priority.HIGH,
            "parameters": {"wavelength": 632.8}
        }

    def test_service_initialization(self, task_service):
        """测试服务初始化"""
        assert task_service.task_repository is not None

    def test_create_task_success(self, task_service, sample_task_data):
        """测试成功创建任务"""
        from uuid import uuid4

        expected_task = Task(
            id=uuid4(),
            title=sample_task_data["title"],
            description=sample_task_data["description"],
            task_type=sample_task_data["task_type"],
            priority=sample_task_data["priority"],
            parameters=sample_task_data["parameters"]
        )

        with patch.object(task_service.task_repository, 'create') as mock_create:
            mock_create.return_value = expected_task
            task = task_service.create_task(**sample_task_data)

            assert task.title == sample_task_data["title"]
            assert task.description == sample_task_data["description"]
            assert task.task_type == sample_task_data["task_type"]
            assert task.priority == sample_task_data["priority"]
            assert task.parameters == sample_task_data["parameters"]
            mock_create.assert_called_once()

    def test_create_task_validation_empty_title(self, task_service):
        """测试空标题验证"""
        with pytest.raises(TaskValidationError, match="Title is required"):
            task_service.create_task("", "description", TaskType.WAVEFRONT)

    def test_get_task_by_id_success(self, task_service):
        """测试成功获取任务"""
        sample_task = Task(
            id=uuid4(),
            title="Test Task",
            description="Test description",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        
        with patch.object(task_service.task_repository, 'find_by_id') as mock_find:
            mock_find.return_value = sample_task
            
            result = task_service.get_task_by_id(sample_task.id)
            
            assert result == sample_task
            mock_find.assert_called_once_with(sample_task.id)

    def test_get_task_by_id_not_found(self, task_service):
        """测试获取不存在的任务"""
        with patch.object(task_service.task_repository, 'find_by_id') as mock_find:
            mock_find.return_value = None
            
            with pytest.raises(TaskNotFoundError):
                task_service.get_task_by_id(uuid4())

    def test_start_task_success(self, task_service):
        """测试成功启动任务"""
        sample_task = Task(
            id=uuid4(),
            title="Test Task",
            description="Test description",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING
        )

        with patch.object(task_service.task_repository, 'find_by_id') as mock_find, \
             patch.object(task_service.task_repository, 'update') as mock_update:

            mock_find.return_value = sample_task
            mock_update.return_value = sample_task  # Return the updated task

            result = task_service.start_task(sample_task.id)

            assert result.status == Status.IN_PROGRESS
            assert result.started_at is not None
            mock_find.assert_called_once_with(sample_task.id)
            mock_update.assert_called_once()

    def test_start_task_invalid_status(self, task_service):
        """测试启动无效状态的任务"""
        sample_task = Task(
            id=uuid4(),
            title="Test Task",
            description="Test description",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.COMPLETED  # 已完成任务不能启动
        )

        with patch.object(task_service.task_repository, 'find_by_id') as mock_find:
            mock_find.return_value = sample_task

            with pytest.raises(ValueError):
                task_service.start_task(sample_task.id)

    def test_complete_task_success(self, task_service):
        """测试成功完成任务"""
        sample_task = Task(
            id=uuid4(),
            title="Test Task",
            description="Test description",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.IN_PROGRESS
        )

        with patch.object(task_service.task_repository, 'find_by_id') as mock_find, \
             patch.object(task_service.task_repository, 'update') as mock_update:

            mock_find.return_value = sample_task
            mock_update.return_value = sample_task  # Return the updated task

            result = task_service.complete_task(sample_task.id, computation_time=120.5)

            assert result.status == Status.COMPLETED
            assert result.completed_at is not None
            assert result.computation_time == 120.5
            mock_find.assert_called_once_with(sample_task.id)
            mock_update.assert_called_once()

    def test_delete_task_success(self, task_service):
        """测试成功删除任务"""
        sample_task = Task(
            id=uuid4(),
            title="Test Task",
            description="Test description",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM
        )
        
        with patch.object(task_service.task_repository, 'find_by_id') as mock_find, \
             patch.object(task_service.task_repository, 'delete') as mock_delete:
            
            mock_find.return_value = sample_task
            mock_delete.return_value = True
            
            result = task_service.delete_task(sample_task.id)
            
            assert result is True
            mock_find.assert_called_once_with(sample_task.id)
            mock_delete.assert_called_once_with(sample_task.id)

    def test_delete_task_not_found(self, task_service):
        """测试删除不存在的任务"""
        with patch.object(task_service.task_repository, 'find_by_id') as mock_find:
            mock_find.return_value = None
            
            with pytest.raises(TaskNotFoundError):
                task_service.delete_task(uuid4())

    def test_get_tasks_basic(self, task_service):
        """测试获取任务列表"""
        sample_tasks = [
            Task(
                id=uuid4(),
                title=f"Task {i}",
                description=f"Description {i}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM
            ) for i in range(3)
        ]
        
        with patch.object(task_service.task_repository, 'find_paginated') as mock_find:
            mock_find.return_value = (sample_tasks, len(sample_tasks))
            
            tasks, total = task_service.get_tasks()
            
            assert len(tasks) == 3
            assert total == 3
            mock_find.assert_called_once()

    def test_get_statistics(self, task_service):
        """测试获取统计信息"""
        # Create mock tasks
        pending_tasks = [
            Task(id=uuid4(), title=f"Task {i}", description=f"Desc {i}", task_type=TaskType.GENERAL, priority=Priority.MEDIUM, status=Status.PENDING)
            for i in range(5)
        ]
        in_progress_tasks = [
            Task(id=uuid4(), title=f"Task {i}", description=f"Desc {i}", task_type=TaskType.GENERAL, priority=Priority.MEDIUM, status=Status.IN_PROGRESS)
            for i in range(3)
        ]
        completed_tasks = [
            Task(id=uuid4(), title=f"Task {i}", description=f"Desc {i}", task_type=TaskType.GENERAL, priority=Priority.MEDIUM, status=Status.COMPLETED)
            for i in range(10)
        ]
        failed_tasks = [
            Task(id=uuid4(), title=f"Task {i}", description=f"Desc {i}", task_type=TaskType.GENERAL, priority=Priority.MEDIUM, status=Status.FAILED)
            for i in range(2)
        ]
        all_tasks = pending_tasks + in_progress_tasks + completed_tasks + failed_tasks

        with patch.object(task_service.task_repository, 'find_by_status') as mock_find_status, \
             patch.object(task_service.task_repository, 'find_all') as mock_find_all, \
             patch.object(task_service.task_repository, 'find_by_type') as mock_find_type:

            mock_find_status.side_effect = lambda status: {
                Status.PENDING: pending_tasks,
                Status.IN_PROGRESS: in_progress_tasks,
                Status.COMPLETED: completed_tasks,
                Status.FAILED: failed_tasks
            }.get(status, [])
            mock_find_all.return_value = all_tasks
            mock_find_type.side_effect = lambda task_type: all_tasks

            stats = task_service.get_task_statistics()

            assert 'total_tasks' in stats
            assert 'by_status' in stats
            assert stats['by_status']['pending'] == 5
            assert stats['by_status']['in_progress'] == 3
            assert stats['by_status']['completed'] == 10
            assert stats['by_status']['failed'] == 2
            assert stats['total_tasks'] == 20