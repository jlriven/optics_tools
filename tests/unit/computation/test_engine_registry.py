"""
计算引擎注册表测试
"""

import pytest
from unittest.mock import Mock
from typing import Dict, Any, List

from optics_tools.computation.engine_registry import (
    EngineRegistry,
    get_engine_registry,
    register_engine,
)
from optics_tools.computation.engines.base_engine import ComputationEngine
from optics_tools.domain.entities.task_type import TaskType
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType
from uuid import uuid4
from datetime import datetime


class MockComputationEngine(ComputationEngine):
    """模拟计算引擎"""

    @property
    def name(self) -> str:
        return "Mock Engine"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def supported_task_types(self) -> List[TaskType]:
        return [TaskType.GENERAL, TaskType.WAVEFRONT]

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """验证计算参数"""
        return True

    def estimate_computation_time(self, parameters: Dict[str, Any]) -> float:
        """估算计算时间（秒）"""
        return 1.0

    def estimate_memory_usage(self, parameters: Dict[str, Any]) -> int:
        """估算内存使用量（MB）"""
        return 100

    def compute(self, parameters, progress_callback=None):
        return ComputationResult(
            id=uuid4(),
            task_id=uuid4(),
            result_type=ResultType.WAVEFRONT_FIELD,
            metadata={"result": "mock_result", "status": "completed"},
            created_at=datetime.now(),
            computation_time=1.0,
        )


class TestEngineRegistry:
    """EngineRegistry测试类"""

    @pytest.fixture
    def registry(self):
        """创建引擎注册表实例"""
        return EngineRegistry()

    @pytest.fixture
    def mock_engine(self):
        """创建模拟引擎"""
        return MockComputationEngine()

    def test_register_engine(self, registry, mock_engine):
        """测试注册引擎"""
        registry.register_engine(TaskType.WAVEFRONT, mock_engine)

        assert TaskType.WAVEFRONT in registry._engines
        assert registry._engines[TaskType.WAVEFRONT] is mock_engine

    def test_get_engine_success(self, registry, mock_engine):
        """测试成功获取引擎"""
        registry.register_engine(TaskType.WAVEFRONT, mock_engine)

        retrieved_engine = registry.get_engine(TaskType.WAVEFRONT)
        assert retrieved_engine is mock_engine

    def test_get_engine_not_found(self, registry):
        """测试获取不存在的引擎"""
        retrieved_engine = registry.get_engine(TaskType.WAVEFRONT)
        assert retrieved_engine is None

    def test_get_supported_types(self, registry, mock_engine):
        """测试获取支持的类型"""
        registry.register_engine(TaskType.WAVEFRONT, mock_engine)
        registry.register_engine(TaskType.RAY_TRACING, mock_engine)

        supported_types = registry.get_supported_types()

        assert TaskType.WAVEFRONT in supported_types
        assert TaskType.RAY_TRACING in supported_types
        assert len(supported_types) == 2

    def test_remove_engine(self, registry, mock_engine):
        """测试移除引擎"""
        registry.register_engine(TaskType.WAVEFRONT, mock_engine)

        # Remove existing engine
        result = registry.remove_engine(TaskType.WAVEFRONT)
        assert result is True
        assert TaskType.WAVEFRONT not in registry._engines

        # Remove non-existent engine
        result = registry.remove_engine(TaskType.RAY_TRACING)
        assert result is False

    def test_list_engines(self, registry, mock_engine):
        """测试列出所有引擎"""
        engine1 = MockComputationEngine()
        engine2 = MockComputationEngine()

        registry.register_engine(TaskType.WAVEFRONT, engine1)
        registry.register_engine(TaskType.RAY_TRACING, engine2)

        engines = registry.list_engines()

        assert len(engines) == 2
        assert engines[TaskType.WAVEFRONT] is engine1
        assert engines[TaskType.RAY_TRACING] is engine2

        # Verify it's a copy (modifying shouldn't affect original)
        engines.clear()
        assert len(registry._engines) == 2


class TestGlobalRegistryFunctions:
    """全局注册表函数测试"""

    def test_get_engine_registry_singleton(self):
        """测试获取全局注册表单例"""
        registry1 = get_engine_registry()
        registry2 = get_engine_registry()

        assert registry1 is registry2

    def test_register_engine_convenience_function(self):
        """测试注册引擎的便捷函数"""
        mock_engine = MockComputationEngine()

        register_engine(TaskType.WAVEFRONT, mock_engine)

        registry = get_engine_registry()
        retrieved_engine = registry.get_engine(TaskType.WAVEFRONT)
        assert retrieved_engine is mock_engine


class TestComputationEngineBase:
    """计算引擎基类测试"""

    def test_engine_interface(self):
        """测试引擎接口"""
        engine = MockComputationEngine()

        assert engine.name == "Mock Engine"
        assert hasattr(engine, "compute")
        assert callable(engine.compute)

    def test_compute_with_parameters(self):
        """测试计算参数"""
        engine = MockComputationEngine()

        parameters = {"wavelength": 632.8, "aperture_diameter": 10.0, "grid_size": 512}

        result = engine.compute(parameters)

        assert result.metadata["result"] == "mock_result"
        assert result.metadata["status"] == "completed"

    def test_compute_with_progress_callback(self):
        """测试带进度回调的计算"""
        engine = MockComputationEngine()

        progress_calls = []

        def progress_callback(progress):
            progress_calls.append(progress)

        engine.compute({}, progress_callback=progress_callback)

        # Mock engine doesn't call progress callback, but real engines should
        assert len(progress_calls) == 0
