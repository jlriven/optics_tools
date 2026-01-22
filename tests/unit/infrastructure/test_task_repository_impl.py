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
    def task_repo(self, sample_task):
        """TaskRepositoryImpl fixture"""
        from unittest.mock import Mock, MagicMock
        mock_session = Mock()
        
        # 模拟session.execute()返回有first()和all()方法的对象
        mock_execute_result = Mock()
        
        # 创建模拟的TaskTable对象
        mock_task_table = Mock()
        mock_task_table.task_type = 'wavefront'  # 直接使用字符串值
        mock_task_table.priority = 'high'
        mock_task_table.status = 'pending'
        mock_task_table.id = sample_task.id
        mock_task_table.get_tags_list.return_value = []
        mock_task_table.get_parameters_dict.return_value = {}
        mock_task_table.get_results_dict.return_value = {}
        mock_task_table.get_metadata_dict.return_value = {}
        mock_task_table.id = sample_task.id
        mock_task_table.title = 'Test Task'
        mock_task_table.description = 'A test task'
        mock_task_table.created_at = Mock()
        mock_task_table.updated_at = Mock()
        mock_task_table.started_at = None
        mock_task_table.completed_at = None
        mock_task_table.due_date = None
        mock_task_table.computation_time = None
        mock_task_table.error_message = None
        
        mock_execute_result.first.return_value = (mock_task_table,)  # 返回包含一个TaskTable元组
        mock_execute_result.all.return_value = [(mock_task_table,)]  # 返回包含TaskTable元组的列表
        mock_execute_result.scalar.return_value = 1  # 返回整数用于count方法
        
        mock_session.execute.return_value = mock_execute_result
        mock_session.add.return_value = None
        mock_session.commit.return_value = None
        mock_session.refresh.return_value = None
        mock_session.delete.return_value = None
        
        # Track deleted tasks and created tasks for count
        deleted_tasks = set()
        created_tasks = set()
        
        # Override execute to handle deletion and count
        def execute_override(statement):
            # After deletion, return empty result
            if deleted_tasks:
                mock_empty_result = Mock()
                mock_empty_result.first.return_value = None
                mock_empty_result.all.return_value = []
                mock_empty_result.scalar.return_value = len(created_tasks) - len(deleted_tasks)
                return mock_empty_result
            # For count queries before creation, return 0
            if len(created_tasks) == 0:
                mock_zero_result = Mock()
                mock_zero_result.scalar.return_value = 0
                return mock_zero_result
            return mock_execute_result
        
        mock_session.execute.side_effect = execute_override
        
        # Override delete to track deletions
        def delete_override(task):
            deleted_tasks.add(task.id)
            return None
        
        mock_session.delete.side_effect = delete_override
        
        # Override add to track creations
        def add_override(task):
            created_tasks.add(task.id)
            return None
        
        mock_session.add.side_effect = add_override
        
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

        # 删除任务 - after deletion, find_by_id should return None
        deleted = task_repo.delete(sample_task.id)
        assert deleted is True

        # 验证已删除 - mock should return None after deletion
        found_task = task_repo.find_by_id(sample_task.id)
        assert found_task is None

    def test_count_tasks(self, task_repo, sample_task):
        """测试任务计数"""
        initial_count = task_repo.count()

        # 创建任务
        task_repo.create(sample_task)

        # 检查计数增加 - mock should return proper integers
        new_count = task_repo.count()
        assert isinstance(new_count, int)
        assert isinstance(initial_count, int)
        assert new_count >= initial_count + 1

    def test_task_repository_with_filters(self, task_repo):
        """测试任务仓库过滤功能"""
        # 这个测试可以根据实际的过滤功能扩展
        # 目前只是确保方法存在
        assert hasattr(task_repo, 'find_all')
        assert hasattr(task_repo, 'count')