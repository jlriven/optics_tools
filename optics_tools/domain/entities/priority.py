"""
任务优先级枚举
"""
from enum import Enum


class Priority(str, Enum):
    """任务优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    
    @classmethod
    def get_all(cls):
        """获取所有优先级"""
        return [priority.value for priority in cls]
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        display_names = {
            Priority.LOW: "低",
            Priority.MEDIUM: "中", 
            Priority.HIGH: "高"
        }
        return display_names.get(self, self.value)
    
    def get_color(self) -> str:
        """获取对应的颜色"""
        colors = {
            Priority.LOW: "gray",
            Priority.MEDIUM: "blue",
            Priority.HIGH: "red"
        }
        return colors.get(self, "black")