"""
测试Task修复验证
"""

import pytest
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from datetime import datetime
from uuid import UUID


class TestTaskFix:
    """测试Task修复验证"""


    def test_uuid_constructor_fix(self):
        """测试UUID构造修复"""
        # 测试字符串构造
        task_id = UUID("550e8400-e89b-12d3-a456-426614174000")
        task = Task(id=task_id)
        assert task.id == task_id
        assert isinstance(task.id, UUID)

        # 测试字节构造
        task_id_bytes = b"\x55\x0e\x84\x00\xe8\x9b\x12\xd3\xa4\x56\x42\x66\x14\x17\x40\x00"
        task_id = UUID(bytes=task_id_bytes)
        task = Task(id=task_id)
        assert task.id == task_id

        # 测试UUID字符串构造
        task_id_str = str(task_id)
        task_from_str = UUID(task_id_str)
        assert task_from_str == task_id
