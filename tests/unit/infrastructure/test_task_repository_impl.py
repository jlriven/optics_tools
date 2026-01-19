"""
任务仓库实现测试
"""
import pytest
from unittest.mock import Mock, MagicMock
from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.domain.entities.task import Task, TaskType, Priority, Status


class TestTaskRepositoryImpl:
    """任务仓库实现测试"""

    @pytest.fixture
    def task_repo(self):
        """TaskRepositoryImpl fixture"""
        from unittest.mock import Mock
        mock_session = Mock()
        return TaskRepositoryImpl(mock_session)

    @pytest.fixture
    def sample_task(self):
        """示例任务fixture"""
        from uuid import uuid4
        return Task(
            id=uuid4(),
            title="Test Task",
            description="A test task",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.PENDING
        )

    def test_task_repository_creation(self, task_repo):
        """测试任务仓库创建"""
        assert task_repo is not None
        assert hasattr(task_repo, 'create')
        assert hasattr(task_repo, 'find_by_id')
        assert hasattr(task_repo, 'find_all')
        assert hasattr(task_repo, 'update')
        assert hasattr(task_repo, 'delete')
        assert hasattr(task_repo, 'count')

    def test_create_task(self, task_repo, sample_task):
        """测试创建任务"""
        # 创建任务
        created_task = task_repo.create(sample_task)
        assert created_task is not None
        assert created_task.id == sample_task.id

    def test_find_by_id(self, task_repo, sample_task):
        """测试通过ID查找任务"""
        # 创建任务
        task_repo.create(sample_task)

        # 查找任务
        found_task = task_repo.find_by_id(sample_task.id)
        assert found_task is not None
        assert found_task.id == sample_task.id

    def test_find_all_tasks(self, task_repo, sample_task):
        """测试查找所有任务"""
        # 创建任务
        task_repo.create(sample_task)

        # 查找所有任务
        tasks = task_repo.find_all()
        assert len(tasks) >= 1
        assert any(t.id == sample_task.id for t in tasks)

    def test_update_task(self, task_repo, sample_task):
        """测试更新任务"""
        # 创建任务
        task_repo.create(sample_task)

        # 更新任务
        sample_task.title = "Updated Title"
        updated_task = task_repo.update(sample_task)
        assert updated_task is not None
        assert updated_task.title == "Updated Title"

    def test_delete_task(self, task_repo, sample_task):
        """测试删除任务"""
        # 创建任务
        task_repo.create(sample_task)

        # 删除任务
        deleted = task_repo.delete(sample_task.id)
        assert deleted is True

        # 验证已删除
        found_task = task_repo.find_by_id(sample_task.id)
        assert found_task is None

    def test_count_tasks(self, task_repo, sample_task):
        """测试任务计数"""
        initial_count = task_repo.count()

        # 创建任务
        task_repo.create(sample_task)

        # 检查计数增加
        new_count = task_repo.count()
        assert new_count >= initial_count + 1

    def test_task_repository_with_filters(self, task_repo):
        """测试任务仓库过滤功能"""
        # 这个测试可以根据实际的过滤功能扩展
        # 目前只是确保方法存在
        assert hasattr(task_repo, 'find_all')
        assert hasattr(task_repo, 'count')