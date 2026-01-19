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
        
        # Create mock session that returns proper mock objects
        mock_session = Mock()
        mock_db_result = MagicMock(spec=ComputationResultTable)
        mock_db_result.id = UUID('800ef0d5-a6a9-4118-97d1-51b28e7f452b')
        mock_db_result.result_type = Mock()
        mock_db_result.result_type.value = 'wavefront_field'
        mock_db_result.task_id = 'test-task-id'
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
        
        return ResultRepositoryImpl(mock_session)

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