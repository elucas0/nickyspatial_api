# app/routers/layers_api.py

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse

from app.models.Layers import LayerInfoResponse, LayerListResponse
from app.services.session_manager import session_manager
from app.services.nickyspatial_service import NickySpatialService

router = APIRouter()

@router.get("/layers/{session_id}", response_model=LayerListResponse)
async def get_layers(session_id: str):
    """
    Retrieves a list of all available layer names for the given session.
    """
    session_data = session_manager.get_session_data(session_id)
    if not session_data or not session_data.get("manager"):
        raise HTTPException(status_code=404, detail="Session or layer manager not found.")
    
    manager = session_data["manager"]
    layer_names = manager.get_layer_names()
    
    return LayerListResponse(layers=layer_names)

@router.get("/layers/{session_id}/info/{layer_name}", response_model=LayerInfoResponse)
async def get_layer_info(session_id: str, layer_name: str):
    """
    Retrieves information about a specific layer, including feature count and attributes.
    """
    session_data = session_manager.get_session_data(session_id)
    if not session_data or not session_data.get("manager"):
        raise HTTPException(status_code=404, detail="Session or layer manager not found.")

    manager = session_data["manager"]
    try:
        layer = manager.get_layer(layer_name)
        if not layer or not hasattr(layer, "objects"):
            raise HTTPException(status_code=404, detail=f"Layer '{layer_name}' not found or has no features.")
        
        num_features = len(layer.objects)
        # Exclude 'geometry' column from the attribute list
        attributes = [col for col in layer.objects.columns if col != "geometry"]

        return LayerInfoResponse(
            layer_name=layer_name,
            num_features=num_features,
            attributes=attributes
        )
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Layer '{layer_name}' not found.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving layer info: {e}")

@router.delete("/layers/{session_id}/{layer_name}")
async def delete_layer(session_id: str, layer_name: str):
    """
    Deletes a specific layer from the session.
    """
    session_data = session_manager.get_session_data(session_id)
    if not session_data or not session_data.get("manager"):
        raise HTTPException(status_code=404, detail="Session or layer manager not found.")
    
    manager = session_data["manager"]
    
    try:
        if layer_name in manager.get_layer_names():
            manager.remove_layer(layer_name)
            # You might also want to remove it from the session_state.layers in the future
            # if you port that logic over. For now, assuming LayerManager is the source of truth.
        else:
            raise HTTPException(status_code=404, detail=f"Layer '{layer_name}' not found.")
            
        return JSONResponse(content={"message": f"Layer '{layer_name}' deleted successfully."})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting layer: {e}")