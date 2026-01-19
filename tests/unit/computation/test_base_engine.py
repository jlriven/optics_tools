"""
计算引擎基类测试
"""
import pytest
from unittest.mock import MagicMock, patch
from typing import List, Dict, Any
from optics_tools.computation.engines.base_engine import ComputationEngine
from optics_tools.domain.entities.task_type import TaskType


class TestComputationEngine:
    """计算引擎基类测试"""

    def test_engine_interface(self):
        """测试引擎接口"""
        # 创建一个符合接口的模拟引擎
        class MockEngine(ComputationEngine):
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
                return {"result": "mock_computation", "status": "completed"}
        
        engine = MockEngine()
        
        # 测试接口属性
        assert engine.name == "Mock Engine"
        assert engine.version == "1.0.0"
        assert TaskType.GENERAL in engine.supported_task_types
        
        # 测试接口方法
        assert engine.validate_parameters({"test": "param"})
        result = engine.compute({"test": "param"})
        assert result["result"] == "mock_computation"

    def test_engine_abstract_methods(self):
        """测试引擎抽象方法需要被重写"""
        # 不能直接实例化抽象类
        with pytest.raises(TypeError):
            ComputationEngine()
        
        # 子类必须实现compute方法
        class IncompleteEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Incomplete"
        
        with pytest.raises(TypeError):
            IncompleteEngine().compute({})

    def test_engine_compute_signature(self):
        """测试compute方法签名"""
        # 创建实现引擎的子类
        class TestEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Test Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                return {"test": "result"}
        
        engine = TestEngine()
        
        # 测试基本调用
        result = engine.compute({"param": "value"})
        assert result["test"] == "result"
        
        # 测试带进度回调的调用
        callback_calls = []
        def test_callback(progress):
            callback_calls.append(progress)
        
        engine.compute({"param": "value"}, progress_callback=test_callback)
        # 注意：基类实现可能不调用回调，这取决于具体实现

    def test_engine_progress_callback(self):
        """测试进度回调处理"""
        # 测试进度回调函数
        progress_updates = []

        def capture_progress(progress):
            progress_updates.append(progress)

        # 模拟引擎使用回调
        class TestEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Test Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                if progress_callback:
                    progress_callback(0.1)
                    progress_callback(0.5)
                    progress_callback(1.0)
                return {"result": "done"}
        
        engine = TestEngine()
        result = engine.compute({}, progress_callback=capture_progress)
        
        # 验证进度更新
        assert len(progress_updates) == 3
        assert progress_updates[0] == 0.1
        assert progress_updates[1] == 0.5
        assert progress_updates[2] == 1.0

    def test_engine_error_handling(self):
        """测试引擎错误处理"""
        class TestEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Test Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                if parameters.get("should_fail"):
                    raise ValueError("Test error")
                return {"result": "success"}
        
        engine = TestEngine()
        
        # 成功情况
        result = engine.compute({"normal": "param"})
        assert result["result"] == "success"
        
        # 失败情况
        with pytest.raises(ValueError, match="Test error"):
            engine.compute({"should_fail": True})

    def test_engine_parameter_validation(self):
        """测试参数验证"""
        class ValidationEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Validation Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                if not parameters.get("required_param"):
                    raise ValueError("Missing required parameter")
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                self.validate_parameters(parameters)
                return {"validated": parameters}
        
        engine = ValidationEngine()
        
        # 有效参数
        result = engine.compute({"required_param": "value"})
        assert result["validated"]["required_param"] == "value"
        
        # 无效参数
        with pytest.raises(ValueError, match="Missing required parameter"):
            engine.compute({"other_param": "value"})

    @pytest.fixture
    def mock_parameters(self):
        """模拟计算参数"""
        return {
            "wavelength": 632.8,
            "aperture_diameter": 10.0,
            "grid_size": 512,
            "zernike_coefficients": [0.1, -0.05, 0.02],
            "focal_length": 100.0
        }

    def test_engine_with_complex_parameters(self, mock_parameters):
        """测试复杂参数处理"""
        class ComplexEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Complex Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                # 处理复杂的光学参数
                wavelength = parameters.get("wavelength", 550.0)
                aperture = parameters.get("aperture_diameter", 8.0)
                grid_size = parameters.get("grid_size", 256)

                # 验证参数范围
                if not (400 <= wavelength <= 800):
                    raise ValueError("Wavelength out of range")
                if not (1.0 <= aperture <= 20.0):
                    raise ValueError("Aperture out of range")
                if not (64 <= grid_size <= 1024):
                    raise ValueError("Grid size out of range")

                return {
                    "wavelength": wavelength,
                    "aperture": aperture,
                    "grid_size": grid_size,
                    "computed": True
                }
        
        engine = ComplexEngine()
        result = engine.compute(mock_parameters)
        
        assert result["computed"] is True
        assert result["wavelength"] == 632.8
        assert result["aperture"] == 10.0

    def test_engine_async_computation(self):
        """测试异步计算接口"""
        # 基类不强制同步，但可以测试接口
        class AsyncEngine(ComputationEngine):
            @property
            def name(self) -> str:
                return "Async Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                return {"async": True, "result": "computed"}
        
        engine = AsyncEngine()
        result = engine.compute({})
        
        assert result["async"] is True

    def test_engine_caching(self):
        """测试结果缓存"""
        class CachingEngine(ComputationEngine):
            def __init__(self):
                self._cache = {}
                self._compute_count = 0

            @property
            def name(self) -> str:
                return "Caching Engine"

            @property
            def version(self) -> str:
                return "1.0.0"

            @property
            def supported_task_types(self) -> List[TaskType]:
                return [TaskType.GENERAL]

            def validate_parameters(self, parameters):
                return True

            def estimate_computation_time(self, parameters):
                return 1.0

            def estimate_memory_usage(self, parameters):
                return 100

            def compute(self, parameters, progress_callback=None):
                # 生成缓存键
                cache_key = str(sorted(parameters.items()))

                # 检查缓存
                if cache_key in self._cache:
                    return self._cache[cache_key]

                # 只有在缓存未命中时才增加计数
                self._compute_count += 1

                # 模拟计算
                result = {
                    "parameters": parameters,
                    "cache_key": cache_key,
                    "compute_count": self._compute_count
                }

                # 缓存结果
                self._cache[cache_key] = result

                return result
        
        engine = CachingEngine()
        params1 = {"test": "param"}
        params2 = {"test": "param2"}
        params3 = {"different": "param"}
        
        # 第一次调用
        result1 = engine.compute(params1)
        assert result1["compute_count"] == 1
        
        # 第二次调用相同参数（应该使用缓存）
        result2 = engine.compute(params1)
        assert result2["compute_count"] == 1
        assert result2["cache_key"] == result1["cache_key"]
        
        # 第三次调用不同参数
        result3 = engine.compute(params2)
        assert result3["compute_count"] == 2
        assert result3["cache_key"] != result1["cache_key"]
        
        # 第四次调用第三种参数
        result4 = engine.compute(params3)
        assert result4["compute_count"] == 3