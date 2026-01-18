"""
TaskService测试
"""

import pytest
from unittest.mock import Mock, patch
from uuid import UUID, uuid4
from datetime import datetime

from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task import Task
from optics_tools.domain.entities.status import Status
from optics_tools.domain.entities.priority import Priority
from optics_tools.domain.entities.task_type import TaskType
from optics_tools.domain.exceptions.task_exceptions import (
    TaskNotFoundError,
    TaskValidationError,
)
from optics_tools.domain.events.task_events import TaskDeletedEvent


class TestTaskService:
    """TaskService测试类"""

    @pytest.fixture
    def mock_repository(self):
        """模拟任务仓储"""
        return Mock()

    @pytest.fixture
    def task_service(self, mock_repository):
        """创建TaskService实例"""
        return TaskService(mock_repository)

    def test_create_task_success(self, task_service, mock_repository):
        """测试成功创建任务"""
        task_data = {
            "title": "新任务",
            "description": "任务描述",
            "task_type": TaskType.WAVEFRONT,
            "priority": Priority.HIGH,
            "tags": ["光学", "计算"],
        }

        expected_task = Task(
            id=UUID("12345678-1234-5678-9123-456614174000"),
            title="新任务",
            description="任务描述",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.PENDING,
            created_at=datetime.now(),
        )

        mock_repository.create.return_value = expected_task

        result = task_service.create_task(**task_data)

        assert result.title == "新任务"
        assert result.description == "任务描述"
        assert result.task_type == TaskType.WAVEFRONT
        assert result.priority == Priority.HIGH
        assert result.tags == ["光学", "计算"]
        assert result.status == Status.PENDING

        mock_repository.create.assert_called_once()

    def test_create_task_invalid_title(self, task_service):
        """测试创建任务时标题无效"""
        with pytest.raises(TaskValidationError, match="Title is required"):
            task_service.create_task(title="")

        with pytest.raises(TaskValidationError, match="Title is required"):
            task_service.create_task(title=None)

        with pytest.raises(TaskValidationError, match="Title too long"):
            task_service.create_task(title="a" * 256)

    def test_create_task_invalid_due_date(self, task_service):
        """测试创建任务时截止日期无效"""
        past_date = datetime(2020, 1, 1)
        with pytest.raises(TaskValidationError, match="Due date must be in the future"):
            task_service.create_task(title="任务", due_date=past_date)

    def test_create_task_too_many_tags(self, task_service):
        """测试创建任务时标签过多"""
        with pytest.raises(TaskValidationError, match="Maximum 10 tags allowed"):
            task_service.create_task(title="任务", tags=[f"tag{i}" for i in range(11)])

    def test_get_task_by_id_success(self, task_service, mock_repository):
        """测试成功根据ID获取任务"""
        task_id = uuid4()
        expected_task = Task(
            id=task_id,
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.now(),
            updated_at=datetime.utcnow(),
        )

        mock_repository.find_by_id.return_value = expected_task

        result = task_service.get_task_by_id(task_id)

        assert result.id == task_id
        assert result.title == "测试任务"
        mock_repository.find_by_id.assert_called_once_with(task_id)

    def test_get_task_by_id_not_found(self, task_service, mock_repository):
        """测试根据ID获取任务时未找到"""
        task_id = uuid4()
        mock_repository.find_by_id.return_value = None

        with pytest.raises(TaskNotFoundError):
            task_service.get_task_by_id(task_id)

    def test_update_task_success(self, task_service, mock_repository):
        """测试成功更新任务"""
        task_id = uuid4()
        original_task = Task(
            id=task_id,
            title="原始标题",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.now(),
            updated_at=datetime.utcnow(),
        )

        updated_task = Task(
            id=task_id,
            title="新标题",
            task_type=TaskType.GENERAL,
            priority=Priority.HIGH,
            status=Status.PENDING,
            created_at=datetime.now(),
            updated_at=datetime.utcnow(),
        )

        mock_repository.find_by_id.return_value = original_task
        mock_repository.update.return_value = updated_task

        result = task_service.update_task(
            task_id=task_id, title="新标题", priority=Priority.HIGH
        )

        assert result.title == "新标题"
        assert result.priority == Priority.HIGH
        mock_repository.find_by_id.assert_called_once_with(task_id)
        mock_repository.update.assert_called_once()

    def test_delete_task_success(self, task_service, mock_repository):
        """测试成功删除任务"""
        task_id = uuid4()
        task = Task(
            id=task_id,
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.now(),
            updated_at=datetime.utcnow(),
        )

        mock_repository.find_by_id.return_value = task
        mock_repository.delete.return_value = True

        result = task_service.delete_task(task_id)

        assert result is True
        mock_repository.find_by_id.assert_called_once_with(task_id)
        mock_repository.delete.assert_called_once_with(task_id)

    def test_start_task_success(self, task_service, mock_repository):
        """测试成功开始任务"""
        task_id = uuid4()
        task = Task(
            id=task_id,
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.now(),
            updated_at=datetime.utcnow(),
        )

        task.start()  # Start the task manually for setup
        mock_repository.find_by_id.return_value = task
        mock_repository.update.return_value = task

        result = task_service.start_task(task_id)

        assert result.status == Status.IN_PROGRESS
        assert result.started_at is not None
        mock_repository.find_by_id.assert_called_once_with(task_id)
        mock_repository.update.assert_called_once()

    def test_complete_task_success(self, task_service, mock_repository):
        """测试成功完成任务"""
        task_id = uuid4()
        task = Task(
            id=task_id,
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.IN_PROGRESS,
            created_at=datetime.now(),
            updated_at=datetime.utcnow(),
        )

        task.complete()  # Complete the task manually for setup
        mock_repository.find_by_id.return_value = task
        mock_repository.update.return_value = task

        result = task_service.complete_task(task_id, computation_time=123.45)

        assert result.status == Status.COMPLETED
        assert result.completed_at is not None
        assert result.computation_time == 123.45
        mock_repository.find_by_id.assert_called_once_with(task_id)
        mock_repository.update.assert_called_once()

    def test_get_task_statistics(self, task_service, mock_repository):
        """测试获取任务统计信息"""
        # Mock repository responses
        mock_repository.find_by_status.side_effect = lambda status: [
            Task(
                id=uuid4(),
                title=f"Task {i}",
                task_type=TaskType.GENERAL,
                priority=Priority.MEDIUM,
                status=status,
                created_at=datetime.now(),
                updated_at=datetime.utcnow(),
            )
            for i in range(2)  # Return 2 tasks for each status
        ]

        result = task_service.get_task_statistics()

        assert "by_status" in result
        assert "by_type" in result
        assert "by_priority" in result
        assert "total_tasks" in result

        # Check that all statuses are present
        for status in Status:
            assert status.value in result["by_status"]
            assert isinstance(result["by_status"][status.value], int)
