"""
任务服务测试
"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta
import uuid
from optics_tools.service.task_service import TaskService
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.repositories.task_repository import TaskRepository
from optics_tools.domain.events.task_events import TaskCreatedEvent, TaskCompletedEvent
from unittest.mock import MagicMock


class TestTaskService:
    """任务服务测试类"""

    @pytest.fixture
    def task_service(self, mock_task_repository):
        """创建任务服务实例"""
        service = TaskService(mock_task_repository)
        service.mock_repo = mock_task_repository  # Store reference for tests
        return service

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

    @pytest.fixture
    def mock_task_repository(self):
        """创建模拟任务仓库"""
        return MagicMock()

    @pytest.fixture
    def sample_task(self, sample_task_data):
        """创建示例任务实例"""
        return Task(
            id=uuid.uuid4(),
            title=sample_task_data["title"],
            description=sample_task_data["description"],
            task_type=sample_task_data["task_type"],
            status=Status.PENDING,
            priority=sample_task_data["priority"],
            parameters=sample_task_data["parameters"],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

    def test_service_initialization(self, task_service):
        """测试服务初始化"""
        assert task_service is not None
        assert hasattr(task_service, 'create_task')
        assert hasattr(task_service, 'get_task_by_id')

    def test_create_task_success(self, task_service, sample_task_data):
        """测试成功创建任务"""
        task_service.mock_repo.create.return_value = MagicMock(id=uuid.uuid4(), **sample_task_data)

        task = task_service.create_task(**sample_task_data)

        assert task is not None
        assert task.title == sample_task_data["title"]
        task_service.mock_repo.create.assert_called_once()

    def test_create_task_validation(self, task_service, sample_task_data):
        """测试任务创建验证"""
        # 测试空标题
        with pytest.raises(ValueError, match="Task title cannot be empty"):
            task_service.create_task("", "description", TaskType.WAVEFRONT)

        # 测试过长标题
        long_title = "A" * 201
        with pytest.raises(ValueError, match="Task title too long"):
            task_service.create_task(long_title, "description", TaskType.WAVEFRONT)

    def test_get_task_by_id_success(self, task_service, sample_task):
        """测试成功获取任务"""
        task_service.mock_repo.find_by_id.return_value = sample_task

        task = task_service.get_task_by_id(sample_task.id)

        assert task == sample_task
        task_service.mock_repo.find_by_id.assert_called_once_with(sample_task.id)

    def test_get_task_by_id_not_found(self, task_service):
        """测试获取不存在的任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = None

            task = task_service.get_task_by_id(uuid.uuid4())

            assert task is None

    def test_get_tasks_with_filters(self, task_service, sample_task):
        """测试获取任务列表带过滤"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_tasks.return_value = [sample_task], 1

            tasks, total = task_service.get_tasks(
                status=Status.PENDING,
                priority=Priority.HIGH,
                limit=10,
                offset=0
            )

            assert len(tasks) == 1
            assert total == 1
            assert tasks[0] == sample_task

    def test_update_task_success(self, task_service, sample_task):
        """测试成功更新任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            updated_task = sample_task.copy()
            updated_task.title = "Updated Title"
            mock_repo.update.return_value = updated_task

            result = task_service.update_task(sample_task.id, title="Updated Title")

            assert result.title == "Updated Title"
            mock_repo.update.assert_called_once()

    def test_update_task_not_found(self, task_service):
        """测试更新不存在的任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.update.side_effect = ValueError("Task not found")

            with pytest.raises(ValueError, match="Task not found"):
                task_service.update_task(uuid.uuid4(), title="New Title")

    def test_delete_task_success(self, task_service, sample_task):
        """测试成功删除任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.delete.return_value = True

            result = task_service.delete_task(sample_task.id)

            assert result is True
            mock_repo.delete.assert_called_once_with(sample_task.id)

    def test_delete_task_not_found(self, task_service):
        """测试删除不存在的任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.delete.return_value = False

            result = task_service.delete_task(uuid.uuid4())

            assert result is False

    def test_start_task_success(self, task_service, sample_task):
        """测试成功启动任务"""
        sample_task.status = Status.PENDING
        task_service.mock_repo.find_by_id.return_value = sample_task

        # Create updated task manually since Task doesn't have copy method
        updated_task = Task(
            id=sample_task.id,
            title=sample_task.title,
            description=sample_task.description,
            task_type=sample_task.task_type,
            priority=sample_task.priority,
            status=Status.IN_PROGRESS,
            created_at=sample_task.created_at,
            updated_at=sample_task.updated_at,
            started_at=datetime.now(),
            parameters=sample_task.parameters
        )
        task_service.mock_repo.update.return_value = updated_task

        result = task_service.start_task(sample_task.id)

        assert result.status == Status.IN_PROGRESS
        assert result.started_at is not None

    def test_start_task_invalid_status(self, task_service, sample_task):
        """测试启动无效状态的任务"""
        sample_task.status = Status.COMPLETED

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            with pytest.raises(ValueError, match="Cannot start task in status"):
                task_service.start_task(sample_task.id)

    def test_complete_task_success(self, task_service, sample_task):
        """测试成功完成任务"""
        sample_task.status = Status.RUNNING

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            updated_task = sample_task.copy()
            updated_task.status = Status.COMPLETED
            updated_task.completed_at = datetime.now()
            mock_repo.update.return_value = updated_task

            result = task_service.complete_task(sample_task.id)

            assert result.status == Status.COMPLETED
            assert result.completed_at is not None

    def test_complete_task_with_result(self, task_service, sample_task):
        """测试完成任务并设置结果"""
        sample_task.status = Status.RUNNING

        computation_result = ComputationResult(
            task_id=sample_task.id,
            success=True,
            computation_time=1.5,
            metadata={"result": "test"}
        )

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            updated_task = sample_task.copy()
            updated_task.status = Status.COMPLETED
            updated_task.result = computation_result
            mock_repo.update.return_value = updated_task

            result = task_service.complete_task(sample_task.id, computation_result)

            assert result.status == Status.COMPLETED
            assert result.result == computation_result

    def test_cancel_task_success(self, task_service, sample_task):
        """测试成功取消任务"""
        sample_task.status = Status.RUNNING

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            updated_task = sample_task.copy()
            updated_task.status = Status.CANCELLED
            mock_repo.update.return_value = updated_task

            result = task_service.cancel_task(sample_task.id)

            assert result.status == Status.CANCELLED

    def test_fail_task_success(self, task_service, sample_task):
        """测试成功标记任务失败"""
        sample_task.status = Status.RUNNING

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            updated_task = sample_task.copy()
            updated_task.status = Status.FAILED
            updated_task.error_message = "Test error"
            mock_repo.update.return_value = updated_task

            result = task_service.fail_task(sample_task.id, "Test error")

            assert result.status == Status.FAILED
            assert result.error_message == "Test error"

    def test_pause_task_success(self, task_service, sample_task):
        """测试成功暂停任务"""
        sample_task.status = Status.RUNNING

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            updated_task = sample_task.copy()
            updated_task.status = Status.PAUSED
            mock_repo.update.return_value = updated_task

            result = task_service.pause_task(sample_task.id)

            assert result.status == Status.PAUSED

    def test_resume_task_success(self, task_service, sample_task):
        """测试成功恢复任务"""
        sample_task.status = Status.PAUSED

        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.return_value = sample_task

            updated_task = sample_task.copy()
            updated_task.status = Status.RUNNING
            mock_repo.update.return_value = updated_task

            result = task_service.resume_task(sample_task.id)

            assert result.status == Status.RUNNING

    def test_get_statistics(self, task_service):
        """测试获取统计信息"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_statistics.return_value = {
                "total": 10,
                "pending": 3,
                "running": 2,
                "completed": 4,
                "failed": 1,
                "by_type": {"wavefront": 5, "fft": 3},
                "by_priority": {"high": 2, "medium": 6, "low": 2}
            }

            stats = task_service.get_statistics()

            assert stats["total"] == 10
            assert stats["completed"] == 4
            assert "by_type" in stats

    def test_get_pending_tasks(self, task_service, sample_task):
        """测试获取待处理任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_tasks.return_value = [sample_task], 1

            tasks = task_service.get_pending_tasks(limit=10)

            assert len(tasks) == 1
            mock_repo.get_tasks.assert_called_once()

    def test_get_tasks_by_type(self, task_service, sample_task):
        """测试按类型获取任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_tasks.return_value = [sample_task], 1

            tasks = task_service.get_tasks_by_type(TaskType.WAVEFRONT, limit=10)

            assert len(tasks) == 1

    def test_get_tasks_by_priority(self, task_service, sample_task):
        """测试按优先级获取任务"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_tasks.return_value = [sample_task], 1

            tasks = task_service.get_tasks_by_priority(Priority.HIGH, limit=10)

            assert len(tasks) == 1

    def test_task_lifecycle(self, task_service, sample_task_data):
        """测试完整任务生命周期"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            # 创建任务
            task = Task(id=uuid.uuid4(), **sample_task_data, status=Status.PENDING)
            mock_repo.create.return_value = task
            mock_repo.get_by_id.return_value = task

            created_task = task_service.create_task(**sample_task_data)
            assert created_task.status == Status.PENDING

            # 启动任务
            running_task = task.copy()
            running_task.status = Status.RUNNING
            mock_repo.update.return_value = running_task

            started_task = task_service.start_task(task.id)
            assert started_task.status == Status.RUNNING

            # 完成任务
            completed_task = running_task.copy()
            completed_task.status = Status.COMPLETED
            completed_task.completed_at = datetime.now()
            mock_repo.update.return_value = completed_task

            finished_task = task_service.complete_task(task.id)
            assert finished_task.status == Status.COMPLETED

    def test_concurrent_task_operations(self, task_service, sample_task):
        """测试并发任务操作"""
        import threading

        results = []
        errors = []

        def task_operation():
            try:
                result = task_service.get_task_by_id(sample_task.id)
                results.append(result)
            except Exception as e:
                errors.append(e)

        # 创建多个线程同时操作
        threads = []
        for i in range(5):
            thread = threading.Thread(target=task_operation)
            threads.append(thread)
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join(timeout=5.0)

        # 验证并发操作没有错误
        assert len(errors) == 0
        assert len(results) == 5

    def test_task_validation_edge_cases(self, task_service):
        """测试任务验证边界情况"""
        # 测试各种边界情况的验证
        edge_cases = [
            ("", "Empty title"),
            ("A" * 200, "Max length title"),
            ("Valid title", "Valid description"),
        ]

        for title, description in edge_cases:
            try:
                task_service.create_task(title, description, TaskType.WAVEFRONT)
            except ValueError:
                # 预期的一些边界情况会抛出异常
                pass

    def test_repository_error_handling(self, task_service):
        """测试仓库错误处理"""
        with patch.object(task_service, '_task_repository') as mock_repo:
            mock_repo.get_by_id.side_effect = Exception("Database error")

            with pytest.raises(Exception, match="Database error"):
                task_service.get_task_by_id(uuid.uuid4())

    def test_event_publishing(self, task_service, sample_task_data):
        """测试事件发布"""
        with patch.object(task_service, '_task_repository') as mock_repo, \
             patch('optics_tools.service.task_service.event_bus') as mock_bus:

            task = Task(id=uuid.uuid4(), **sample_task_data, status=Status.PENDING)
            mock_repo.create.return_value = task

            task_service.create_task(**sample_task_data)

            # 验证事件总线被调用
            mock_bus.publish.assert_called()

    def test_bulk_operations(self, task_service):
        """测试批量操作"""
        # 创建多个任务进行批量测试
        task_ids = [uuid.uuid4() for _ in range(5)]

        with patch.object(task_service, '_task_repository') as mock_repo:
            # 模拟批量获取
            tasks = [Task(id=task_id, title=f"Task {i}", task_type=TaskType.WAVEFRONT, status=Status.PENDING)
                    for i, task_id in enumerate(task_ids)]
            mock_repo.get_tasks.return_value = tasks, len(tasks)

            retrieved_tasks, total = task_service.get_tasks(limit=10)

            assert len(retrieved_tasks) == 5
            assert total == 5