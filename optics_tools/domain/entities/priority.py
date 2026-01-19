"""
任务优先级枚举
"""
from enum import Enum

# 模块级别的常量，不会被枚举覆盖
_PRIORITY_LEVELS = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4
}


class Priority(str, Enum):
    """任务优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    
    @classmethod
    def get_all(cls):
        """获取所有优先级"""
        return [priority.value for priority in cls]
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        display_names = {
            Priority.LOW: "低",
            Priority.MEDIUM: "中", 
            Priority.HIGH: "高",
            Priority.CRITICAL: "紧急"
        }
        return display_names.get(self, self.value)
    
    def get_color(self) -> str:
        """获取对应的颜色"""
        colors = {
            Priority.LOW: "gray",
            Priority.MEDIUM: "blue",
            Priority.HIGH: "red",
            Priority.CRITICAL: "purple"
        }
        return colors.get(self, "black")
    
    def get_priority_level(self):
        return _PRIORITY_LEVELS[self.value]
    
    def __lt__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self.get_priority_level() < other.get_priority_level()
    
    def __le__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self.get_priority_level() <= other.get_priority_level()
    
    def __gt__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self.get_priority_level() > other.get_priority_level()
    
    def __ge__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self.get_priority_level() >= other.get_priority_level()