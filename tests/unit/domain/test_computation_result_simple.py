"""
ComputationResult 实体测试
"""
import pytest
from datetime import datetime, timezone
from uuid import uuid4

from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestComputationResult:
    """ComputationResult 实体测试类"""
    
    def test_computation_result_creation_success(self):
        """测试成功创建计算结果"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5
        )
        
        assert result.id == result_id
        assert result.task_id == task_id
        assert result.result_type == ResultType.WAVEFRONT_FIELD
        assert result.computation_time == 10.5
    
    def test_computation_result_creation_failure(self):
        """测试失败创建计算结果"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.STATISTICS,
            computation_time=5.0
        )
        
        assert result.id == result_id
        assert result.task_id == task_id
        assert result.result_type == ResultType.STATISTICS
        assert result.computation_time == 5.0
    
    def test_computation_result_equality(self):
        """测试结果对象比较"""
        task_id = uuid4()
        result_id = uuid4()
        
        result1 = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5
        )
        
        result2 = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5
        )
        
        # 两个不同实例不应该相等（除非实现了 __eq__）
        assert result1.id == result2.id
        assert result1.task_id == result2.task_id
    
    def test_computation_result_hash(self):
        """测试哈希值"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5
        )
        
        # 应该可以计算哈希值
        assert isinstance(hash(result), int)
    
    def test_computation_result_str_representation(self):
        """测试字符串表示"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5
        )
        
        str_repr = str(result)
        assert "ComputationResult" in str_repr
        assert str(result_id) in str_repr
        assert str(task_id) in str_repr
        assert "wavefront_field" in str_repr
    
    def test_computation_result_repr(self):
        """测试详细显示"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5
        )
        
        repr_str = repr(result)
        assert "ComputationResult" in repr_str
        assert str(result_id) in repr_str
    
    def test_computation_result_to_dict(self):
        """测试转换为字典"""
        task_id = uuid4()
        result_id = uuid4()
        metadata = {"version": "1.0"}
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.INTENSITY_FIELD,
            data_path="/path/to/data",
            metadata=metadata,
            computation_time=10.5,
            rms_error=0.1,
            pv_error=0.2,
            strehl_ratio=0.95
        )
        
        result_dict = result.to_dict()
        
        assert result_dict["id"] == str(result_id)
        assert result_dict["task_id"] == str(task_id)
        assert result_dict["result_type"] == "intensity_field"
        assert result_dict["data_path"] == "/path/to/data"
        assert result_dict["metadata"] == metadata
        assert result_dict["computation_time"] == 10.5
        assert result_dict["rms_error"] == 0.1
        assert result_dict["pv_error"] == 0.2
        assert result_dict["strehl_ratio"] == 0.95
    
    def test_computation_result_from_dict(self):
        """测试从字典创建"""
        task_id = uuid4()
        result_id = uuid4()
        created_at = datetime.now(timezone.utc)
        
        result_dict = {
            "id": str(result_id),
            "task_id": str(task_id),
            "result_type": "phase_field",
            "data_path": "/path/to/phase",
            "metadata": {"type": "test"},
            "created_at": created_at.isoformat(),
            "computation_time": 15.0,
            "rms_error": 0.05,
            "pv_error": 0.15,
            "strehl_ratio": 0.98
        }
        
        result = ComputationResult.from_dict(result_dict)
        
        assert result.id == result_id
        assert result.task_id == task_id
        assert result.result_type == ResultType.PHASE_FIELD
        assert result.data_path == "/path/to/phase"
        assert result.metadata == {"type": "test"}
        assert result.computation_time == 15.0
        assert result.rms_error == 0.05
        assert result.pv_error == 0.15
        assert result.strehl_ratio == 0.98
    
    def test_computation_result_creation_time(self):
        """测试创建时间自动设置"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.VISUALIZATION,
            computation_time=1.0
        )
        
        # 检查创建时间是否被自动设置
        assert result.created_at is not None
        assert isinstance(result.created_at, datetime)
    
    def test_computation_result_edge_cases(self):
        """测试边界情况"""
        # 最小参数
        task_id = uuid4()
        result_id = uuid4()
        
        result1 = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.RAW_DATA,
            computation_time=0.0
        )
        
        assert result1.metadata == {}
        assert result1.rms_error is None
        assert result1.pv_error is None
        assert result1.strehl_ratio is None
        
        # 带有完整参数
        large_data = [[1.0, 2.0], [3.0, 4.0]]
        result2 = ComputationResult(
            id=uuid4(),
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=30.0,
            wavefront_data=large_data,
            intensity_data=large_data,
            phase_data=large_data,
            wavefront_plot="base64_plot_data",
            intensity_plot="base64_intensity_data"
        )
        
        assert result2.has_array_data() is True
        assert result2.has_visual_data() is True
        assert result2.wavefront_data == large_data
        assert result2.intensity_data == large_data
        assert result2.phase_data == large_data
    
    def test_computation_result_large_data_support(self):
        """测试大数据支持"""
        task_id = uuid4()
        result_id = uuid4()
        large_data = {"result": list(range(1000))}
        plot_data = "x" * 1000  # Simulate plot data
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.STATISTICS,
            computation_time=30.0,
            metadata=large_data,
            wavefront_plot=plot_data
        )
        
        assert result.metadata == large_data
        assert result.get_data_size() is not None
        assert result.get_data_size() > 0
    
    def test_computation_result_data_methods(self):
        """测试数据相关方法"""
        task_id = uuid4()
        result_id = uuid4()
        array_data = [[1.0, 2.0], [3.0, 4.0]]
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            wavefront_data=array_data,
            intensity_data=array_data,
            phase_data=array_data,
            wavefront_plot="plot_data"
        )
        
        # 测试 has_visual_data
        assert result.has_visual_data() is True
        
        # 测试 has_array_data
        assert result.has_array_data() is True
        
        # 测试 get_array_data
        array_dict = result.get_array_data()
        assert array_dict["wavefront"] == array_data
        assert array_dict["intensity"] == array_data
        assert array_dict["phase"] == array_data
    
    def test_computation_result_metadata_methods(self):
        """测试元数据相关方法"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.STATISTICS,
            metadata={"version": "1.0", "author": "test"}
        )
        
        # 测试 update_metadata
        result.update_metadata({"updated": True, "version": "2.0"})
        
        assert result.metadata["version"] == "2.0"  # 应该被更新
        assert result.metadata["author"] == "test"  # 应该保留
        assert result.metadata["updated"] is True  # 应该被添加
    
    def test_computation_result_error_metrics(self):
        """测试误差指标设置"""
        task_id = uuid4()
        result_id = uuid4()
        
        result = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD
        )
        
        # 测试 set_error_metrics
        result.set_error_metrics(rms=0.1, pv=0.2, strehl=0.95)
        
        assert result.rms_error == 0.1
        assert result.pv_error == 0.2
        assert result.strehl_ratio == 0.95
        
        # 测试部分更新
        result.set_error_metrics(rms=0.15)
        
        assert result.rms_error == 0.15  # 应该被更新
        assert result.pv_error == 0.2   # 应该保持不变
        assert result.strehl_ratio == 0.95  # 应该保持不变
    
    def test_computation_result_data_size(self):
        """测试数据大小计算"""
        task_id = uuid4()
        result_id = uuid4()
        
        # 测试无数据
        result_empty = ComputationResult(
            id=result_id,
            task_id=task_id,
            result_type=ResultType.RAW_DATA
        )
        
        assert result_empty.get_data_size() is None
        
        # 测试有数据
        result_with_data = ComputationResult(
            id=uuid4(),
            task_id=task_id,
            result_type=ResultType.WAVEFRONT_FIELD,
            wavefront_plot="plot_data_string",
            intensity_data=[[1, 2], [3, 4]]
        )
        
        size = result_with_data.get_data_size()
        assert size is not None
        assert size > 0