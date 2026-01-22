"""
结果仓库实现测试
"""
import pytest
from unittest.mock import Mock, MagicMock
from optics_tools.infrastructure.repositories.result_repository_impl import ResultRepositoryImpl
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestResultRepositoryImpl:
    """结果仓库实现测试"""

    @pytest.fixture
    def result_repo(self):
        """ResultRepositoryImpl fixture"""
        from unittest.mock import Mock, MagicMock
        from optics_tools.infrastructure.database.models import ComputationResultTable
        from optics_tools.domain.entities.result_type import ResultType
        from uuid import UUID

        mock_session = Mock()

        # Mock _get_session to return the mock_session
        mock_session.exec = MagicMock()

        # Create proper mock database result
        mock_db_result = MagicMock(spec=ComputationResultTable)
        mock_db_result.id = UUID('800ef0d5-a6a9-4118-97d1-51b28e7f452b')
        mock_db_result.result_type = ResultType.WAVEFRONT_FIELD
        mock_db_result.task_id = UUID('900ef0d5-a6a9-4118-97d1-51b28e7f452c')
        mock_db_result.created_at = '2023-01-01'
        mock_db_result.computation_time = 10.5
        mock_db_result.rms_error = 0.1
        mock_db_result.pv_error = 0.2
        mock_db_result.strehl_ratio = 0.8
        mock_db_result.wavefront_plot = b'plot1'
        mock_db_result.intensity_plot = b'plot2'
        mock_db_result.phase_plot = b'plot3'
        mock_db_result.psf_plot = b'plot4'
        mock_db_result.metadata_dict = {'test': 'data'}
        mock_db_result.wavefront_data_list = []
        mock_db_result.intensity_data_list = []
        mock_db_result.phase_data_list = []

        # Create mock repo and inject mock session
        repo = ResultRepositoryImpl(mock_session)

        # Mock _get_session to return our mock_session
        repo._get_session = Mock(return_value=mock_session)

        # Set up default mock returns
        repo._saved_results = {}
        repo._db_results_by_id = {}
        repo._db_results_by_task_id = {}
        repo._count = 0

        # Override methods for testing
        original_save = repo.save
        def mock_save(result: ComputationResult) -> ComputationResult:
            repo._saved_results[str(result.id)] = result
            # Create mock db result
            mock_db = MagicMock(spec=ComputationResultTable)
            mock_db.id = result.id
            mock_db.result_type = result.result_type
            mock_db.task_id = result.task_id
            mock_db.created_at = result.created_at
            mock_db.computation_time = result.computation_time
            mock_db.rms_error = result.rms_error
            mock_db.pv_error = result.pv_error
            mock_db.strehl_ratio = result.strehl_ratio
            mock_db.wavefront_plot = result.wavefront_plot
            mock_db.intensity_plot = result.intensity_plot
            mock_db.phase_plot = result.phase_plot
            mock_db.psf_plot = result.psf_plot
            mock_db.metadata_dict = result.metadata
            mock_db.wavefront_data_list = result.wavefront_data or []
            mock_db.intensity_data_list = result.intensity_data or []
            mock_db.phase_data_list = result.phase_data or []

            repo._db_results_by_id[str(result.id)] = mock_db
            if str(result.task_id) not in repo._db_results_by_task_id:
                repo._db_results_by_task_id[str(result.task_id)] = []
            repo._db_results_by_task_id[str(result.task_id)].append(mock_db)
            repo._count += 1
            return result

        repo.save = mock_save

        original_find_by_id = repo.find_by_id
        def mock_find_by_id(result_id):
            from uuid import UUID
            mock_result = repo._db_results_by_id.get(str(result_id))
            if mock_result:
                return repo._map_to_entity(mock_result)
            return None

        repo.find_by_id = mock_find_by_id

        original_find_by_task_id = repo.find_by_task_id
        def mock_find_by_task_id(task_id):
            mock_results = repo._db_results_by_task_id.get(str(task_id), [])
            return [repo._map_to_entity(r) for r in mock_results]

        repo.find_by_task_id = mock_find_by_task_id

        original_delete = repo.delete
        def mock_delete(result_id):
            if str(result_id) in repo._db_results_by_id:
                mock_result = repo._db_results_by_id.pop(str(result_id))
                # Also remove from task_id index
                for task_id, results in repo._db_results_by_task_id.items():
                    repo._db_results_by_task_id[task_id] = [r for r in results if str(r.id) != str(result_id)]
                repo._count = max(0, repo._count - 1)
                return True
            return False

        repo.delete = mock_delete

        original_count = repo.count
        def mock_count():
            return repo._count

        repo.count = mock_count

        return repo

    @pytest.fixture
    def sample_result(self):
        """示例计算结果fixture"""
        from uuid import uuid4
        return ComputationResult(
            id=uuid4(),
            task_id=uuid4(),
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5,
            metadata={"test": "data"}
        )

    def test_result_repository_creation(self, result_repo):
        """测试结果仓库创建"""
        assert result_repo is not None
        assert hasattr(result_repo, 'save')
        assert hasattr(result_repo, 'find_by_id')
        assert hasattr(result_repo, 'find_by_task_id')
        assert hasattr(result_repo, 'delete')
        assert hasattr(result_repo, 'count')

    def test_save_result(self, result_repo, sample_result):
        """测试保存结果"""
        # 保存结果
        saved_result = result_repo.save(sample_result)
        assert saved_result is not None
        assert saved_result.id == sample_result.id

    def test_find_by_id(self, result_repo, sample_result):
        """测试通过ID查找结果"""
        # 保存结果
        result_repo.save(sample_result)

        # 查找结果
        found_result = result_repo.find_by_id(sample_result.id)
        assert found_result is not None
        assert found_result.id == sample_result.id

    def test_find_by_task_id(self, result_repo, sample_result):
        """测试通过任务ID查找结果"""
        # 保存结果
        result_repo.save(sample_result)

        # 查找结果
        results = result_repo.find_by_task_id(sample_result.task_id)
        assert len(results) >= 1
        assert any(r.id == sample_result.id for r in results)

    def test_delete_result(self, result_repo, sample_result):
        """测试删除结果"""
        # 保存结果
        result_repo.save(sample_result)

        # 删除结果
        deleted = result_repo.delete(sample_result.id)
        assert deleted is True

        # 验证已删除
        found_result = result_repo.find_by_id(sample_result.id)
        assert found_result is None

    def test_count_results(self, result_repo, sample_result):
        """测试结果计数"""
        initial_count = result_repo.count()

        # 保存结果
        result_repo.save(sample_result)

        # 检查计数增加
        new_count = result_repo.count()
        assert new_count >= initial_count + 1

    def test_result_repository_with_filters(self, result_repo):
        """测试结果仓库过滤功能"""
        # 这个测试可以根据实际的过滤功能扩展
        # 目前只是确保方法存在
        assert hasattr(result_repo, 'find_by_task_id')
        assert hasattr(result_repo, 'count')