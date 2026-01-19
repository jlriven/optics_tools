"""
计算结果类型枚举
"""
from enum import Enum


class ResultType(str, Enum):
    """计算结果类型"""
    WAVEFRONT_FIELD = "wavefront_field"
    INTENSITY_FIELD = "intensity_field"
    PHASE_FIELD = "phase_field"
    STATISTICS = "statistics"
    VISUALIZATION = "visualization"
    RAW_DATA = "raw_data"
    
    @classmethod
    def get_all(cls):
        """获取所有结果类型"""
        return [result_type.value for result_type in cls]
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        display_names = {
            ResultType.WAVEFRONT_FIELD: "波前场",
            ResultType.INTENSITY_FIELD: "强度场",
            ResultType.PHASE_FIELD: "相位场",
            ResultType.STATISTICS: "统计信息",
            ResultType.VISUALIZATION: "可视化数据",
            ResultType.RAW_DATA: "原始数据"
        }
        return display_names.get(self, self.value)
    
    def is_visual(self) -> bool:
        """是否为可视化数据"""
        return self in [ResultType.VISUALIZATION, ResultType.WAVEFRONT_FIELD, 
                       ResultType.INTENSITY_FIELD, ResultType.PHASE_FIELD]
    
    def is_statistical(self) -> bool:
        """是否为统计数据"""
        return self == ResultType.STATISTICS