from pydantic import BaseModel
from typing import List, Optional

class RuleCondition(BaseModel):
    name: str
    condition: str

class ClassificationRules(BaseModel):
    rules: list[RuleCondition]
    base_layer_name: str 
    layer_name: Optional[str] = "Classification_Result"
    result_field: Optional[str] = "classification"

class SlicParameters(BaseModel):
    scale: int = 20
    compactness: float = 0.5

class SegmentationRequestBody(BaseModel):
    slic_params: SlicParameters
    segmentation_name: str = "Base_Segmentation"

class SessionResponse(BaseModel):
    message: str
    session_id: str
    filename: str

class SegmentationResponse(BaseModel):
    message: str
    segmentation_geojson: dict
    plot_url: str

class ClassificationResponse(BaseModel):
    message: str
    classified_geojson: dict
    area_statistics: dict
    plot_url: str
    raster_url: str
    
# Pydantic models for request and response
class LayerInfoResponse(BaseModel):
    layer_name: str
    num_features: int
    attributes: List[str]

class LayerListResponse(BaseModel):
    layers: List[str]