"""
Status实体测试 - 完整版本
"""
import pytest
from optics_tools.domain.entities.status import Status


class TestStatusComplete:
    """完整的Status测试类"""

    def test_status_values(self):
        """测试Status枚举值"""
        assert Status.PENDING.value == "pending"
        assert Status.RUNNING.value == "running"
        assert Status.IN_PROGRESS.value == "in_progress"
        assert Status.PAUSED.value == "paused"
        assert Status.COMPLETED.value == "completed"
        assert Status.CANCELLED.value == "cancelled"
        assert Status.FAILED.value == "failed"
        assert Status.DELETED.value == "deleted"

    def test_status_display_names(self):
        """测试Status显示名称"""
        assert Status.PENDING.get_display_name() == "待开始"
        assert Status.RUNNING.get_display_name() == "运行中"
        assert Status.IN_PROGRESS.get_display_name() == "进行中"
        assert Status.PAUSED.get_display_name() == "已暂停"
        assert Status.COMPLETED.get_display_name() == "已完成"
        assert Status.CANCELLED.get_display_name() == "已取消"
        assert Status.FAILED.get_display_name() == "计算失败"
        assert Status.DELETED.get_display_name() == "已删除"

    def test_status_iteration(self):
        """测试Status枚举迭代"""
        statuses = list(Status)
        assert len(statuses) == 8
        assert Status.PENDING in statuses
        assert Status.RUNNING in statuses
        assert Status.IN_PROGRESS in statuses
        assert Status.PAUSED in statuses
        assert Status.COMPLETED in statuses
        assert Status.CANCELLED in statuses
        assert Status.FAILED in statuses
        assert Status.DELETED in statuses

    def test_status_comparison(self):
        """测试Status比较"""
        assert Status.PENDING != Status.IN_PROGRESS
        assert Status.IN_PROGRESS != Status.PAUSED
        assert Status.PAUSED != Status.COMPLETED
        assert Status.COMPLETED != Status.CANCELLED
        assert Status.CANCELLED != Status.FAILED

    def test_status_from_string(self):
        """测试从字符串创建Status"""
        assert Status("pending") == Status.PENDING
        assert Status("running") == Status.RUNNING
        assert Status("in_progress") == Status.IN_PROGRESS
        assert Status("paused") == Status.PAUSED
        assert Status("completed") == Status.COMPLETED
        assert Status("cancelled") == Status.CANCELLED
        assert Status("failed") == Status.FAILED
        assert Status("deleted") == Status.DELETED

    def test_status_from_string_invalid(self):
        """测试从无效字符串创建Status"""
        with pytest.raises(ValueError):
            Status("invalid_status")

    def test_status_properties(self):
        """测试Status属性"""
        pending = Status.PENDING
        assert pending.value == "pending"
        assert pending.get_display_name() == "待开始"
        assert not pending.is_active()
        assert not Status.COMPLETED.is_active()
        assert Status.CANCELLED.is_terminal()
        assert Status.DELETED.is_terminal()

    def test_status_state_transitions(self):
        """测试状态转换验证"""
        # PENDING状态转换
        assert Status.PENDING.can_transition_to(Status.RUNNING)
        assert Status.PENDING.can_transition_to(Status.IN_PROGRESS)
        assert Status.PENDING.can_transition_to(Status.CANCELLED)
        assert not Status.PENDING.can_transition_to(Status.PAUSED)
        assert not Status.PENDING.can_transition_to(Status.COMPLETED)
        assert not Status.PENDING.can_transition_to(Status.FAILED)
        assert not Status.PENDING.can_transition_to(Status.DELETED)
        
        # RUNNING状态转换
        assert Status.RUNNING.can_transition_to(Status.PAUSED)
        assert Status.RUNNING.can_transition_to(Status.COMPLETED)
        assert Status.RUNNING.can_transition_to(Status.CANCELLED)
        assert Status.RUNNING.can_transition_to(Status.FAILED)
        assert not Status.RUNNING.can_transition_to(Status.PENDING)
        assert not Status.RUNNING.can_transition_to(Status.RUNNING)
        assert not Status.RUNNING.can_transition_to(Status.DELETED)
        
        # IN_PROGRESS状态转换
        assert Status.IN_PROGRESS.can_transition_to(Status.PAUSED)
        assert Status.IN_PROGRESS.can_transition_to(Status.COMPLETED)
        assert Status.IN_PROGRESS.can_transition_to(Status.CANCELLED)
        assert Status.IN_PROGRESS.can_transition_to(Status.FAILED)
        assert not Status.IN_PROGRESS.can_transition_to(Status.PENDING)
        assert not Status.IN_PROGRESS.can_transition_to(Status.RUNNING)
        assert not Status.IN_PROGRESS.can_transition_to(Status.DELETED)
        
        # PAUSED状态转换
        assert Status.PAUSED.can_transition_to(Status.RUNNING)
        assert Status.PAUSED.can_transition_to(Status.IN_PROGRESS)
        assert Status.PAUSED.can_transition_to(Status.CANCELLED)
        assert Status.PAUSED.can_transition_to(Status.FAILED)
        assert not Status.PAUSED.can_transition_to(Status.PENDING)
        assert not Status.PAUSED.can_transition_to(Status.PAUSED)
        assert not Status.PAUSED.can_transition_to(Status.COMPLETED)
        assert not Status.PAUSED.can_transition_to(Status.DELETED)
        
        # COMPLETED状态转换
        assert Status.COMPLETED.can_transition_to(Status.PAUSED)
        assert not Status.COMPLETED.can_transition_to(Status.PENDING)
        assert not Status.COMPLETED.can_transition_to(Status.RUNNING)
        assert not Status.COMPLETED.can_transition_to(Status.IN_PROGRESS)
        assert not Status.COMPLETED.can_transition_to(Status.COMPLETED)
        assert not Status.COMPLETED.can_transition_to(Status.CANCELLED)
        assert not Status.COMPLETED.can_transition_to(Status.FAILED)
        assert not Status.COMPLETED.can_transition_to(Status.DELETED)
        
        # CANCELLED状态转换 - 终止状态，不能再转换
        for s in Status:
            if s != Status.CANCELLED:
                assert not Status.CANCELLED.can_transition_to(s)
        
        # FAILED状态转换
        assert Status.FAILED.can_transition_to(Status.PENDING)
        assert Status.FAILED.can_transition_to(Status.CANCELLED)
        assert not Status.FAILED.can_transition_to(Status.RUNNING)
        assert not Status.FAILED.can_transition_to(Status.IN_PROGRESS)
        assert not Status.FAILED.can_transition_to(Status.PAUSED)
        assert not Status.FAILED.can_transition_to(Status.COMPLETED)
        assert not Status.FAILED.can_transition_to(Status.FAILED)
        assert not Status.FAILED.can_transition_to(Status.DELETED)
        
        # DELETED状态转换 - 终止状态，不能再转换
        for s in Status:
            if s != Status.DELETED:
                assert not Status.DELETED.can_transition_to(s)

    def test_status_is_active(self):
        """测试is_active方法"""
        assert Status.PENDING.is_active() is False
        assert Status.RUNNING.is_active() is True
        assert Status.IN_PROGRESS.is_active() is True
        assert Status.PAUSED.is_active() is True
        assert Status.COMPLETED.is_active() is False
        assert Status.CANCELLED.is_active() is False
        assert Status.FAILED.is_active() is False
        assert Status.DELETED.is_active() is False

    def test_status_is_terminal(self):
        """测试is_terminal方法"""
        assert Status.PENDING.is_terminal() is False
        assert Status.RUNNING.is_terminal() is False
        assert Status.IN_PROGRESS.is_terminal() is False
        assert Status.PAUSED.is_terminal() is False
        assert Status.COMPLETED.is_terminal() is True
        assert Status.CANCELLED.is_terminal() is True
        assert Status.DELETED.is_terminal() is True

    def test_status_in_task_lifecycle(self):
        """测试Status在任务生命周期中的使用"""
        lifecycle = [
            (Status.PENDING, "待开始"),
            (Status.RUNNING, "运行中"),
            (Status.IN_PROGRESS, "进行中"),
            (Status.PAUSED, "已暂停"),
            (Status.COMPLETED, "已完成"),
            (Status.CANCELLED, "已取消"),
            (Status.FAILED, "计算失败"),
            (Status.DELETED, "已删除")
        ]

        for status, description in lifecycle:
            assert isinstance(status, Status)
            assert status.get_display_name() == description

    def test_status_serialization(self):
        """测试Status序列化"""
        for status in Status:
            str_status = str(status)
            assert status.name in str_status

        import json
        status_json = json.dumps(Status.PENDING.value)
        assert '"pending"' in status_json