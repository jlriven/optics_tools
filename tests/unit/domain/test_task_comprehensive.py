"""
Task实体测试 - 全面覆盖所有功能
"""

import pytest
import time
from unittest.mock import Mock, patch
from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone

from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.exceptions.task_exceptions import TaskValidationError


class TestTask:
    """Task实体测试类"""

    @pytest.fixture
    def task(self):
        """创建测试任务"""
        return Task(
            id=uuid4(),
            title="测试任务",
            description="这是一个测试任务",
            task_type=TaskType.GENERAL,
            priority=Priority.MEDIUM,
            status=Status.PENDING,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )

    def test_task_creation(self, task):
        """测试任务创建"""
        assert task.id == task.id
        assert task.title == task.title
        assert task.description == task.description
        assert task.task_type == task.task_type
        assert task.priority == task.priority
        assert task.status == task.status
        assert task.tags == []
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)
        assert task.computation_time is None
        assert task.error_message is None

    def test_task_title_validation(self, task):
        """测试任务标题验证"""
        # 测试空标题
        with pytest.raises(TaskValidationError):
            task.title = ""
            task.validate()

    def test_task_title_length_validation(self, task):
        """测试任务标题长度限制"""
        # 测试超过长度限制
        with pytest.raises(TaskValidationError):
            task.title = "a" * 201
            task.validate()

    def test_task_start(self, task):
        """测试任务启动"""
        original_status = task.status
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)
        
        task.start()

        assert task.status == Status.IN_PROGRESS
        assert task.started_at is not None
        assert isinstance(task.started_at, datetime)
        assert task.updated_at > task.created_at

    def test_task_start_invalid_transition(self, task):
        """测试无效的任务启动"""
        task.start()

        with pytest.raises(
            ValueError, match="Cannot transition from in_progress to in_progress"
        ):
            task.start()

    def test_task_pause(self, task):
        """测试任务暂停"""
        task.start()
        original_updated_at = task.updated_at
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.pause()

        assert task.status == Status.PAUSED
        assert task.updated_at > original_updated_at

    def test_task_pause_from_non_active(self, task):
        """测试从非活动状态暂停任务"""
        with pytest.raises(
            ValueError, match="Cannot transition from pending to paused"
        ):
            task.pause()

    def test_task_resume(self, task):
        """测试任务恢复"""
        task.start()
        task.pause()

        original_updated_at = task.updated_at
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.resume()

        assert task.status == Status.IN_PROGRESS
        assert task.updated_at > original_updated_at

    def test_task_complete(self, task):
        """测试任务完成"""
        task.start()
        original_updated_at = task.updated_at
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.complete()

        assert task.status == Status.COMPLETED
        assert task.completed_at is not None
        assert task.updated_at > original_updated_at

    def test_task_complete_from_non_active(self, task):
        """测试从非活动状态完成任务"""
        with pytest.raises(
            ValueError, match="Cannot transition from pending to completed"
        ):
            task.complete()

    def test_task_cancel(self, task):
        """测试任务取消"""
        task.start()
        original_updated_at = task.updated_at
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.cancel()

        assert task.status == Status.CANCELLED
        assert task.updated_at > original_updated_at

    def test_task_cancel_with_reason(self, task):
        """测试任务取消并指定原因"""
        task.start()
        original_updated_at = task.updated_at
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.cancel("用户主动取消")

        assert task.status == Status.CANCELLED
        assert task.error_message == "用户主动取消"
        assert task.updated_at > original_updated_at

    def test_task_fail(self, task):
        """测试任务失败"""
        task.start()
        original_updated_at = task.updated_at
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.fail("计算过程中发生错误")

        assert task.status == Status.FAILED
        assert task.error_message == "计算过程中发生错误"
        assert task.updated_at > original_updated_at

    def test_task_delete(self, task):
        """测试任务删除"""
        original_updated_at = task.updated_at

        # 模拟删除操作
        task.delete()

        assert task.deleted_at is not None
        assert isinstance(task.deleted_at, datetime)

    def test_task_tags(self, task):
        """测试任务标签管理"""
        assert task.tags == []
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.add_tag("光学")
        assert "光学" in task.tags
        assert len(task.tags) == 1
        assert task.updated_at > task.created_at

        time.sleep(0.001)
        task.add_tag("计算")
        assert "计算" in task.tags
        assert len(task.tags) == 2
        assert task.updated_at > task.created_at

        task.remove_tag("光学")
        assert "光学" not in task.tags
        assert len(task.tags) == 1
        assert task.updated_at > task.created_at

    def test_task_priority_levels(self, task):
        """测试所有优先级"""
        task.priority = Priority.LOW
        assert task.priority == Priority.LOW

        task.priority = Priority.MEDIUM
        assert task.priority == Priority.MEDIUM

        task.priority = Priority.HIGH
        assert task.priority == Priority.HIGH

    def test_task_types(self, task):
        """测试所有任务类型"""
        task.task_type = TaskType.GENERAL
        assert task.task_type == TaskType.GENERAL

        task.task_type = TaskType.WAVEFRONT
        assert task.task_type == TaskType.WAVEFRONT

        task.task_type = TaskType.PSF
        assert task.task_type == TaskType.PSF

        task.task_type = TaskType.MTF
        assert task.task_type == TaskType.MTF

    def test_task_computation_time(self, task):
        """测试计算时间设置"""
        assert task.computation_time is None
        
        # 添加小延迟确保时间戳不同
        time.sleep(0.001)

        task.set_computation_time(10.5)
        assert task.computation_time == 10.5
        assert task.updated_at > task.created_at

    def test_task_due_date(self, task):
        """测试截止日期"""
        assert task.due_date is None

        # 设置过期日期
        past_date = datetime.now(timezone.utc) + timedelta(days=7)
        task.due_date = past_date

        assert task.due_date == past_date
        assert isinstance(task.due_date, datetime)

    def test_task_is_overdue(self, task):
        """测试过期检查"""
        assert not task.is_overdue()

        # 设置过期任务
        past_date = datetime.now(timezone.utc) - timedelta(days=1)
        task.due_date = past_date

        assert task.is_overdue()
        assert isinstance(task.due_date, datetime)

    def test_task_duration(self, task):
        """测试任务持续时间"""
        task.start()
        task.complete()

        duration = task.get_duration()
        assert duration is not None
        assert isinstance(duration, float)
        assert duration >= 0

    def test_task_to_dict(self, task):
        """测试任务序列化"""
        task_dict = task.to_dict()

        assert isinstance(task_dict, dict)
        assert "id" in task_dict
        assert "title" in task_dict
        assert "task_type" in task_dict
        assert "priority" in task_dict
        assert "status" in task_dict
        assert "created_at" in task_dict
        assert "updated_at" in task_dict
        assert "tags" in task_dict
        assert "computation_time" in task_dict

        assert "id" in task_dict
        assert "title" in task_dict

    def test_task_from_dict(self, task):
        """测试从字典创建任务"""
        task_dict = {
            "id": str(uuid4()),
            "title": "测试任务",
            "description": "这是一个测试任务",
            "task_type": TaskType.GENERAL.value,
            "priority": Priority.MEDIUM.value,
            "status": Status.PENDING.value,
            "tags": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "computation_time": None,
            "error_message": None,
        }

        restored_task = Task.from_dict(task_dict)

        assert restored_task.title == "测试任务"
        assert str(restored_task.id) == task_dict["id"]
        assert isinstance(restored_task.id, UUID)
        assert restored_task.title == "测试任务"
        assert restored_task.description == "这是一个测试任务"
        assert restored_task.task_type == TaskType.GENERAL
        assert restored_task.priority == Priority.MEDIUM
        assert restored_task.status == Status.PENDING
        assert restored_task.tags == []
        assert isinstance(restored_task.created_at, datetime)
        assert isinstance(restored_task.updated_at, datetime)
        assert restored_task.computation_time is None
        assert restored_task.error_message is None

    def test_task_str_representation(self, task):
        """测试任务字符串表示"""
        task_str = str(task)
        assert "Task(" in task_str
        assert f"id={task.id}" in task_str
        assert task.title in task_str
        assert task.status.value in task_str
        assert task.priority.value in task_str

    def test_task_repr(self, task):
        """测试任务repr表示"""
        task_repr = repr(task)
        assert "Task(" in task_repr
        assert f"id={task.id}" in task_repr

    def test_task_equality(self, task):
        """测试任务相等性"""
        task2 = Task(
            id=task.id,
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            priority=task.priority,
            status=task.status,
            created_at=task.created_at,
            updated_at=task.updated_at,
            tags=task.tags,
        )

        assert task == task2
        assert task is not task2  # 同对象

    def test_task_inequality(self, task):
        """测试任务不等性"""
        task2 = Task(
            id=task.id,
            title="不同任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.IN_PROGRESS,
            created_at=task.created_at,
            updated_at=task.updated_at,
            tags=task.tags,
        )

        assert task != task2
        assert hash(task) != hash(task2)

    def test_task_hash(self, task):
        """测试任务哈希"""
        task_hash = hash(task)
        assert isinstance(task_hash, int)

        task2 = Task(
            id=task.id,
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            priority=task.priority,
            status=task.status,
            created_at=task.created_at,
            updated_at=task.updated_at,
            tags=task.tags,
        )

        assert hash(task) == hash(task2)
        assert hash(task) == hash(task2)

    def test_task_immutable_fields(self, task):
        """测试不可变字段"""
        created_at = task.created_at
        updated_at = task.updated_at

        # 尝试修改创建时间（应该失败）
        with pytest.raises(AttributeError):
            task.created_at = datetime.now(timezone.utc) + timedelta(days=1)

        # 验证创建时间未变
        assert task.created_at == created_at

        # 尝试修改其他时间戳（应该失败）
        with pytest.raises(AttributeError):
            task.updated_at = datetime.now(timezone.utc) + timedelta(days=1)

        assert task.updated_at == updated_at  # 应该失败

    def test_task_state_transitions(self, task):
        """测试状态转换逻辑"""
        # 初始状态 -> 进行中
        assert task.status == Status.PENDING
        task.start()
        assert task.status == Status.IN_PROGRESS
        assert task.started_at is not None

        # 进行中 -> 暂停
        time.sleep(0.001)
        task.pause()
        assert task.status == Status.PAUSED
        assert task.updated_at > task.started_at

        # 暂停 -> 进行中
        time.sleep(0.001)
        task.resume()
        assert task.status == Status.IN_PROGRESS
        assert task.updated_at >= task.started_at

        # 进行中 -> 完成
        time.sleep(0.001)
        task.complete()
        assert task.status == Status.COMPLETED
        assert task.completed_at is not None
        assert task.updated_at >= task.started_at

        # 尝试完成 -> 进行中（应该失败）
        with pytest.raises(ValueError):
            task.complete()

        # 进行中 -> 暂停
        task.pause()
        assert task.status == Status.PAUSED
        task.resume()
        assert task.updated_at >= task.paused_at

        # 尝试从非活动状态到任何状态（应该失败）
        with pytest.raises(ValueError):
            task.resume()

        # 完成 -> 非活动状态
        task.complete()

        assert task.status == Status.COMPLETED
        assert task.completed_at is not None
        assert task.updated_at >= task.created_at

    def test_task_properties_initialization(self, task):
        """测试属性初始化"""
        assert task.id is not None
        assert task.title is not None
        assert task.description is not None
        assert task.task_type is not None
        assert task.priority is not None
        assert task.status is not None
        assert task.tags == []
        assert task.computation_time is None
        assert task.error_message is None
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)
        # started_at, completed_at, deleted_at should be None for new tasks
        assert task.started_at is None
        assert task.completed_at is None
        assert task.deleted_at is None

    def test_task_edge_cases(self, task):
        """测试边界情况"""
        task = Task(id=uuid4(), title="")
        with pytest.raises(TaskValidationError):
            task.validate()

        task = Task(id=uuid4(), title="test", tags=["", "valid"])
        with pytest.raises(TaskValidationError):
            task.validate()

        task = Task(id=uuid4(), title="test", tags=["tag"] * 11)
        with pytest.raises(TaskValidationError):
            task.validate()

        task = Task(id=uuid4(), title="test", status=Status.PENDING)
        task.status = Status.COMPLETED  # 无效转换

        # 测试边界值
        max_title = "x" * 199
        task = Task(id=uuid4(), title=max_title, status=Status.PENDING)
        task.validate()  # This should not raise an error
        with pytest.raises(TaskValidationError):
            task.title = ""
            task.validate()
