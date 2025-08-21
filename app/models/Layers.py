from typing import List
from pydantic import BaseModel

class LayerInfoResponse(BaseModel):
    layer_name: str
    num_features: int
    attributes: List[str]

class LayerListResponse(BaseModel):
    layers: List[str]
    
