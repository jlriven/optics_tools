"""
数据库模型测试
"""
import pytest
import json
from uuid import uuid4
from datetime import datetime
from optics_tools.infrastructure.database.models import (
    TaskTable, ComputationResultTable, Priority, Status, TaskType, ResultType
)


class TestTaskTable:
    """任务表模型测试"""

    def test_task_table_creation(self):
        """测试任务表创建"""
        task = TaskTable(
            title="Test Task",
            description="A test task",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.PENDING
        )

        assert task.title == "Test Task"
        assert task.description == "A test task"
        assert task.task_type == TaskType.WAVEFRONT
        assert task.priority == Priority.HIGH
        assert task.status == Status.PENDING
        assert task.id is not None  # Should be auto-generated

    def test_task_table_defaults(self):
        """测试任务表默认值"""
        task = TaskTable(title="Test Task")

        assert task.task_type == TaskType.GENERAL
        assert task.priority == Priority.MEDIUM
        assert task.status == Status.PENDING
        assert task.tags is None
        assert task.parameters is None
        assert task.results is None

    def test_tags_json_methods(self):
        """测试标签JSON方法"""
        task = TaskTable(title="Test Task")

        # 测试设置标签列表
        tags = ["tag1", "tag2", "tag3"]
        task.set_tags_list(tags)

        # 验证标签被正确序列化
        assert task.tags is not None
        assert json.loads(task.tags) == tags

        # 测试获取标签列表
        retrieved_tags = task.get_tags_list()
        assert retrieved_tags == tags

        # 测试空标签列表
        task.set_tags_list([])
        assert task.tags is None  # Empty list is stored as None
        assert task.get_tags_list() == []

        # 测试None标签
        task.set_tags_list(None)
        assert task.tags is None
        assert task.get_tags_list() == []

    def test_parameters_json_methods(self):
        """测试参数JSON方法"""
        task = TaskTable(title="Test Task")

        # 测试设置参数字典
        params = {"wavelength": 632.8, "grid_size": 512}
        task.set_parameters_dict(params)

        # 验证参数被正确序列化
        assert task.parameters is not None
        assert json.loads(task.parameters) == params

        # 测试获取参数字典
        retrieved_params = task.get_parameters_dict()
        assert retrieved_params == params

        # 测试空参数字典
        task.set_parameters_dict({})
        assert task.parameters is None  # Empty dict is stored as None
        assert task.get_parameters_dict() == {}

        # 测试None参数
        task.set_parameters_dict(None)
        assert task.parameters is None
        assert task.get_parameters_dict() == {}

    def test_results_json_methods(self):
        """测试结果JSON方法"""
        task = TaskTable(title="Test Task")

        # 测试设置结果字典
        results = {"rms_error": 0.1, "pv_error": 0.5}
        task.set_results_dict(results)

        # 验证结果被正确序列化
        assert task.results is not None
        assert json.loads(task.results) == results

        # 测试获取结果字典
        retrieved_results = task.get_results_dict()
        assert retrieved_results == results

        # 测试空结果字典
        task.set_results_dict({})
        assert task.results is None  # Empty dict is stored as None
        assert task.get_results_dict() == {}

        # 测试None结果
        task.set_results_dict(None)
        assert task.results is None
        assert task.get_results_dict() == {}

    def test_metadata_json_methods(self):
        """测试元数据JSON方法"""
        task = TaskTable(title="Test Task")

        # 测试设置元数据字典
        metadata = {"algorithm": "FFT", "version": "1.0"}
        task.set_metadata_dict(metadata)

        # 验证元数据被正确序列化
        assert task.task_metadata is not None
        assert json.loads(task.task_metadata) == metadata

        # 测试获取元数据字典
        retrieved_metadata = task.get_metadata_dict()
        assert retrieved_metadata == metadata

        # 测试空元数据字典
        task.set_metadata_dict({})
        assert task.task_metadata is None  # Empty dict is stored as None
        assert task.get_metadata_dict() == {}

        # 测试None元数据
        task.set_metadata_dict(None)
        assert task.task_metadata is None
        assert task.get_metadata_dict() == {}

    def test_json_error_handling(self):
        """测试JSON错误处理"""
        task = TaskTable(title="Test Task")

        # 设置无效的JSON字符串
        task.tags = "invalid json"
        task.parameters = "invalid json"
        task.results = "invalid json"
        task.task_metadata = "invalid json"

        # 应该返回空列表/字典而不是抛出异常
        assert task.get_tags_list() == []
        assert task.get_parameters_dict() == {}
        assert task.get_results_dict() == {}
        assert task.get_metadata_dict() == {}

    def test_task_table_with_all_fields(self):
        """测试包含所有字段的任务表"""
        task_id = uuid4()
        created_at = datetime.now()
        due_date = datetime.now()

        task = TaskTable(
            id=task_id,
            title="Complete Test Task",
            description="A complete test task with all fields",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.IN_PROGRESS,
            created_at=created_at,
            due_date=due_date,
            computation_time=2.5,
            error_message="Test error",
        )

        assert task.id == task_id
        assert task.title == "Complete Test Task"
        assert task.status == Status.IN_PROGRESS
        assert task.computation_time == 2.5
        assert task.error_message == "Test error"


