"""
任务类型枚举
"""
from enum import Enum


class TaskType(str, Enum):
    """任务类型"""
    GENERAL = "general"
    SCIENTIFIC = "scientific"
    WAVEFRONT = "wavefront"
    RAY_TRACING = "ray_tracing"
    FFT_ANALYSIS = "fft_analysis"
    PSF = "psf"
    MTF = "mtf"
    
    @classmethod
    def get_all(cls):
        """获取所有任务类型"""
        return [task_type.value for task_type in cls]
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        display_names = {
            TaskType.GENERAL: "普通任务",
            TaskType.SCIENTIFIC: "科学计算",
            TaskType.WAVEFRONT: "波前衍射",
            TaskType.RAY_TRACING: "光线追踪",
            TaskType.FFT_ANALYSIS: "FFT分析",
            TaskType.PSF: "点扩散函数",
            TaskType.MTF: "调制传递函数"
        }
        return display_names.get(self, self.value)
    
    def get_icon(self) -> str:
        """获取对应的图标"""
        icons = {
            TaskType.GENERAL: "📋",
            TaskType.SCIENTIFIC: "🔬",
            TaskType.WAVEFRONT: "🌊",
            TaskType.RAY_TRACING: "💡",
            TaskType.FFT_ANALYSIS: "📊",
            TaskType.PSF: "🔍",
            TaskType.MTF: "📈"
        }
        return icons.get(self, "📋")
    
    def is_computational(self) -> bool:
        """是否为计算任务"""
        return self in [TaskType.SCIENTIFIC, TaskType.WAVEFRONT, TaskType.RAY_TRACING, TaskType.FFT_ANALYSIS, TaskType.PSF, TaskType.MTF]
    
    def requires_parameters(self) -> bool:
        """是否需要参数设置"""
        return self.is_computational()