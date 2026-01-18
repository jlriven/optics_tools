"""
计算结果实体
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID

from .result_type import ResultType


class ComputationResult:
    """计算结果实体"""
    
    def __init__(
        self,
        id: UUID,
        task_id: UUID,
        result_type: ResultType,
        data_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        computation_time: Optional[float] = None,
        rms_error: Optional[float] = None,
        pv_error: Optional[float] = None,
        strehl_ratio: Optional[float] = None,
        wavefront_plot: Optional[str] = None,
        intensity_plot: Optional[str] = None,
        phase_plot: Optional[str] = None,
        psf_plot: Optional[str] = None,
        wavefront_data: Optional[List[List[float]]] = None,
        intensity_data: Optional[List[List[float]]] = None,
        phase_data: Optional[List[List[float]]] = None
    ):
        self.id = id
        self.task_id = task_id
        self.result_type = result_type
        self.data_path = data_path
        self.metadata = metadata or {}
        self.created_at = created_at or datetime.utcnow()
        self.computation_time = computation_time
        self.rms_error = rms_error
        self.pv_error = pv_error
        self.strehl_ratio = strehl_ratio
        self.wavefront_plot = wavefront_plot
        self.intensity_plot = intensity_plot
        self.phase_plot = phase_plot
        self.psf_plot = psf_plot
        self.wavefront_data = wavefront_data
        self.intensity_data = intensity_data
        self.phase_data = phase_data
    
    def has_visual_data(self) -> bool:
        """是否包含可视化数据"""
        return any([
            self.wavefront_plot,
            self.intensity_plot,
            self.phase_plot,
            self.psf_plot
        ])
    
    def has_array_data(self) -> bool:
        """是否包含数组数据"""
        return any([
            self.wavefront_data,
            self.intensity_data,
            self.phase_data
        ])
    
    def get_visual_plots(self) -> Dict[str, Optional[str]]:
        """获取所有可视化图表"""
        return {
            "wavefront": self.wavefront_plot,
            "intensity": self.intensity_plot,
            "phase": self.phase_plot,
            "psf": self.psf_plot
        }
    
    def get_array_data(self) -> Dict[str, Optional[List[List[float]]]]:
        """获取所有数组数据"""
        return {
            "wavefront": self.wavefront_data,
            "intensity": self.intensity_data,
            "phase": self.phase_data
        }
    
    def update_metadata(self, metadata: Dict[str, Any]) -> None:
        """更新元数据"""
        self.metadata.update(metadata)
    
    def set_error_metrics(self, rms: Optional[float] = None, 
                         pv: Optional[float] = None, 
                         strehl: Optional[float] = None) -> None:
        """设置误差指标"""
        if rms is not None:
            self.rms_error = rms
        if pv is not None:
            self.pv_error = pv
        if strehl is not None:
            self.strehl_ratio = strehl
    
    def get_data_size(self) -> Optional[int]:
        """获取数据大小（近似）"""
        total_size = 0
        
        # 计算数组数据大小
        if self.wavefront_data:
            total_size += len(str(self.wavefront_data))
        if self.intensity_data:
            total_size += len(str(self.intensity_data))
        if self.phase_data:
            total_size += len(str(self.phase_data))
        
        # 计算图片数据大小
        if self.wavefront_plot:
            total_size += len(self.wavefront_plot)
        if self.intensity_plot:
            total_size += len(self.intensity_plot)
        if self.phase_plot:
            total_size += len(self.phase_plot)
        if self.psf_plot:
            total_size += len(self.psf_plot)
        
        return total_size if total_size > 0 else None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": str(self.id),
            "task_id": str(self.task_id),
            "result_type": self.result_type.value,
            "data_path": self.data_path,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "computation_time": self.computation_time,
            "rms_error": self.rms_error,
            "pv_error": self.pv_error,
            "strehl_ratio": self.strehl_ratio,
            "wavefront_plot": self.wavefront_plot,
            "intensity_plot": self.intensity_plot,
            "phase_plot": self.phase_plot,
            "psf_plot": self.psf_plot,
            "wavefront_data": self.wavefront_data,
            "intensity_data": self.intensity_data,
            "phase_data": self.phase_data
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ComputationResult':
        """从字典创建计算结果"""
        return cls(
            id=UUID(data["id"]),
            task_id=UUID(data["task_id"]),
            result_type=ResultType(data["result_type"]),
            data_path=data.get("data_path"),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            computation_time=data.get("computation_time"),
            rms_error=data.get("rms_error"),
            pv_error=data.get("pv_error"),
            strehl_ratio=data.get("strehl_ratio"),
            wavefront_plot=data.get("wavefront_plot"),
            intensity_plot=data.get("intensity_plot"),
            phase_plot=data.get("phase_plot"),
            psf_plot=data.get("psf_plot"),
            wavefront_data=data.get("wavefront_data"),
            intensity_data=data.get("intensity_data"),
            phase_data=data.get("phase_data")
        )
    
    def __str__(self) -> str:
        return f"ComputationResult(id={self.id}, task_id={self.task_id}, type={self.result_type.value})"
    
    def __repr__(self) -> str:
        return self.__str__()