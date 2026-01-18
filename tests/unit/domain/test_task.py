"""
Domain层Task实体测试
"""

import pytest
from uuid import uuid4
from datetime import datetime, timedelta

from optics_tools.domain.entities.task import Task
from optics_tools.domain.entities.status import Status
from optics_tools.domain.entities.priority import Priority
from optics_tools.domain.entities.task_type import TaskType


class TestTask:
    """Task实体测试类"""

    def test_task_creation(self):
        """测试任务创建"""
        task_id = uuid4()
        task = Task(
            id=task_id,
            title="测试任务",
            description="这是一个测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=1),
            tags=["测试", "任务"],
            parameters={"key": "value"},
            metadata={"meta": "data"},
        )

        assert task.id == task_id
        assert task.title == "测试任务"
        assert task.description == "这是一个测试任务"
        assert task.task_type == TaskType.GENERAL
        assert task.priority == Priority.MEDIUM
        assert task.status == Status.PENDING
        assert task.tags == ["测试", "任务"]
        assert task.parameters == {"key": "value"}
        assert task.metadata == {"meta": "data"}
        assert task.due_date is not None
        assert task.computation_time is None

    def test_task_start(self):
        """测试任务开始"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.start()
        assert task.status == Status.IN_PROGRESS
        assert task.started_at is not None

    def test_task_start_invalid_transition(self):
        """测试无效状态转换"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.IN_PROGRESS,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        with pytest.raises(
            ValueError, match="Cannot transition from in_progress to in_progress"
        ):
            task.start()

    def test_task_pause(self):
        """测试任务暂停"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.IN_PROGRESS,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.pause()
        assert task.status == Status.PAUSED

    def test_task_resume(self):
        """测试任务恢复"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PAUSED,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.resume()
        assert task.status == Status.IN_PROGRESS

    def test_task_complete(self):
        """测试任务完成"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.IN_PROGRESS,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.complete()
        assert task.status == Status.COMPLETED
        assert task.completed_at is not None

    def test_task_cancel(self):
        """测试任务取消"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.cancel("用户取消")
        assert task.status == Status.CANCELLED
        assert task.error_message == "用户取消"

    def test_task_fail(self):
        """测试任务失败"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.IN_PROGRESS,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.fail("计算错误")
        assert task.status == Status.FAILED
        assert task.error_message == "计算错误"

    def test_set_computation_time(self):
        """测试设置计算时间"""
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.COMPLETED,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        task.set_computation_time(123.45)
        assert task.computation_time == 123.45

    def test_get_duration(self):
        """测试获取任务持续时间"""
        now = datetime.utcnow()
        task = Task(
            id=uuid4(),
            title="测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=now,
            updated_at=now,
        )

        # 未开始的任务应该返回None
        assert task.get_duration() is None

        # 已完成的任务
        task.start()
        task.complete()
        duration = task.get_duration()
        assert duration is not None
        assert duration >= 0
