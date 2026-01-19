"""
波前计算参数模型
"""
from typing import List, Optional
from pydantic import BaseModel, Field, validator


class WavefrontParameters(BaseModel):
    """波前计算参数模型"""
    
    # 波前参数
    wavelength: float = Field(ge=380, le=780, description="波长 (nm)")
    aperture_diameter: float = Field(gt=0, description="孔径直径 (mm)")
    focal_length: float = Field(gt=0, description="焦距 (mm)")
    
    # 计算参数
    grid_size: int = Field(default=512, ge=64, le=2048, description="网格大小")
    sampling_points: int = Field(default=100, ge=10, description="采样点数")
    propagation_distance: float = Field(default=0, description="传播距离 (mm)")
    
    # 波前像差参数
    zernike_coefficients: List[float] = Field(default_factory=list, description="Zernike系数")
    aberration_types: List[str] = Field(default_factory=list, description="像差类型")
    
    # 计算选项
    include_diffraction: bool = Field(default=True, description="包含衍射")
    include_aberrations: bool = Field(default=True, description="包含像差")
    polarization: str = Field(default="unpolarized", description="偏振状态")
    
    @validator('wavelength')
    @classmethod
    def validate_wavelength(cls, v):
        if v < 380 or v > 780:
            raise ValueError('波长必须在380-780nm范围内')
        return v
    
    @validator('grid_size')
    @classmethod
    def validate_grid_size(cls, v):
        if v not in [64, 128, 256, 512, 1024, 2048]:
            raise ValueError('网格大小必须是2的幂次方')
        return v
    
    @validator('zernike_coefficients')
    @classmethod
    def validate_zernike_coeffs(cls, v):
        if len(v) > 15:
            raise ValueError('Zernike系数最多15个')
        return v
    
    class Config:
        """Pydantic配置"""
        validate_assignment = True
        use_enum_values = True
        schema_extra = {
            "example": {
                "wavelength": 632.8,
                "aperture_diameter": 10.0,
                "focal_length": 100.0,
                "grid_size": 512,
                "zernike_coefficients": [0.1, -0.05, 0.02, 0.0],
                "include_diffraction": True,
                "include_aberrations": True
            }
        }