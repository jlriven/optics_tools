"""
计算结果实体测试 - 简化版本
"""
import pytest
from datetime import datetime
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestComputationResult:
    """ComputationResult实体测试类"""

    def test_computation_result_creation_basic(self):
        """测试基本计算结果创建"""
        from uuid import uuid4

        task_id = uuid4()
        result = ComputationResult(
            id=uuid4(),
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5,
            metadata={"result": "test_data"}
        )

        assert result.task_id == task_id
        assert result.computation_time == 10.5
        assert result.result_type == ResultType.WAVEFRONT_FIELD
        assert result.metadata == {"result": "test_data"}
        assert result.id is not None
        assert isinstance(result.created_at, datetime)

    def test_computation_result_creation_with_metrics(self):
        """测试带度量的计算结果创建"""
        from uuid import uuid4

        result = ComputationResult(
            id=uuid4(),
            task_id=uuid4(),
            result_type=ResultType.STATISTICS,
            computation_time=5.0,
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.8
        )

        assert result.computation_time == 5.0
        assert result.result_type == ResultType.STATISTICS
        assert result.rms_error == 0.1
        assert result.pv_error == 0.5
        assert result.strehl_ratio == 0.8

    def test_computation_result_result_types(self):
        """测试结果类型枚举"""
        # 测试所有结果类型
        result_types = [ResultType.WAVEFRONT_FIELD, ResultType.INTENSITY_FIELD,
                       ResultType.PHASE_FIELD, ResultType.STATISTICS,
                       ResultType.VISUALIZATION, ResultType.RAW_DATA]

        for rt in result_types:
            assert isinstance(rt, ResultType)
            assert rt.value is not None

    def test_computation_result_visual_methods(self):
        """测试可视化相关方法"""
        assert ResultType.WAVEFRONT_FIELD.is_visual() is True
        assert ResultType.STATISTICS.is_visual() is False
        assert ResultType.STATISTICS.is_statistical() is True
        assert ResultType.WAVEFRONT_FIELD.is_statistical() is False