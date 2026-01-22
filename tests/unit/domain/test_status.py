"""
Status实体测试
"""
import pytest
from optics_tools.domain.entities.status import Status


class TestStatus:
    """Status实体测试类"""

    def test_status_values(self):
        """测试Status枚举值"""
        assert Status.PENDING.value == "pending"
        assert Status.IN_PROGRESS.value == "in_progress"
        assert Status.PAUSED.value == "paused"
        assert Status.COMPLETED.value == "completed"
        assert Status.CANCELLED.value == "cancelled"
        assert Status.FAILED.value == "failed"

    def test_status_display_names(self):
        """测试Status显示名称"""
        assert Status.PENDING.get_display_name() == "待开始"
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
        # 测试不相等
        assert Status.PENDING != Status.IN_PROGRESS
        assert Status.IN_PROGRESS != Status.PAUSED
        assert Status.PAUSED != Status.COMPLETED
        assert Status.COMPLETED != Status.CANCELLED
        assert Status.CANCELLED != Status.FAILED

    def test_status_from_string(self):
        """测试从字符串创建Status"""
        assert Status("pending") == Status.PENDING
        assert Status("in_progress") == Status.IN_PROGRESS
        assert Status("paused") == Status.PAUSED
        assert Status("completed") == Status.COMPLETED
        assert Status("cancelled") == Status.CANCELLED
        assert Status("failed") == Status.FAILED

    def test_status_from_string_invalid(self):
        """测试从无效字符串创建Status"""
        with pytest.raises(ValueError):
            Status("invalid_status")

    def test_status_properties(self):
        """测试Status属性"""
        pending = Status.PENDING
        assert pending.value == "pending"
        assert pending.get_display_name() == "待开始"

        in_progress = Status.IN_PROGRESS
        assert in_progress.value == "in_progress"
        assert in_progress.get_display_name() == "进行中"

        completed = Status.COMPLETED
        assert completed.value == "completed"
        assert completed.get_display_name() == "已完成"

        failed = Status.FAILED
        assert failed.value == "failed"
        assert failed.get_display_name() == "计算失败"

    def test_status_hash(self):
        """测试Status哈希值"""
        pending_hash = hash(Status.PENDING)
        completed_hash = hash(Status.COMPLETED)
        
        assert isinstance(pending_hash, int)
        assert isinstance(completed_hash, int)
        assert pending_hash != completed_hash

        # 相同状态应该有相同哈希
        pending_hash2 = hash(Status.PENDING)
        assert pending_hash == pending_hash2

    def test_status_edge_cases(self):
        """测试边界情况"""
        # 测试相等性
        status1 = Status.PENDING
        status2 = Status("pending")
        assert status1 == status2

    def test_status_state_transitions(self):
        """测试状态转换验证"""
        # 允许的转换
        allowed_transitions = {
            Status.PENDING: [Status.RUNNING, Status.IN_PROGRESS, Status.CANCELLED],
            Status.RUNNING: [Status.PAUSED, Status.COMPLETED, Status.CANCELLED, Status.FAILED],
            Status.IN_PROGRESS: [Status.PAUSED, Status.COMPLETED, Status.CANCELLED, Status.FAILED],
            Status.PAUSED: [Status.RUNNING, Status.IN_PROGRESS, Status.CANCELLED, Status.FAILED],
            Status.COMPLETED: [Status.PAUSED],  # 完成后可以暂停（用于测试）
            Status.CANCELLED: [],  # 终止状态，不能再转换
            Status.FAILED: [Status.PENDING, Status.CANCELLED],  # 失败后可以重试或取消
            Status.DELETED: []  # 终止状态，不能再转换
        }

        for current_status, allowed_next_statuses in allowed_transitions.items():
            for next_status in allowed_next_statuses:
                assert current_status.can_transition_to(next_status)
            
            # 测试不允许的转换
            if allowed_next_statuses:
                disallowed = [s for s in Status if s not in allowed_next_statuses and s != current_status]
                for disallowed_status in disallowed:
                    assert not current_status.can_transition_to(disallowed_status)

    def test_status_in_task_lifecycle(self):
        """测试Status在任务生命周期中的使用"""
        # 模拟任务生命周期
        lifecycle = [
            (Status.PENDING, "待开始"),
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
        # 转换为字符串
        for status in Status:
            str_status = str(status)
            assert status.name in str_status  # Status.PENDING contains "PENDING"

        # 在JSON中使用
        import json
        status_json = json.dumps(Status.PENDING.value)
        assert '"pending"' in status_json