"""
波前计算结果模型
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID


class WavefrontResult(BaseModel):
    """波前计算结果模型"""
    
    # 基础信息
    task_id: Optional[UUID] = Field(default=None, description="任务ID")
    computation_time: float = Field(description="计算耗时(秒)")
    success: bool = Field(description="计算是否成功")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    
    # 统计信息
    rms_error: Optional[float] = Field(default=None, description="RMS误差")
    pv_error: Optional[float] = Field(default=None, description="PV误差")
    strehl_ratio: Optional[float] = Field(default=None, description="Strehl比")
    
    # 像差分析
    zernike_decomposition: Optional[List[float]] = Field(default=None, description="Zernike分解")
    aberration_contributions: Optional[Dict[str, float]] = Field(default=None, description="像差贡献")
    
    # 可视化数据 (base64编码)
    wavefront_plot: Optional[str] = Field(default=None, description="波前图")
    intensity_plot: Optional[str] = Field(default=None, description="强度图")
    phase_plot: Optional[str] = Field(default=None, description="相位图")
    psf_plot: Optional[str] = Field(default=None, description="PSF图")
    
    # 数组数据
    wavefront_data: Optional[List[List[float]]] = Field(default=None, description="波前场数据")
    intensity_data: Optional[List[List[float]]] = Field(default=None, description="强度场数据")
    phase_data: Optional[List[List[float]]] = Field(default=None, description="相位场数据")
    
    # 元数据
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    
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
    
    class Config:
        """Pydantic配置"""
        validate_assignment = True
        use_enum_values = True
        arbitrary_types_allowed = True