class TestComputationResultTable:
    """计算结果表模型测试"""

    def test_computation_result_table_creation(self):
        """测试计算结果表创建"""
        task_id = uuid4()
        result = ComputationResultTable(
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            data_path="/path/to/data.npy",
            computation_time=1.5,
            rms_error=0.1,
            pv_error=0.5,
            strehl_ratio=0.85
        )

        assert result.task_id == task_id
        assert result.result_type == ResultType.WAVEFRONT_FIELD
        assert result.data_path == "/path/to/data.npy"
        assert result.computation_time == 1.5
        assert result.rms_error == 0.1
        assert result.pv_error == 0.5
        assert result.strehl_ratio == 0.85
        assert result.id is not None  # Should be auto-generated

    def test_computation_result_table_defaults(self):
        """测试计算结果表默认值"""
        task_id = uuid4()
        result = ComputationResultTable(
            task_id=task_id,
            result_type=ResultType.STATISTICS
        )

        assert result.task_id == task_id
        assert result.result_type == ResultType.STATISTICS
        assert result.data_path is None
        assert result.task_metadata is None
        assert result.computation_time is None
        assert result.rms_error is None
        assert result.pv_error is None
        assert result.strehl_ratio is None

    def test_computation_result_table_metadata(self):
        """测试计算结果表元数据"""
        task_id = uuid4()
        metadata = {"algorithm": "FFT", "grid_size": 512}

        result = ComputationResultTable(
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            task_metadata=json.dumps(metadata)
        )

        assert result.task_id == task_id
        assert result.task_metadata == json.dumps(metadata)

    def test_result_table_with_statistics(self):
        """测试包含统计信息的计算结果表"""
        task_id = uuid4()

        result = ComputationResultTable(
            task_id=task_id,
            result_type=ResultType.STATISTICS,
            computation_time=2.3,
            rms_error=0.05,
            pv_error=0.2,
            strehl_ratio=0.95
        )

        assert result.computation_time == 2.3
        assert result.rms_error == 0.05
        assert result.pv_error == 0.2
        assert result.strehl_ratio == 0.95


class TestEnums:
    """枚举类测试"""

    def test_priority_enum(self):
        """测试优先级枚举"""
        assert Priority.LOW == "low"
        assert Priority.MEDIUM == "medium"
        assert Priority.HIGH == "high"

        # 测试枚举值
        assert Priority.LOW.value == "low"
        assert Priority.MEDIUM.value == "medium"
        assert Priority.HIGH.value == "high"

    def test_status_enum(self):
        """测试状态枚举"""
        assert Status.PENDING == "pending"
        assert Status.IN_PROGRESS == "in_progress"
        assert Status.PAUSED == "paused"
        assert Status.COMPLETED == "completed"
        assert Status.CANCELLED == "cancelled"
        assert Status.FAILED == "failed"

    def test_task_type_enum(self):
        """测试任务类型枚举"""
        assert TaskType.GENERAL == "general"
        assert TaskType.SCIENTIFIC == "scientific"
        assert TaskType.WAVEFRONT == "wavefront"
        assert TaskType.RAY_TRACING == "ray_tracing"
        assert TaskType.FFT_ANALYSIS == "fft_analysis"

    def test_result_type_enum(self):
        """测试结果类型枚举"""
        assert ResultType.WAVEFRONT_FIELD == "wavefront_field"
        assert ResultType.INTENSITY_FIELD == "intensity_field"
        assert ResultType.PHASE_FIELD == "phase_field"
        assert ResultType.STATISTICS == "statistics"
        assert ResultType.VISUALIZATION == "visualization"
        assert ResultType.RAW_DATA == "raw_data"

    def test_enum_iteration(self):
        """测试枚举迭代"""
        # 测试优先级枚举
        priorities = list(Priority)
        assert len(priorities) == 3
        assert Priority.LOW in priorities
        assert Priority.MEDIUM in priorities
        assert Priority.HIGH in priorities

        # 测试状态枚举
        statuses = list(Status)
        assert len(statuses) == 6
        assert Status.PENDING in statuses
        assert Status.COMPLETED in statuses

        # 测试任务类型枚举
        task_types = list(TaskType)
        assert len(task_types) == 5
        assert TaskType.WAVEFRONT in task_types

        # 测试结果类型枚举
        result_types = list(ResultType)
        assert len(result_types) == 6
        assert ResultType.STATISTICS in result_types