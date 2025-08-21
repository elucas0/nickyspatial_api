import shutil
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.Session import SessionResponse
from app.services.nickyspatial_service import NickySpatialService
from app.services.session_manager import session_manager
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


@router.post("/session/clear/{session_id}")
async def clear_session(session_id: str):
    """
    Clears all data associated with a specific session, including temporary files.
    """
    if not session_manager.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found.")
    
    session_manager.clear_session(session_id)
    return {"message": f"Session {session_id} cleared successfully."}