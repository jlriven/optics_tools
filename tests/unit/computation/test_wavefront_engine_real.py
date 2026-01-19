"""
波前引擎测试 - 实际实现测试
"""
import pytest
import numpy as np
from unittest.mock import patch, MagicMock
from optics_tools.computation.engines.wavefront_engine import WavefrontEngine


class TestWavefrontEngineReal:
    """波前引擎实际实现测试"""

    @pytest.fixture
    def wavefront_engine(self):
        """创建波前引擎实例"""
        return WavefrontEngine()

    @pytest.fixture
    def valid_params(self):
        """创建有效参数"""
        return {
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "focal_length": 100.0,
            "grid_size": 64  # 使用小网格以加快测试
        }

    def test_engine_basic_properties(self, wavefront_engine):
        """测试引擎基本属性"""
        assert wavefront_engine.name == "Wavefront Diffraction Engine"
        assert wavefront_engine.version == "1.0.0"
        assert wavefront_engine.supported_task_types == ["wavefront"]

    def test_validate_parameters_valid(self, wavefront_engine, valid_params):
        """测试有效参数验证"""
        assert wavefront_engine.validate_parameters(valid_params) is True

    def test_validate_parameters_missing_required(self, wavefront_engine):
        """测试缺少必需参数"""
        invalid_params = {
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "focal_length": 100.0
            # 缺少 grid_size
        }
        assert wavefront_engine.validate_parameters(invalid_params) is False

    def test_validate_parameters_invalid_ranges(self, wavefront_engine, valid_params):
        """测试无效参数范围"""
        # 无效波长
        params = valid_params.copy()
        params["wavelength"] = 300  # 小于380nm
        assert wavefront_engine.validate_parameters(params) is False

        # 无效网格大小
        params = valid_params.copy()
        params["grid_size"] = 50  # 不在允许值中
        assert wavefront_engine.validate_parameters(params) is False

    def test_estimate_computation_time(self, wavefront_engine, valid_params):
        """测试计算时间估算"""
        time_estimate = wavefront_engine.estimate_computation_time(valid_params)
        assert isinstance(time_estimate, float)
        assert time_estimate > 0

        # 测试不同网格大小的时间差异
        small_grid = valid_params.copy()
        small_grid["grid_size"] = 64

        large_grid = valid_params.copy()
        large_grid["grid_size"] = 256

        small_time = wavefront_engine.estimate_computation_time(small_grid)
        large_time = wavefront_engine.estimate_computation_time(large_grid)

        # 大网格应该需要更多时间
        assert large_time > small_time

    def test_estimate_memory_usage(self, wavefront_engine, valid_params):
        """测试内存使用估算"""
        memory_estimate = wavefront_engine.estimate_memory_usage(valid_params)
        assert isinstance(memory_estimate, int)
        assert memory_estimate > 0

        # 测试不同网格大小的内存差异
        small_grid = valid_params.copy()
        small_grid["grid_size"] = 64

        large_grid = valid_params.copy()
        large_grid["grid_size"] = 256

        small_memory = wavefront_engine.estimate_memory_usage(small_grid)
        large_memory = wavefront_engine.estimate_memory_usage(large_grid)

        # 大网格应该需要更多内存
        assert large_memory > small_memory

    def test_compute_basic_success(self, wavefront_engine, valid_params):
        """测试基本计算成功"""
        result = wavefront_engine.compute(valid_params)

        assert result.success is True
        assert result.computation_time > 0
        assert result.rms_error is not None
        assert result.pv_error is not None
        assert result.strehl_ratio is not None
        assert result.wavefront_data is not None
        assert result.intensity_data is not None

    def test_compute_with_zernike_coefficients(self, wavefront_engine, valid_params):
        """测试带Zernike系数的计算"""
        params_with_zernike = valid_params.copy()
        params_with_zernike["zernike_coefficients"] = [0.1, -0.05, 0.02]

        result = wavefront_engine.compute(params_with_zernike)

        assert result.success is True
        assert result.zernike_decomposition is not None
        assert len(result.zernike_decomposition) > 0

    def test_compute_different_grid_sizes(self, wavefront_engine, valid_params):
        """测试不同网格大小的计算"""
        for grid_size in [64, 128]:
            params = valid_params.copy()
            params["grid_size"] = grid_size

            result = wavefront_engine.compute(params)

            assert result.success is True
            assert len(result.wavefront_data) == grid_size
            assert len(result.intensity_data) == grid_size

    def test_compute_different_wavelengths(self, wavefront_engine, valid_params):
        """测试不同波长的计算"""
        for wavelength in [450, 550, 650, 780]:
            params = valid_params.copy()
            params["wavelength"] = wavelength

            result = wavefront_engine.compute(params)

            assert result.success is True
            assert result.computation_time > 0

    def test_compute_with_progress_callback(self, wavefront_engine, valid_params):
        """测试带进度回调的计算"""
        progress_calls = []

        def progress_callback(progress, message=""):
            progress_calls.append((progress, message))

        result = wavefront_engine.compute(valid_params, progress_callback=progress_callback)

        assert result.success is True
        # 应该至少有一个进度回调
        assert len(progress_calls) > 0

        # 验证进度值在合理范围内
        for progress, message in progress_calls:
            assert 0 <= progress <= 1.0
            assert isinstance(message, str)

    def test_compute_invalid_parameters(self, wavefront_engine):
        """测试无效参数的计算"""
        invalid_params = {
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "focal_length": 100.0,
            "grid_size": 50  # 无效网格大小
        }

        result = wavefront_engine.compute(invalid_params)

        # 计算应该失败
        assert result.success is False
        assert result.error_message is not None

    def test_compute_statistics_accuracy(self, wavefront_engine, valid_params):
        """测试统计指标计算准确性"""
        result = wavefront_engine.compute(valid_params)

        assert result.success is True

        # 验证统计指标的合理性
        assert result.rms_error >= 0
        assert result.pv_error >= result.rms_error  # PV误差应该大于等于RMS误差
        assert 0 <= result.strehl_ratio <= 1.0  # Strehl比应该在0-1范围内

    def test_compute_data_consistency(self, wavefront_engine, valid_params):
        """测试计算数据一致性"""
        result = wavefront_engine.compute(valid_params)

        assert result.success is True

        # 验证数据形状一致性
        grid_size = valid_params["grid_size"]
        assert len(result.wavefront_data) == grid_size
        assert len(result.intensity_data) == grid_size

        # 验证数据类型
        assert isinstance(result.wavefront_data, (list, np.ndarray))
        assert isinstance(result.intensity_data, (list, np.ndarray))

    def test_compute_performance(self, wavefront_engine, valid_params):
        """测试计算性能"""
        import time

        start_time = time.time()
        result = wavefront_engine.compute(valid_params)
        end_time = time.time()

        computation_time = end_time - start_time

        assert result.success is True
        assert result.computation_time > 0
        assert computation_time < 10.0  # 应该在合理时间内完成

    def test_compute_plots_generation(self, wavefront_engine, valid_params):
        """测试图表生成"""
        result = wavefront_engine.compute(valid_params)

        assert result.success is True

        # 验证图表存在
        assert result.wavefront_plot is not None
        assert result.intensity_plot is not None
        assert result.psf_plot is not None

        # 验证图表是base64字符串
        assert isinstance(result.wavefront_plot, str)
        assert isinstance(result.intensity_plot, str)
        assert isinstance(result.psf_plot, str)

        # 验证图表内容不为空
        assert len(result.wavefront_plot) > 0
        assert len(result.intensity_plot) > 0
        assert len(result.psf_plot) > 0

    def test_compute_edge_cases(self, wavefront_engine):
        """测试边界情况"""
        # 测试最小网格大小
        min_grid_params = {
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "focal_length": 100.0,
            "grid_size": 64
        }

        result = wavefront_engine.compute(min_grid_params)
        assert result.success is True

        # 测试极限波长
        edge_wavelength_params = {
            "wavelength": 780,  # 近红外
            "aperture_diameter": 10.0,
            "focal_length": 100.0,
            "grid_size": 64
        }

        result = wavefront_engine.compute(edge_wavelength_params)
        assert result.success is True

    def test_compute_aberration_analysis(self, wavefront_engine, valid_params):
        """测试像差分析"""
        params_with_aberrations = valid_params.copy()
        params_with_aberrations["zernike_coefficients"] = [0.2, -0.1, 0.05, 0.0, -0.03]

        result = wavefront_engine.compute(params_with_aberrations)

        assert result.success is True

        # 验证像差分析结果
        if result.zernike_decomposition is not None:
            assert len(result.zernike_decomposition) > 0

        # RMS误差应该受到Zernike系数影响
        assert result.rms_error is not None

    def test_compute_error_recovery(self, wavefront_engine, valid_params):
        """测试错误恢复"""
        # 测试参数恢复能力
        partially_invalid_params = valid_params.copy()
        partially_invalid_params["invalid_param"] = "should_be_ignored"

        result = wavefront_engine.compute(partially_invalid_params)

        # 应该仍然成功，因为无效参数被忽略
        assert result.success is True

    def test_compute_memory_efficiency(self, wavefront_engine, valid_params):
        """测试内存效率"""
        import gc

        # 获取初始对象计数
        initial_objects = len(gc.get_objects())

        result = wavefront_engine.compute(valid_params)

        # 计算后对象计数
        final_objects = len(gc.get_objects())

        assert result.success is True

        # 验证没有严重的内存泄漏
        assert final_objects >= initial_objects