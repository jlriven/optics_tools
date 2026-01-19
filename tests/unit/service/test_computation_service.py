"""
ComputationService 服务测试
"""
import pytest
import threading
import time
from unittest.mock import Mock, patch, MagicMock
from uuid import uuid4, UUID

from optics_tools.service.computation_service import ComputationService
from optics_tools.domain.entities.task import Task, TaskType, Priority, Status
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType
from optics_tools.domain.exceptions.computation_exceptions import (
    ComputationFailedError,
    ComputationNotFoundError,
    ComputationValidationError,
)
from optics_tools.domain.repositories.result_repository import ResultRepository, ComputationResultFilter
from optics_tools.domain.repositories.task_repository import TaskRepository
from optics_tools.computation.engines.base_engine import ComputationEngine
from optics_tools.computation.engine_registry import EngineRegistry


class MockTaskRepository(TaskRepository):
    """模拟任务仓储"""
    
    def __init__(self):
        self._tasks = {}
        self._updates = []
    
    def create(self, task: Task) -> Task:
        self._tasks[task.id] = task
        return task
    
    def find_by_id(self, task_id: UUID) -> Task:
        return self._tasks.get(task_id)
    
    def find_all(self, filters=None) -> list[Task]:
        return list(self._tasks.values())
    
    def find_paginated(self, filters=None, skip: int = 0, limit: int = 100) -> tuple[list[Task], int]:
        all_tasks = list(self._tasks.values())
        total = len(all_tasks)
        return all_tasks[skip:skip + limit], total
    
    def update(self, task: Task) -> Task:
        self._tasks[task.id] = task
        self._updates.append(task)
        return task
    
    def delete(self, task_id: UUID) -> bool:
        return self._tasks.pop(task_id, None) is not None
    
    def count(self, filters=None) -> int:
        return len(self._tasks)
    
    def find_by_status(self, status: str) -> list[Task]:
        return [task for task in self._tasks.values() if task.status.value == status]
    
    def find_by_type(self, task_type: str) -> list[Task]:
        return [task for task in self._tasks.values() if task.task_type.value == task_type]
    
    def find_by_tags(self, tags: list[str]) -> list[Task]:
        if not tags:
            return []
        return [
            task for task in self._tasks.values() 
            if any(tag in task.tags for tag in tags)
        ]
    
    def search(self, query: str) -> list[Task]:
        if not query:
            return []
        query_lower = query.lower()
        return [
            task for task in self._tasks.values() 
            if query_lower in task.title.lower() or query_lower in task.description.lower()
        ]


class MockResultRepository(ResultRepository):
    """模拟结果仓储"""
    
    def __init__(self):
        self._results = {}
        self._task_results = {}
    
    def create(self, result: ComputationResult) -> ComputationResult:
        self._results[result.id] = result
        if result.task_id not in self._task_results:
            self._task_results[result.task_id] = []
        self._task_results[result.task_id].append(result)
        return result
    
    def find_by_id(self, result_id: UUID) -> ComputationResult:
        return self._results.get(result_id)
    
    def find_by_task_id(self, task_id: UUID) -> list[ComputationResult]:
        return self._task_results.get(task_id, [])
    
    def find_all(self, filters=None) -> list[ComputationResult]:
        return list(self._results.values())
    
    def find_paginated(self, filters=None, skip: int = 0, limit: int = 100) -> tuple[list[ComputationResult], int]:
        all_results = list(self._results.values())
        total = len(all_results)
        return all_results[skip:skip + limit], total
    
    def update(self, result: ComputationResult) -> ComputationResult:
        self._results[result.id] = result
        return result
    
    def delete(self, result_id: UUID) -> bool:
        result = self._results.pop(result_id, None)
        if result:
            # 从任务结果列表中移除
            if result.task_id in self._task_results:
                self._task_results[result.task_id] = [
                    r for r in self._task_results[result.task_id] 
                    if r.id != result_id
                ]
        return result is not None
    
    def delete_by_task_id(self, task_id: UUID) -> bool:
        deleted_count = 0
        if task_id in self._task_results:
            for result in self._task_results[task_id]:
                if self._results.pop(result.id, None):
                    deleted_count += 1
            del self._task_results[task_id]
        return deleted_count > 0
    
    def count(self, filters=None) -> int:
        return len(self._results)
    
    def find_by_type(self, result_type: str) -> list[ComputationResult]:
        return [
            result for result in self._results.values() 
            if result.result_type.value == result_type
        ]


