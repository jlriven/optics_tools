"""
波前衍射计算引擎
"""
import numpy as np
from typing import Dict, Any, Optional, List, TYPE_CHECKING
import time
import matplotlib.pyplot as plt
import io
import base64

from ..engines.base_engine import ComputationEngine
from ..domain.entities.task_type import TaskType
from computation.models.wavefront_params import WavefrontParameters
from computation.models.wavefront_result import WavefrontResult

if TYPE_CHECKING:
    from domain.extensions.computation_interface import ComputationResult


class WavefrontEngine(ComputationEngine):
    """波前衍射计算引擎"""
    
    @property
    def name(self) -> str:
        return "Wavefront Diffraction Engine"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def supported_task_types(self) -> List[TaskType]:
        return [TaskType.WAVEFRONT]
    
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """验证波前计算参数"""
        try:
            # 基本参数验证
            if 'wavelength' not in parameters:
                return False
            if 'aperture_diameter' not in parameters:
                return False
            if 'focal_length' not in parameters:
                return False
            if 'grid_size' not in parameters:
                return False
            
            # 参数范围验证
            wavelength = parameters['wavelength']
            if wavelength < 380 or wavelength > 780:
                return False
            
            aperture = parameters['aperture_diameter']
            if aperture <= 0:
                return False
            
            focal_length = parameters['focal_length']
            if focal_length <= 0:
                return False
            
            grid_size = parameters['grid_size']
            if grid_size not in [64, 128, 256, 512, 1024, 2048]:
                return False
            
            return True
            
        except (TypeError, ValueError):
            return False
    
    def estimate_computation_time(self, parameters: Dict[str, Any]) -> float:
        """估算计算时间（秒）"""
        grid_size = parameters.get('grid_size', 512)
        # 基于网格大小的简单估算
        return (grid_size / 512) ** 2 * 10.0  # 基准10秒
    
    def estimate_memory_usage(self, parameters: Dict[str, Any]) -> int:
        """估算内存使用量（MB）"""
        grid_size = parameters.get('grid_size', 512)
        # 估算：复数数组大小 * 8字节 + 缓冲区
        return int((grid_size ** 2 * 16) / (1024 ** 2)) + 100
    
    def compute(
        self, 
        parameters: Dict[str, Any], 
        progress_callback: Optional[callable] = None
    ) -> 'ComputationResult':
        """执行波前衍射计算"""
        start_time = time.time()
        
        try:
            # 创建参数对象
            wavefront_params = WavefrontParameters(**parameters)
            
            # 报告进度
            if progress_callback:
                progress_callback(0.1, "初始化网格...")
            
            # 初始化计算网格
            grid_size = wavefront_params.grid_size
            x = np.linspace(-wavefront_params.aperture_diameter/2, 
                           wavefront_params.aperture_diameter/2, grid_size)
            y = np.linspace(-wavefront_params.aperture_diameter/2, 
                           wavefront_params.aperture_diameter/2, grid_size)
            X, Y = np.meshgrid(x, y)
            
            # 计算孔径函数
            if progress_callback:
                progress_callback(0.2, "计算孔径函数...")
            
            R = np.sqrt(X**2 + Y**2)
            aperture = np.zeros_like(R)
            aperture[R <= wavefront_params.aperture_diameter/2] = 1.0
            
            # 添加波前像差（如果有Zernike系数）
            if wavefront_params.zernike_coefficients:
                if progress_callback:
                    progress_callback(0.4, "计算波前像差...")
                
                wavefront = self._compute_zernike_aberrations(
                    X, Y, wavefront_params
                )
            else:
                wavefront = np.zeros_like(X)
            
            # 计算衍射传播
            if progress_callback:
                progress_callback(0.6, "计算衍射传播...")
            
            # 简化的衍射计算
            wavelength_m = wavefront_params.wavelength * 1e-9  # 转换为米
            k = 2 * np.pi / wavelength_m
            
            # 入射场
            incident_field = aperture * np.exp(1j * k * wavefront)
            
            # 傅里叶变换计算远场
            if progress_callback:
                progress_callback(0.8, "计算远场分布...")
            
            fft_field = np.fft.fftshift(np.fft.fft2(incident_field))
            intensity = np.abs(fft_field) ** 2
            phase = np.angle(fft_field)
            
            # 计算统计指标
            if progress_callback:
                progress_callback(0.9, "计算统计指标...")
            
            rms_error, pv_error, strehl_ratio = self._compute_statistics(
                intensity, wavefront_params
            )
            
            # 生成可视化图表
            if progress_callback:
                progress_callback(0.95, "生成可视化图表...")
            
            wavefront_plot = self._generate_wavefront_plot(X, Y, wavefront)
            intensity_plot = self._generate_intensity_plot(x, y, intensity)
            psf_plot = self._generate_psf_plot(intensity)
            
            computation_time = time.time() - start_time
            
            # 创建结果对象
            result = WavefrontResult(
                task_id=None,  # 将在服务层设置
                computation_time=computation_time,
                success=True,
                rms_error=rms_error,
                pv_error=pv_error,
                strehl_ratio=strehl_ratio,
                wavefront_plot=wavefront_plot,
                intensity_plot=intensity_plot,
                psf_plot=psf_plot,
                wavefront_data=wavefront.tolist(),
                intensity_data=intensity.tolist(),
                zernike_decomposition=wavefront_params.zernike_coefficients,
                aberration_contributions=self._compute_aberration_contributions(
                    wavefront_params.zernike_coefficients
                )
            )
            
            if progress_callback:
                progress_callback(1.0, "计算完成")
            
            return result
            
        except Exception as e:
            return WavefrontResult(
                task_id=None,
                computation_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )
    
    def _compute_zernike_aberrations(self, X, Y, params: WavefrontParameters) -> np.ndarray:
        """计算Zernike像差"""
        wavefront = np.zeros_like(X)
        
        for i, coeff in enumerate(params.zernike_coefficients):
            if i == 0:  # Piston (平移)
                wavefront += coeff
            elif i == 1:  # Tilt X
                wavefront += coeff * X / (params.aperture_diameter / 2)
            elif i == 2:  # Tilt Y
                wavefront += coeff * Y / (params.aperture_diameter / 2)
            elif i == 3:  # Defocus (离焦)
                R = np.sqrt(X**2 + Y**2)
                wavefront += coeff * (2 * R**2 / (params.aperture_diameter/2)**2 - 1)
            elif i == 4:  # Spherical (球差)
                R = np.sqrt(X**2 + Y**2)
                wavefront += coeff * (6 * R**4 / (params.aperture_diameter/2)**4 - 
                                   6 * R**2 / (params.aperture_diameter/2)**2 + 1)
        
        return wavefront
    
    def _compute_statistics(self, intensity: np.ndarray, params: WavefrontParameters) -> tuple:
        """计算统计指标"""
        # 归一化强度
        intensity_norm = intensity / np.max(intensity)
        
        # 计算RMS误差
        rms = np.sqrt(np.mean(intensity_norm ** 2))
        
        # 计算PV误差
        pv = np.max(intensity_norm) - np.min(intensity_norm[intensity_norm > 0.01])
        
        # 计算Strehl比
        ideal_peak = 1.0  # 理想点扩散函数峰值
        actual_peak = np.max(intensity_norm)
        strehl_ratio = actual_peak / ideal_peak
        
        return rms, pv, strehl_ratio
    
    def _compute_aberration_contributions(self, coefficients: List[float]) -> Dict[str, float]:
        """计算像差贡献"""
        contributions = {}
        
        aberration_names = ["Piston", "Tilt X", "Tilt Y", "Defocus", "Spherical"]
        
        total = sum(abs(c) for c in coefficients) if coefficients else 1
        
        for i, (coeff, name) in enumerate(zip(coefficients, aberration_names)):
            if i < len(coefficients):
                contributions[name] = abs(coeff) / total if total > 0 else 0
        
        return contributions
    
    def _generate_wavefront_plot(self, X, Y, wavefront: np.ndarray) -> str:
        """生成波前图"""
        plt.figure(figsize=(8, 6))
        contour = plt.contourf(X, Y, wavefront, levels=20, cmap='RdBu_r')
        plt.colorbar(contour, label='Wavefront (wavelengths)')
        plt.xlabel('X (mm)')
        plt.ylabel('Y (mm)')
        plt.title('Wavefront Distribution')
        plt.axis('equal')
        
        # 转换为base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        plot_data = base64.b64encode(buf.getvalue()).decode()
        plt.close()
        
        return plot_data
    
    def _generate_intensity_plot(self, x, y, intensity: np.ndarray) -> str:
        """生成强度分布图"""
        plt.figure(figsize=(8, 6))
        intensity_norm = intensity / np.max(intensity)
        im = plt.imshow(intensity_norm, extent=[x[0], x[-1], y[0], y[-1]], 
                        cmap='hot', aspect='equal')
        plt.colorbar(im, label='Normalized Intensity')
        plt.xlabel('X (mm)')
        plt.ylabel('Y (mm)')
        plt.title('Intensity Distribution')
        
        # 转换为base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        plot_data = base64.b64encode(buf.getvalue()).decode()
        plt.close()
        
        return plot_data
    
    def _generate_psf_plot(self, intensity: np.ndarray) -> str:
        """生成PSF图"""
        plt.figure(figsize=(8, 6))
        intensity_norm = intensity / np.max(intensity)
        
        # 提取中心线
        center = intensity_norm.shape[0] // 2
        psf_line = intensity_norm[center, :]
        
        plt.plot(psf_line)
        plt.xlabel('Pixel Position')
        plt.ylabel('Normalized Intensity')
        plt.title('Point Spread Function (Center Line)')
        plt.grid(True, alpha=0.3)
        
        # 转换为base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        plot_data = base64.b64encode(buf.getvalue()).decode()
        plt.close()
        
        return plot_data
    
    def get_parameter_schema(self) -> Dict[str, Any]:
        """获取参数模式"""
        return {
            "type": "object",
            "properties": {
                "wavelength": {
                    "type": "number",
                    "minimum": 380,
                    "maximum": 780,
                    "description": "波长 (nm)"
                },
                "aperture_diameter": {
                    "type": "number",
                    "minimum": 0.1,
                    "description": "孔径直径 (mm)"
                },
                "focal_length": {
                    "type": "number", 
                    "minimum": 0.1,
                    "description": "焦距 (mm)"
                },
                "grid_size": {
                    "type": "integer",
                    "enum": [64, 128, 256, 512, 1024, 2048],
                    "description": "网格大小"
                },
                "zernike_coefficients": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "Zernike系数"
                }
            },
            "required": ["wavelength", "aperture_diameter", "focal_length", "grid_size"]
        }
    
    def get_result_schema(self) -> Dict[str, Any]:
        """获取结果模式"""
        return {
            "type": "object",
            "properties": {
                "computation_time": {"type": "number"},
                "success": {"type": "boolean"},
                "rms_error": {"type": "number"},
                "pv_error": {"type": "number"},
                "strehl_ratio": {"type": "number"},
                "wavefront_plot": {"type": "string"},
                "intensity_plot": {"type": "string"},
                "psf_plot": {"type": "string"},
                "wavefront_data": {"type": "array"},
                "intensity_data": {"type": "array"},
                "zernike_decomposition": {"type": "array"},
                "aberration_contributions": {"type": "object"}
            }
        }