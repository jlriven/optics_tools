"""
TaskType实体测试
"""
import pytest
from optics_tools.domain.entities.task_type import TaskType


class TestTaskType:
    """TaskType实体测试类"""

    def test_task_type_values(self):
        """测试TaskType枚举值"""
        assert TaskType.GENERAL.value == "general"
        assert TaskType.SCIENTIFIC.value == "scientific"
        assert TaskType.WAVEFRONT.value == "wavefront"
        assert TaskType.RAY_TRACING.value == "ray_tracing"
        assert TaskType.FFT_ANALYSIS.value == "fft_analysis"
        assert TaskType.PSF.value == "psf"
        assert TaskType.MTF.value == "mtf"

    def test_task_type_display_names(self):
        """测试TaskType显示名称"""
        assert TaskType.GENERAL.get_display_name() == "普通任务"
        assert TaskType.SCIENTIFIC.get_display_name() == "科学计算"
        assert TaskType.WAVEFRONT.get_display_name() == "波前衍射"
        assert TaskType.RAY_TRACING.get_display_name() == "光线追踪"
        assert TaskType.FFT_ANALYSIS.get_display_name() == "FFT分析"
        assert TaskType.PSF.get_display_name() == "点扩散函数"
        assert TaskType.MTF.get_display_name() == "调制传递函数"

    def test_task_type_iteration(self):
        """测试TaskType枚举迭代"""
        task_types = list(TaskType)
        assert len(task_types) == 7
        assert TaskType.GENERAL in task_types
        assert TaskType.SCIENTIFIC in task_types
        assert TaskType.WAVEFRONT in task_types
        assert TaskType.RAY_TRACING in task_types
        assert TaskType.FFT_ANALYSIS in task_types
        assert TaskType.PSF in task_types
        assert TaskType.MTF in task_types

    def test_task_type_comparison(self):
        """测试TaskType比较"""
        assert TaskType.GENERAL != TaskType.WAVEFRONT
        assert TaskType.WAVEFRONT != TaskType.RAY_TRACING
        assert TaskType.RAY_TRACING != TaskType.FFT_ANALYSIS

    def test_task_type_from_string(self):
        """测试从字符串创建TaskType"""
        assert TaskType("general") == TaskType.GENERAL
        assert TaskType("scientific") == TaskType.SCIENTIFIC
        assert TaskType("wavefront") == TaskType.WAVEFRONT
        assert TaskType("ray_tracing") == TaskType.RAY_TRACING
        assert TaskType("fft_analysis") == TaskType.FFT_ANALYSIS
        assert TaskType("psf") == TaskType.PSF
        assert TaskType("mtf") == TaskType.MTF

    def test_task_type_from_string_invalid(self):
        """测试从无效字符串创建TaskType"""
        with pytest.raises(ValueError):
            TaskType("invalid_type")

    def test_task_type_properties(self):
        """测试TaskType属性"""
        general = TaskType.GENERAL
        assert general.value == "general"
        assert general.get_display_name() == "普通任务"

        wavefront = TaskType.WAVEFRONT
        assert wavefront.value == "wavefront"
        assert wavefront.get_display_name() == "波前衍射"

        ray_tracing = TaskType.RAY_TRACING
        assert ray_tracing.value == "ray_tracing"
        assert ray_tracing.get_display_name() == "光线追踪"

        fft_analysis = TaskType.FFT_ANALYSIS
        assert fft_analysis.value == "fft_analysis"
        assert fft_analysis.get_display_name() == "FFT分析"

        scientific = TaskType.SCIENTIFIC
        assert scientific.value == "scientific"
        assert scientific.get_display_name() == "科学计算"

        psf = TaskType.PSF
        assert psf.value == "psf"
        assert psf.get_display_name() == "点扩散函数"

        mtf = TaskType.MTF
        assert mtf.value == "mtf"
        assert mtf.get_display_name() == "调制传递函数"

    def test_task_type_hash(self):
        """测试TaskType哈希值"""
        general_hash = hash(TaskType.GENERAL)
        wavefront_hash = hash(TaskType.WAVEFRONT)
        
        assert isinstance(general_hash, int)
        assert isinstance(wavefront_hash, int)
        assert general_hash != wavefront_hash

        # 相同类型应该有相同哈希
        general_hash2 = hash(TaskType.GENERAL)
        assert general_hash == general_hash2

    def test_task_type_filtering(self):
        """测试TaskType过滤功能"""
        # 获取所有计算相关的任务类型
        computation_types = [t for t in TaskType if t.is_computational()]

        assert TaskType.WAVEFRONT in computation_types
        assert TaskType.FFT_ANALYSIS in computation_types
        assert TaskType.SCIENTIFIC in computation_types
        assert TaskType.RAY_TRACING in computation_types
        assert TaskType.PSF in computation_types
        assert TaskType.MTF in computation_types
        assert TaskType.GENERAL not in computation_types

        # 获取所有光学相关的任务类型
        optical_types = [t for t in TaskType if "波前" in t.get_display_name() or 
                                         "光线" in t.get_display_name()]
        
        assert TaskType.WAVEFRONT in optical_types
        assert TaskType.RAY_TRACING in optical_types
        assert TaskType.GENERAL not in optical_types

    def test_task_type_in_computation_context(self):
        """测试TaskType在计算上下文中的使用"""
        computation_types = {
            TaskType.WAVEFRONT: "波前衍射",
            TaskType.FFT_ANALYSIS: "FFT分析",
            TaskType.SCIENTIFIC: "科学计算",
            TaskType.RAY_TRACING: "光线追踪",
            TaskType.PSF: "点扩散函数",
            TaskType.MTF: "调制传递函数"
        }

        for task_type, description in computation_types.items():
            assert isinstance(task_type, TaskType)
            assert task_type.get_display_name() in description or description in task_type.get_display_name()

    def test_task_type_edge_cases(self):
        """测试边界情况"""
        # 测试相等性
        type1 = TaskType.WAVEFRONT
        type2 = TaskType("wavefront")
        assert type1 == type2

    def test_task_type_serialization(self):
        """测试TaskType序列化"""
        # 转换为字符串
        for task_type in TaskType:
            str_type = str(task_type)
            assert task_type.name in str_type  # TaskType.WAVEFRONT contains "WAVEFRONT"

        # 在JSON中使用
        import json
        type_json = json.dumps(TaskType.WAVEFRONT.value)
        assert '"wavefront"' in type_json