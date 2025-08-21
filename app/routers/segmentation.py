import shutil
from fastapi import APIRouter, HTTPException

from app.models.Segmentation import SegmentationRequestBody, SegmentationResponse
from app.models.Session import SessionResponse
from app.services.session_manager import session_manager
from app.services.nickyspatial_service import NickySpatialService
from app.utils.cleanup import clean_session_dir

router = APIRouter()

@router.post("/process/segmentation/{session_id}", response_model=SegmentationResponse)
async def process_segmentation(
    session_id: str,
    request_body: SegmentationRequestBody
):
    """
    Performs SLIC segmentation on the raster loaded in the specified session.
    Returns the segmentation as GeoJSON and a URL to its plot.
    """
    session_data = session_manager.get_session_data(session_id)
    
    try:
        geojson_data, plot_filename = NickySpatialService.perform_segmentation(
            image_data=session_data["image_data"],
            transform=session_data["transform"],
            crs=session_data["crs"],
            manager=session_data["manager"],
            slic_params=request_body.slic_params,
            segmentation_name=request_body.segmentation_name,
            session_dir=session_data["session_dir"],
            session_id=session_id
        )
        
        return SegmentationResponse(
            message="Segmentation completed successfully.",
            segmentation_geojson=geojson_data,
            plot_url=f"/plots/{plot_filename}"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Segmentation failed: {e}")