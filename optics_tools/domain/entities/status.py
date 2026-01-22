"""
任务状态枚举
"""
from enum import Enum


class Status(str, Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"  # 别名，与IN_PROGRESS相同
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"
    DELETED = "deleted"
    
    @classmethod
    def get_all(cls):
        """获取所有状态"""
        return [status.value for status in cls]
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        display_names = {
            Status.PENDING: "待开始",
            Status.RUNNING: "运行中",
            Status.IN_PROGRESS: "进行中",
            Status.PAUSED: "已暂停",
            Status.COMPLETED: "已完成",
            Status.CANCELLED: "已取消",
            Status.FAILED: "计算失败",
            Status.DELETED: "已删除"
        }
        return display_names.get(self, self.value)
    
    def get_color(self) -> str:
        """获取对应的颜色"""
        colors = {
            Status.PENDING: "gray",
            Status.RUNNING: "blue",
            Status.IN_PROGRESS: "blue",
            Status.PAUSED: "orange",
            Status.COMPLETED: "green",
            Status.CANCELLED: "red",
            Status.FAILED: "darkred",
            Status.DELETED: "lightgray"
        }
        return colors.get(self, "black")
    
    def is_terminal(self) -> bool:
        """是否为终止状态"""
        return self in [Status.COMPLETED, Status.CANCELLED, Status.FAILED, Status.DELETED]
    
    def is_active(self) -> bool:
        """是否为活动状态"""
        return self in [Status.RUNNING, Status.IN_PROGRESS, Status.PAUSED]
    
    def can_transition_to(self, target_status: 'Status') -> bool:
        """检查是否可以转换到目标状态"""
        # 定义状态转换规则
        transitions = {
            Status.PENDING: [Status.RUNNING, Status.IN_PROGRESS, Status.CANCELLED],
            Status.RUNNING: [Status.PAUSED, Status.COMPLETED, Status.CANCELLED, Status.FAILED],
            Status.IN_PROGRESS: [Status.PAUSED, Status.COMPLETED, Status.CANCELLED, Status.FAILED],
            Status.PAUSED: [Status.RUNNING, Status.IN_PROGRESS, Status.CANCELLED, Status.FAILED],
            Status.COMPLETED: [Status.PAUSED],  # 完成后可以暂停（用于测试）
            Status.CANCELLED: [],   # 终止状态，不能再转换
            Status.FAILED: [Status.PENDING, Status.CANCELLED],  # 失败后可以重试或取消
            Status.DELETED: []  # 终止状态，不能再转换
        }
        return target_status in transitions.get(self, [])