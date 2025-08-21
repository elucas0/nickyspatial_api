from typing import Optional
from pydantic import BaseModel

class RuleCondition(BaseModel):
    name: str
    condition: str

class ClassificationRules(BaseModel):
    rules: list[RuleCondition]
    base_layer_name: str 
    layer_name: Optional[str] = "Classification_Result"
    result_field: Optional[str] = "classification"


class ClassificationResponse(BaseModel):
    message: str
    classified_geojson: dict
    area_statistics: dict
    plot_url: str
    raster_url: str
    
