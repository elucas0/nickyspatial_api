from pydantic import BaseModel

class SlicParameters(BaseModel):
    scale: int = 20
    compactness: float = 0.5

class SegmentationRequestBody(BaseModel):
    slic_params: SlicParameters
    segmentation_name: str = "Base_Segmentation"
    
class SegmentationResponse(BaseModel):
    message: str
    segmentation_geojson: dict
    plot_url: str