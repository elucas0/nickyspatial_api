import shutil
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse

from app.models import SlicParameters, SessionResponse, SegmentationResponse
from app.services.session_manager import session_manager
from app.services.nickyspatial_service import NickySpatialService
from app.utils.cleanup import clean_session_dir

router = APIRouter()

@router.post("/load/raster", response_model=SessionResponse)
async def load_raster_endpoint(file: UploadFile = File(...)):
    """
    Loads a raster file for processing and initializes a new session.
    Returns a session_id that subsequent calls will use.
    """
    session_id, session_dir = session_manager.create_session()
    
    try:
        # Save the uploaded file to the session's temporary directory
        filename = file.filename if file.filename else "uploaded_raster.tif"
        file_path = session_dir / filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Read raster data using NickySpatial service
        image_data, transform, crs, manager = NickySpatialService.load_raster(file_path)
        
        # Store session data
        session_data = {
            "image_data": image_data,
            "transform": transform,
            "crs": crs,
            "manager": manager,
            "session_dir": session_dir
        }
        session_manager.store_session_data(session_id, session_data)
        
        print(f"Session {session_id} created and raster loaded.")
        
        return SessionResponse(
            message="Raster file loaded successfully.",
            session_id=session_id,
            filename=filename
        )
    
    except Exception as e:
        # Clean up session directory if an error occurs during loading
        clean_session_dir(session_dir)
        session_manager.clear_session(session_id)
        raise HTTPException(status_code=500, detail=f"Error loading raster data: {e}")

@router.post("/process/segmentation/{session_id}", response_model=SegmentationResponse)
async def process_segmentation(
    session_id: str,
    slic_params: SlicParameters = Depends(SlicParameters),
    segmentation_name: str = "Base_Segmentation"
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
            slic_params=slic_params,
            segmentation_name=segmentation_name,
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