"""
ResultType实体测试
"""
import pytest
from optics_tools.domain.entities.result_type import ResultType


class TestResultType:
    """ResultType实体测试类"""

    def test_result_type_values(self):
        """测试ResultType枚举值"""
        assert ResultType.WAVEFRONT_FIELD.value == "wavefront_field"
        assert ResultType.INTENSITY_FIELD.value == "intensity_field"
        assert ResultType.PHASE_FIELD.value == "phase_field"
        assert ResultType.STATISTICS.value == "statistics"
        assert ResultType.VISUALIZATION.value == "visualization"
        assert ResultType.RAW_DATA.value == "raw_data"

    def test_result_type_display_names(self):
        """测试ResultType显示名称"""
        assert ResultType.WAVEFRONT_FIELD.get_display_name() == "波前场"
        assert ResultType.INTENSITY_FIELD.get_display_name() == "强度场"
        assert ResultType.PHASE_FIELD.get_display_name() == "相位场"
        assert ResultType.STATISTICS.get_display_name() == "统计信息"
        assert ResultType.VISUALIZATION.get_display_name() == "可视化数据"
        assert ResultType.RAW_DATA.get_display_name() == "原始数据"

    def test_result_type_iteration(self):
        """测试ResultType枚举迭代"""
        result_types = list(ResultType)
        assert len(result_types) == 6
        assert ResultType.WAVEFRONT_FIELD in result_types
        assert ResultType.INTENSITY_FIELD in result_types
        assert ResultType.PHASE_FIELD in result_types
        assert ResultType.STATISTICS in result_types
        assert ResultType.VISUALIZATION in result_types
        assert ResultType.RAW_DATA in result_types

    def test_result_type_comparison(self):
        """测试ResultType比较"""
        assert ResultType.STATISTICS == ResultType.STATISTICS
        assert ResultType.STATISTICS != ResultType.WAVEFRONT_FIELD

    def test_result_type_from_string(self):
        """测试从字符串创建ResultType"""
        assert ResultType("wavefront_field") == ResultType.WAVEFRONT_FIELD
        assert ResultType("intensity_field") == ResultType.INTENSITY_FIELD
        assert ResultType("phase_field") == ResultType.PHASE_FIELD
        assert ResultType("statistics") == ResultType.STATISTICS
        assert ResultType("visualization") == ResultType.VISUALIZATION
        assert ResultType("raw_data") == ResultType.RAW_DATA

    def test_result_type_from_string_invalid(self):
        """测试从无效字符串创建ResultType"""
        with pytest.raises(ValueError):
            ResultType("invalid_type")

    def test_result_type_properties(self):
        """测试ResultType属性"""
        stats_type = ResultType.STATISTICS
        assert stats_type.value == "statistics"
        assert stats_type.get_display_name() == "统计信息"

        wavefront_type = ResultType.WAVEFRONT_FIELD
        assert wavefront_type.value == "wavefront_field"
        assert wavefront_type.get_display_name() == "波前场"

    def test_result_type_hash(self):
        """测试ResultType哈希值"""
        stats_hash = hash(ResultType.STATISTICS)
        wavefront_hash = hash(ResultType.WAVEFRONT_FIELD)

        assert isinstance(stats_hash, int)
        assert isinstance(wavefront_hash, int)
        assert stats_hash != wavefront_hash

        # 相同类型应该有相同哈希
        stats_hash2 = hash(ResultType.STATISTICS)
        assert stats_hash == stats_hash2