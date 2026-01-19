"""
Priority实体测试
"""
import pytest
from optics_tools.domain.entities.priority import Priority


class TestPriority:
    """Priority实体测试类"""

    def test_priority_values(self):
        """测试Priority枚举值"""
        assert Priority.LOW.value == "low"
        assert Priority.MEDIUM.value == "medium"
        assert Priority.HIGH.value == "high"
        assert Priority.CRITICAL.value == "critical"

    def test_priority_display_names(self):
        """测试Priority显示名称"""
        assert Priority.LOW.get_display_name() == "低"
        assert Priority.MEDIUM.get_display_name() == "中"
        assert Priority.HIGH.get_display_name() == "高"
        assert Priority.CRITICAL.get_display_name() == "紧急"

    def test_priority_iteration(self):
        """测试Priority枚举迭代"""
        priorities = list(Priority)
        assert len(priorities) == 4
        assert Priority.LOW in priorities
        assert Priority.MEDIUM in priorities
        assert Priority.HIGH in priorities
        assert Priority.CRITICAL in priorities

    def test_priority_comparison(self):
        """测试Priority比较"""
        assert Priority.LOW < Priority.MEDIUM
        assert Priority.MEDIUM < Priority.HIGH
        assert Priority.HIGH < Priority.CRITICAL

        assert Priority.LOW <= Priority.MEDIUM
        assert Priority.MEDIUM <= Priority.HIGH
        assert Priority.HIGH <= Priority.CRITICAL

        assert Priority.LOW != Priority.MEDIUM
        assert Priority.MEDIUM != Priority.HIGH
        assert Priority.HIGH != Priority.CRITICAL

    def test_priority_from_string(self):
        """测试从字符串创建Priority"""
        assert Priority("low") == Priority.LOW
        assert Priority("medium") == Priority.MEDIUM
        assert Priority("high") == Priority.HIGH
        assert Priority("critical") == Priority.CRITICAL

    def test_priority_from_string_invalid(self):
        """测试从无效字符串创建Priority"""
        with pytest.raises(ValueError):
            Priority("invalid_priority")

    def test_priority_from_value(self):
        """测试从数值创建Priority"""
        assert Priority("low") == Priority.LOW
        assert Priority("medium") == Priority.MEDIUM
        assert Priority("high") == Priority.HIGH
        assert Priority("critical") == Priority.CRITICAL

    def test_priority_from_value_invalid(self):
        """测试从无效数值创建Priority"""
        with pytest.raises(ValueError):
            Priority("invalid")

    def test_priority_sorting(self):
        """测试Priority排序"""
        priorities = [Priority.HIGH, Priority.LOW, Priority.MEDIUM, Priority.CRITICAL]
        sorted_priorities = sorted(priorities)
        
        expected_order = [Priority.LOW, Priority.MEDIUM, Priority.HIGH, Priority.CRITICAL]
        assert sorted_priorities == expected_order

    def test_priority_properties(self):
        """测试Priority属性"""
        low = Priority.LOW
        assert low.value == "low"
        assert low.get_display_name() == "低"

        medium = Priority.MEDIUM
        assert medium.value == "medium"
        assert medium.get_display_name() == "中"

        high = Priority.HIGH
        assert high.value == "high"
        assert high.get_display_name() == "高"

        critical = Priority.CRITICAL
        assert critical.value == "critical"
        assert critical.get_display_name() == "紧急"

    def test_priority_hash(self):
        """测试Priority哈希值"""
        low_hash = hash(Priority.LOW)
        high_hash = hash(Priority.HIGH)
        
        assert isinstance(low_hash, int)
        assert isinstance(high_hash, int)
        assert low_hash != high_hash

        # 相同优先级应该有相同哈希
        low_hash2 = hash(Priority.LOW)
        assert low_hash == low_hash2

    def test_priority_edge_cases(self):
        """测试边界情况"""
        # 测试相等性
        priority1 = Priority.MEDIUM
        priority2 = Priority("medium")
        assert priority1 == priority2

        # 测试数值比较
        assert Priority.LOW < Priority.HIGH
        assert Priority.LOW < Priority.MEDIUM

    def test_priority_in_tasks(self):
        """测试Priority在任务上下文中的使用"""
        task_priorities = [
            (Priority.LOW, "低优先级任务"),
            (Priority.MEDIUM, "中优先级任务"),
            (Priority.HIGH, "高优先级任务"),
            (Priority.CRITICAL, "紧急优先级任务")
        ]

        for priority, description in task_priorities:
            assert isinstance(priority, Priority)
            assert priority.get_display_name() in description