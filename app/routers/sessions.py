from fastapi import APIRouter, HTTPException

from app.services.session_manager import session_manager

router = APIRouter()

@router.post("/session/clear/{session_id}")
async def clear_session(session_id: str):
    """
    Clears all data associated with a specific session, including temporary files.
    """
    if not session_manager.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found.")
    
    session_manager.clear_session(session_id)
    return {"message": f"Session {session_id} cleared successfully."}