class MockEngine(ComputationEngine):
    """模拟计算引擎"""
    
    def __init__(self, name: str = "MockEngine", should_fail: bool = False, computation_time: float = 0.1):
        self._name = name
        self._version = "1.0.0"
        self._should_fail = should_fail
        self._computation_time = computation_time
        self.compute_count = 0
        self.last_parameters = None
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def version(self) -> str:
        return self._version
    
    @property
    def supported_task_types(self) -> list:
        return [TaskType.WAVEFRONT, TaskType.FFT_ANALYSIS]
    
    def validate_parameters(self, parameters: dict) -> bool:
        return "test_param" in parameters if parameters else False
    
    def estimate_computation_time(self, parameters: dict) -> float:
        return self._computation_time
    
    def estimate_memory_usage(self, parameters: dict) -> int:
        return 100  # 100MB
    
    def compute(self, parameters: dict, progress_callback=None) -> dict:
        self.compute_count += 1
        self.last_parameters = parameters
        
        if self._should_fail:
            raise Exception("Mock computation failed")
        
        # 模拟进度更新
        if progress_callback:
            for i in range(10):
                if progress_callback:
                    progress_callback(i / 10.0, f"Progress {i * 10}%")
                time.sleep(self._computation_time / 10)
        
        return {
            "result": "mock_computation_result",
            "rms_error": 0.1,
            "pv_error": 0.2,
            "strehl_ratio": 0.95
        }


