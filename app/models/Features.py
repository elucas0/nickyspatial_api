from typing import Optional
from pydantic import BaseModel

class NdviParams(BaseModel):
    nir_column: str
    red_column: str
    ndvi_output: str = "NDVI"

class FeatureCalculationRequestBody(BaseModel):
    segmentation_layer_name: str
    calculate_ndvi: bool = False
    ndvi_params: Optional[NdviParams] = None
    calculate_spectral_indices: bool = False
    calculate_shape_metrics: bool = False

class FeatureCalculationResponse(BaseModel):
    message: str
    plot_url: str | None