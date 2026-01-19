"""
波前计算模型测试
"""
import pytest
from pydantic import ValidationError
from optics_tools.computation.models.wavefront_params import WavefrontParameters
from optics_tools.computation.models.wavefront_result import WavefrontResult
import numpy as np


class TestWavefrontParameters:
    """波前参数模型测试类"""

    def test_valid_parameters_creation(self):
        """测试有效参数创建"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512,
            zernike_coefficients=[0.1, -0.05, 0.02]
        )

        assert params.wavelength == 632.8
        assert params.aperture_diameter == 10.0
        assert params.focal_length == 100.0
        assert params.grid_size == 512
        assert params.zernike_coefficients == [0.1, -0.05, 0.02]

    def test_default_values(self):
        """测试默认值"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        assert params.zernike_coefficients == []

    @pytest.mark.parametrize("wavelength", [400, 550, 700, 780])
    def test_valid_wavelength_range(self, wavelength):
        """测试有效波长范围"""
        params = WavefrontParameters(
            wavelength=wavelength,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )
        assert params.wavelength == wavelength

    @pytest.mark.parametrize("wavelength", [300, 1000, -100])
    def test_invalid_wavelength_range(self, wavelength):
        """测试无效波长范围"""
        with pytest.raises(ValidationError):
            WavefrontParameters(
                wavelength=wavelength,
                aperture_diameter=10.0,
                focal_length=100.0,
                grid_size=512
            )

    @pytest.mark.parametrize("aperture", [1.0, 5.0, 10.0, 20.0, 50.0])
    def test_valid_aperture_diameter(self, aperture):
        """测试有效孔径直径"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=aperture,
            focal_length=100.0,
            grid_size=512
        )
        assert params.aperture_diameter == aperture

    @pytest.mark.parametrize("aperture", [0, -1, -10])
    def test_invalid_aperture_diameter(self, aperture):
        """测试无效孔径直径"""
        with pytest.raises(ValidationError):
            WavefrontParameters(
                wavelength=632.8,
                aperture_diameter=aperture,
                focal_length=100.0,
                grid_size=512
            )

    @pytest.mark.parametrize("focal_length", [10.0, 50.0, 100.0, 500.0])
    def test_valid_focal_length(self, focal_length):
        """测试有效焦距"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=focal_length,
            grid_size=512
        )
        assert params.focal_length == focal_length

    @pytest.mark.parametrize("focal_length", [0, -1, -100])
    def test_invalid_focal_length(self, focal_length):
        """测试无效焦距"""
        with pytest.raises(ValidationError):
            WavefrontParameters(
                wavelength=632.8,
                aperture_diameter=10.0,
                focal_length=focal_length,
                grid_size=512
            )

    @pytest.mark.parametrize("grid_size", [64, 128, 256, 512, 1024, 2048])
    def test_valid_grid_size(self, grid_size):
        """测试有效网格大小"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=grid_size
        )
        assert params.grid_size == grid_size

    @pytest.mark.parametrize("grid_size", [1, 32, 100, 3000])
    def test_invalid_grid_size(self, grid_size):
        """测试无效网格大小"""
        with pytest.raises(ValidationError):
            WavefrontParameters(
                wavelength=632.8,
                aperture_diameter=10.0,
                focal_length=100.0,
                grid_size=grid_size
            )

    def test_zernike_coefficients_types(self):
        """测试Zernike系数类型"""
        # 有效系数列表
        coeffs = [0.1, -0.05, 0.02, 0.0, -0.1]
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512,
            zernike_coefficients=coeffs
        )
        assert params.zernike_coefficients == coeffs

    def test_zernike_coefficients_invalid_type(self):
        """测试Zernike系数无效类型"""
        with pytest.raises(ValidationError):
            WavefrontParameters(
                wavelength=632.8,
                aperture_diameter=10.0,
                focal_length=100.0,
                grid_size=512,
                zernike_coefficients="invalid"
            )

    def test_parameter_dict_conversion(self):
        """测试参数字典转换"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512,
            zernike_coefficients=[0.1, -0.05]
        )

        params_dict = params.dict()
        assert isinstance(params_dict, dict)
        assert params_dict["wavelength"] == 632.8
        assert params_dict["aperture_diameter"] == 10.0
        assert params_dict["focal_length"] == 100.0
        assert params_dict["grid_size"] == 512
        assert params_dict["zernike_coefficients"] == [0.1, -0.05]

    def test_parameter_json_conversion(self):
        """测试参数JSON转换"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        params_json = params.json()
        assert isinstance(params_json, str)
        assert "632.8" in params_json
        assert "10.0" in params_json

    def test_parameter_copy(self):
        """测试参数复制"""
        params1 = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        params2 = params1.copy()
        assert params1 == params2
        assert params1 is not params2

    def test_parameter_equality(self):
        """测试参数相等性"""
        params1 = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        params2 = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        params3 = WavefrontParameters(
            wavelength=550.0,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        assert params1 == params2
        assert params1 != params3

    def test_parameter_hash(self):
        """测试参数哈希"""
        params = WavefrontParameters(
            wavelength=632.8,
            aperture_diameter=10.0,
            focal_length=100.0,
            grid_size=512
        )

        # Pydantic模型默认不可哈希，测试序列化能力即可
        params_str = str(params)
        assert len(params_str) > 0
        assert "632.8" in params_str


class TestWavefrontResult:
    """波前结果模型测试类"""

    def test_result_creation_success(self):
        """测试成功结果创建"""
        wavefront_data = np.random.rand(512, 512).astype(np.complex128)
        intensity_data = np.random.rand(512, 512)

        result = WavefrontResult(
            success=True,
            wavefront_data=wavefront_data,
            intensity_data=intensity_data,
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.85,
            computation_time=2.5,
            wavefront_plot="base64_plot_data",
            intensity_plot="base64_intensity_data",
            psf_plot="base64_psf_data"
        )

        assert result.success is True
        assert result.rms_error == 0.1
        assert result.pv_error == 0.5
        assert result.strehl_ratio == 0.85
        assert result.computation_time == 2.5

    def test_result_creation_failure(self):
        """测试失败结果创建"""
        result = WavefrontResult(
            success=False,
            error_message="计算失败",
            computation_time=1.0
        )

        assert result.success is False
        assert result.error_message == "计算失败"
        assert result.computation_time == 1.0
        assert result.wavefront_data is None
        assert result.intensity_data is None

    def test_result_with_zernike_decomposition(self):
        """测试带Zernike分解的结果"""
        zernike_decomp = [0.1, -0.05, 0.02, 0.0, 0.0]

        result = WavefrontResult(
            success=True,
            wavefront_data=np.random.rand(256, 256),
            intensity_data=np.random.rand(256, 256),
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.85,
            computation_time=2.0,
            zernike_decomposition=zernike_decomp
        )

        assert result.zernike_decomposition == zernike_decomp

    def test_result_data_validation(self):
        """测试结果数据验证"""
        # 测试无效数据类型
        with pytest.raises(ValidationError):
            WavefrontResult(
                success="not_boolean",
                computation_time=1.0
            )

        # 测试无效数值类型
        with pytest.raises(ValidationError):
            WavefrontResult(
                success=True,
                rms_error="not_number",
                computation_time=1.0
            )

    def test_result_statistics_ranges(self):
        """测试统计数据范围"""
        result = WavefrontResult(
            success=True,
            wavefront_data=np.random.rand(128, 128),
            intensity_data=np.random.rand(128, 128),
            rms_error=0.0,
            pv_error=0.0,
            strehl_ratio=0.5,
            computation_time=1.0
        )

        assert result.rms_error >= 0
        assert result.pv_error >= 0
        assert 0 <= result.strehl_ratio <= 1

    def test_result_plot_data(self):
        """测试图表数据"""
        result = WavefrontResult(
            success=True,
            wavefront_data=np.random.rand(64, 64),
            intensity_data=np.random.rand(64, 64),
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.85,
            computation_time=1.0,
            wavefront_plot="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
            intensity_plot="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
            psf_plot="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
        )

        assert isinstance(result.wavefront_plot, str)
        assert isinstance(result.intensity_plot, str)
        assert isinstance(result.psf_plot, str)
        assert len(result.wavefront_plot) > 0

    def test_result_serialization(self):
        """测试结果序列化"""
        result = WavefrontResult(
            success=True,
            wavefront_data=np.random.rand(32, 32),
            intensity_data=np.random.rand(32, 32),
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.85,
            computation_time=1.5
        )

        # 测试JSON序列化
        json_str = result.json()
        assert isinstance(json_str, str)

        # 测试字典转换
        result_dict = result.dict()
        assert isinstance(result_dict, dict)
        assert result_dict["success"] is True
        assert result_dict["rms_error"] == 0.1

    def test_result_with_metadata(self):
        """测试带元数据的结果"""
        metadata = {
            "algorithm": "FFT",
            "version": "1.0.0",
            "parameters": {
                "wavelength": 632.8,
                "grid_size": 512
            }
        }

        result = WavefrontResult(
            success=True,
            wavefront_data=np.random.rand(64, 64),
            intensity_data=np.random.rand(64, 64),
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.85,
            computation_time=2.0,
            metadata=metadata
        )

        assert result.metadata == metadata
        assert result.metadata["algorithm"] == "FFT"

    def test_result_performance_metrics(self):
        """测试性能指标"""
        result = WavefrontResult(
            success=True,
            wavefront_data=np.random.rand(128, 128),
            intensity_data=np.random.rand(128, 128),
            rms_error=0.05,
            pv_error=0.2,
            strehl_ratio=0.95,
            computation_time=0.8
        )

        # 高性能指标验证
        assert result.strehl_ratio > 0.9  # 高Strehl比
        assert result.rms_error < 0.1    # 低RMS误差
        assert result.computation_time < 1.0  # 快速计算

    def test_result_error_handling(self):
        """测试错误处理"""
        # 测试各种错误情况下的结果
        error_cases = [
            ("数值错误", "Invalid numerical computation"),
            ("内存不足", "Out of memory"),
            ("收敛失败", "Convergence failed"),
            ("参数无效", "Invalid parameters")
        ]

        for error_type, error_message in error_cases:
            result = WavefrontResult(
                success=False,
                error_message=error_message,
                computation_time=1.0
            )

            assert result.success is False
            assert result.error_message == error_message
            assert result.computation_time == 1.0

    def test_result_data_shapes(self):
        """测试数据形状验证"""
        # 测试不同网格大小的数据
        for size in [64, 128, 256]:
            wavefront_data = np.random.rand(size, size).astype(np.complex128)
            intensity_data = np.random.rand(size, size)

            result = WavefrontResult(
                success=True,
                wavefront_data=wavefront_data,
                intensity_data=intensity_data,
                rms_error=0.1,
                pv_error=0.5,
                strehl_ratio=0.85,
                computation_time=1.0
            )

            # 检查数据是否被正确存储（可能是列表或数组）
            assert len(result.wavefront_data) == size
            assert len(result.intensity_data) == size