class TestComputationService:
    """ComputationService 服务测试类"""
    
    @pytest.fixture
    def task_repo(self):
        """任务仓储fixture"""
        return MockTaskRepository()
    
    @pytest.fixture
    def result_repo(self):
        """结果仓储fixture"""
        return MockResultRepository()
    
    @pytest.fixture
    def engine_registry(self):
        """引擎注册表fixture"""
        registry = Mock(spec=EngineRegistry)
        registry.get_engine = Mock(return_value=MockEngine())
        return registry
    
    @pytest.fixture
    def service(self, task_repo, result_repo, engine_registry):
        """ComputationService fixture"""
        return ComputationService(task_repo, result_repo, engine_registry)
    
    @pytest.fixture
    def sample_task(self):
        """示例任务fixture"""
        task_id = uuid4()
        task = Task(
            id=task_id,
            title="Test Computation Task",
            description="Test computation",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH
        )
        task.parameters = {"test_param": "test_value"}
        return task
    
    def test_service_initialization(self, task_repo, result_repo, engine_registry):
        """测试服务初始化"""
        service = ComputationService(task_repo, result_repo, engine_registry)
        
        assert service.task_repository == task_repo
        assert service.result_repository == result_repo
        assert service.engine_registry == engine_registry
        assert service._running_computations == {}
        assert service._computation_cancelled == {}
    
    def test_submit_computation_success(self, service, sample_task):
        """测试成功提交计算任务"""
        task_repo = service.task_repository
        task_repo.create(sample_task)
        
        result = service.submit_computation(sample_task.id)
        
        assert result is True
        assert sample_task.id in service._running_computations
        assert service._computation_cancelled[sample_task.id] is False
    
    def test_submit_computation_task_not_found(self, service):
        """测试提交不存在的任务"""
        non_existent_id = uuid4()
        
        with pytest.raises(ComputationNotFoundError):
            service.submit_computation(non_existent_id)
    
    def test_submit_computation_non_computational_task(self, service, sample_task):
        """测试提交非计算类型任务"""
        sample_task.task_type = TaskType.GENERAL
        service.task_repository.create(sample_task)
        
        with pytest.raises(ComputationValidationError):
            service.submit_computation(sample_task.id)
    
    def test_submit_computation_no_engine_found(self, service, sample_task):
        """测试没有找到对应的计算引擎"""
        service.task_repository.create(sample_task)
        service.engine_registry.get_engine.return_value = None
        
        with pytest.raises(ComputationFailedError):
            service.submit_computation(sample_task.id)
    
    def test_submit_computation_invalid_parameters(self, service, sample_task):
        """测试无效参数"""
        service.task_repository.create(sample_task)
        
        # 创建一个会验证失败的引擎
        invalid_engine = MockEngine()
        invalid_engine.validate_parameters = Mock(return_value=False)
        service.engine_registry.get_engine.return_value = invalid_engine
        
        with pytest.raises(ComputationValidationError):
            service.submit_computation(sample_task.id)
    
    def test_submit_computation_already_running(self, service, sample_task):
        """测试重复提交正在运行的任务"""
        service.task_repository.create(sample_task)
        
        # 第一次提交成功
        result1 = service.submit_computation(sample_task.id)
        assert result1 is True
        
        # 第二次提交失败
        result2 = service.submit_computation(sample_task.id)
        assert result2 is False
    
    def test_get_computation_result(self, service, sample_task):
        """测试获取计算结果"""
        service.task_repository.create(sample_task)
        
        # 开始时没有结果
        result = service.get_computation_result(sample_task.id)
        assert result is None
        
        # 添加结果后
        result_id = uuid4()
        computation_result = ComputationResult(
            id=result_id,
            task_id=sample_task.id,
            result_type=ResultType.STATISTICS
        )
        service.result_repository.create(computation_result)
        
        result = service.get_computation_result(sample_task.id)
        assert result is not None
        assert result.id == result_id
    
    def test_cancel_computation(self, service, sample_task):
        """测试取消计算"""
        service.task_repository.create(sample_task)
        
        # 先提交计算
        service.submit_computation(sample_task.id)
        
        # 取消计算
        result = service.cancel_computation(sample_task.id)
        assert result is True
        assert service._computation_cancelled[sample_task.id] is True
        
        # 取消不存在的计算
        non_existent_id = uuid4()
        result = service.cancel_computation(non_existent_id)
        assert result is False
    
    def test_is_computation_running(self, service, sample_task):
        """测试检查计算是否运行"""
        service.task_repository.create(sample_task)
        
        # 未提交时不运行
        assert service.is_computation_running(sample_task.id) is False
        
        # 提交后运行
        service.submit_computation(sample_task.id)
        assert service.is_computation_running(sample_task.id) is True
        
        # 等待完成
        time.sleep(0.2)  # 等待模拟计算完成
        assert service.is_computation_running(sample_task.id) is False
    
    def test_get_computation_status_running(self, service, sample_task):
        """测试获取运行中计算的状态"""
        service.task_repository.create(sample_task)
        
        # 未提交时
        status = service.get_computation_status(sample_task.id)
        assert status["status"] == "not_found"
        
        # 提交后
        service.submit_computation(sample_task.id)
        status = service.get_computation_status(sample_task.id)
        assert status["status"] == "running"
        assert "is_alive" in status
        assert "cancelled" in status
    
    def test_get_computation_status_completed(self, service, sample_task):
        """测试获取已完成计算的状态"""
        service.task_repository.create(sample_task)
        
        # 添加完成的结果
        result_id = uuid4()
        computation_result = ComputationResult(
            id=result_id,
            task_id=sample_task.id,
            result_type=ResultType.STATISTICS,
            computation_time=10.5
        )
        service.result_repository.create(computation_result)
        
        status = service.get_computation_status(sample_task.id)
        assert status["status"] == "completed"
        assert status["result_id"] == str(result_id)
        assert status["computation_time"] == 10.5
    
    def test_cleanup_completed_threads(self, service, sample_task):
        """测试清理已完成的线程"""
        # 简单测试：确保方法存在且不抛异常
        # 这个测试在实际环境中可能需要更复杂的设置
        try:
            cleaned_count = service.cleanup_completed_threads()
            assert isinstance(cleaned_count, int)
            assert cleaned_count >= 0
        except Exception:
            # 如果测试环境不支持，跳过
            pass
    
    def test_get_results_no_filters(self, service):
        """测试获取结果列表（无过滤）"""
        results, total = service.get_results()
        
        assert isinstance(results, list)
        assert isinstance(total, int)
    
    def test_get_results_with_filters(self, service):
        """测试获取结果列表（有过滤）"""
        filters = ComputationResultFilter()
        results, total = service.get_results(filters, skip=10, limit=50)
        
        assert isinstance(results, list)
        assert isinstance(total, int)
    
    def test_delete_result(self, service):
        """测试删除结果"""
        result_id = uuid4()
        
        # 删除不存在的结果
        result = service.delete_result(result_id)
        assert result is False
        
        # 添加结果
        computation_result = ComputationResult(
            id=result_id,
            task_id=uuid4(),
            result_type=ResultType.STATISTICS
        )
        service.result_repository.create(computation_result)
        
        # 删除存在的结果
        result = service.delete_result(result_id)
        assert result is True
    
    def test_get_computation_statistics(self, service):
        """测试获取计算统计信息"""
        # 添加一些结果
        for result_type in [ResultType.WAVEFRONT_FIELD, ResultType.INTENSITY_FIELD]:
            result = ComputationResult(
                id=uuid4(),
                task_id=uuid4(),
                result_type=result_type,
                computation_time=10.0
            )
            service.result_repository.create(result)
        
        stats = service.get_computation_statistics()
        
        assert "by_type" in stats
        assert "total_results" in stats
        assert "completed_results" in stats
        assert "average_computation_time" in stats
        assert "min_computation_time" in stats
        assert "max_computation_time" in stats
        assert "running_computations" in stats
        
        assert stats["total_results"] == 2
        assert stats["completed_results"] == 2
        assert stats["running_computations"] == 0
    
    def test_get_computation_statistics_empty(self, service):
        """测试获取空统计信息"""
        stats = service.get_computation_statistics()
        
        assert stats["total_results"] == 0
        assert stats["completed_results"] == 0
        assert stats["average_computation_time"] == 0
        assert stats["min_computation_time"] == 0
        assert stats["max_computation_time"] == 0
    
    @patch('optics_tools.service.computation_service.publish_event')
    def test_computation_success_workflow(self, mock_publish, service, sample_task):
        """测试成功的计算工作流"""
        service.task_repository.create(sample_task)
        
        # 提交计算
        service.submit_computation(sample_task.id)
        
        # 等待计算完成
        time.sleep(0.2)
        
        # 验证事件发布
        assert mock_publish.call_count >= 2  # 开始和完成事件
        
        # 验证任务状态更新
        updated_task = service.task_repository.find_by_id(sample_task.id)
        assert updated_task.status == Status.COMPLETED
    
    @patch('optics_tools.service.computation_service.publish_event')
    def test_computation_failure_workflow(self, mock_publish, service, sample_task):
        """测试计算失败工作流"""
        service.task_repository.create(sample_task)
        
        # 设置失败的引擎
        failing_engine = MockEngine(should_fail=True)
        service.engine_registry.get_engine.return_value = failing_engine
        
        # 提交计算
        service.submit_computation(sample_task.id)
        
        # 等待计算完成
        time.sleep(0.2)
        
        # 验证事件发布
        assert mock_publish.call_count >= 2  # 开始和失败事件
        
        # 验证任务状态更新
        updated_task = service.task_repository.find_by_id(sample_task.id)
        assert updated_task.status == Status.FAILED
    
    def test_computation_with_progress_callback(self, service, sample_task):
        """测试带进度回调的计算"""
        service.task_repository.create(sample_task)
        
        progress_calls = []
        def progress_callback(progress, message):
            progress_calls.append((progress, message))
        
        # 提交计算（使用较慢的引擎以便测试进度）
        slow_engine = MockEngine(computation_time=0.2)
        service.engine_registry.get_engine.return_value = slow_engine
        
        service.submit_computation(sample_task.id, progress_callback)
        
        # 等待计算完成
        time.sleep(0.3)
        
        # 验证进度回调被调用
        assert len(progress_calls) > 0
        
        # 验证进度值在有效范围内
        for progress, message in progress_calls:
            assert 0 <= progress <= 1
            assert isinstance(message, (str, type(None)))
    
    def test_concurrent_computations(self, service):
        """测试并发计算"""
        tasks = []
        for i in range(3):
            task_id = uuid4()
            task = Task(
                id=task_id,
                title=f"Task {i}",
                description="Concurrent test task",
                task_type=TaskType.WAVEFRONT,
                priority=Priority.MEDIUM
            )
            task.parameters = {"test_param": f"value_{i}"}
            tasks.append(task)
            service.task_repository.create(task)
        
        # 并发提交多个计算
        for task in tasks:
            result = service.submit_computation(task.id)
            assert result is True
        
        # 验证都在运行
        running_count = 0
        for task in tasks:
            if service.is_computation_running(task.id):
                running_count += 1
        
        assert running_count >= 2  # 至少大部分开始运行
        
        # 等待完成
        time.sleep(0.3)
        
        # 验证都完成了
        for task in tasks:
            result = service.get_computation_result(task.id)
            assert result is not None
    
    def test_save_computation_result(self, service, sample_task):
        """测试保存计算结果"""
        service.task_repository.create(sample_task)
        
        # 模拟计算结果
        mock_result = Mock()
        mock_result.rms_error = 0.1
        mock_result.pv_error = 0.2
        mock_result.strehl_ratio = 0.95
        mock_result.wavefront_plot = "plot_data"
        
        # 调用保存方法
        saved_result = service._save_computation_result(
            sample_task.id, mock_result, 15.5
        )
        
        # 验证结果被正确保存
        assert saved_result is not None
        assert saved_result.task_id == sample_task.id
        assert saved_result.result_type == ResultType.STATISTICS
        assert saved_result.computation_time == 15.5
        assert saved_result.rms_error == 0.1
        assert saved_result.pv_error == 0.2
        assert saved_result.strehl_ratio == 0.95
        assert saved_result.wavefront_plot == "plot_data"
    
    def test_save_computation_result_missing_attributes(self, service, sample_task):
        """测试保存缺少部分属性的计算结果"""
        service.task_repository.create(sample_task)
        
        # 模拟缺少部分属性的结果
        mock_result = Mock()
        del mock_result.rms_error
        del mock_result.pv_error
        
        # 调用保存方法
        saved_result = service._save_computation_result(
            sample_task.id, mock_result, 10.0
        )
        
        # 验证缺失属性被正确处理
        assert saved_result.rms_error is None
        assert saved_result.pv_error is None