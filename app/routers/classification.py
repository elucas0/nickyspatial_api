from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.models.Classification import ClassificationResponse, ClassificationRules
from app.services.session_manager import session_manager
from app.services.nickyspatial_service import NickySpatialService

router = APIRouter()

@router.post("/process/classify/{session_id}", response_model=ClassificationResponse)
async def classify_layer(
    session_id: str,
    ruleset_data: ClassificationRules,
):
    """
    Applies classification rules to a layer within the specified session.
    It expects the 'base_layer_name' in ruleset_data to retrieve the layer
    from the LayerManager (e.g., 'Base_Segmentation' or 'Land_Cover_Classification').
    """
    session_data = session_manager.get_session_data(session_id)
    
    try:
        geojson_data, area_stats, plot_filename, raster_filename = NickySpatialService.perform_classification(
            manager=session_data["manager"],
            ruleset_data=ruleset_data,
            session_dir=session_data["session_dir"],
            session_id=session_id
        )
        
        return ClassificationResponse(
            message="Classification completed successfully.",
            classified_geojson=geojson_data,
            area_statistics=area_stats,
            plot_url=f"/plots/{plot_filename}",
            raster_url=f"/rasters/{raster_filename}"
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {e}")