import uuid
import shutil
from pathlib import Path
from typing import Any, Dict, Optional
from fastapi import HTTPException

from app.config import settings

class SessionManager:
    """
    Manages user sessions and their associated data.
    
    IMPORTANT: In a production environment, this in-memory dictionary is NOT scalable.
    It will not work with multiple Uvicorn workers, and data will be lost on server restarts.
    For production, consider using a proper caching system (e.g., Redis, Memcached)
    or a database to store serialized session data or references to persistent files.
    """
    
    def __init__(self):
        self._session_store: Dict[str, Dict[str, Any]] = {}
    
    def create_session(self) -> tuple[str, Path]:
        """Creates a new session and returns session_id and session directory."""
        session_id = str(uuid.uuid4())
        session_dir = settings.BASE_PROCESSING_DIR / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        return session_id, session_dir
    
    def store_session_data(self, session_id: str, data: Dict[str, Any]) -> None:
        """Stores data for a given session."""
        self._session_store[session_id] = data
    
    def get_session_data(self, session_id: str) -> Dict[str, Any]:
        """Retrieves session data by session_id."""
        if session_id not in self._session_store:
            raise HTTPException(
                status_code=404, 
                detail="Session not found. Please load a raster first."
            )
        return self._session_store[session_id]
    
    def session_exists(self, session_id: str) -> bool:
        """Checks if a session exists."""
        return session_id in self._session_store
    
    def clear_session(self, session_id: str) -> None:
        """Clears session data and cleans up temporary files."""
        if session_id in self._session_store:
            session_data = self._session_store[session_id]
            session_dir = session_data.get("session_dir")
            
            if session_dir and session_dir.exists() and session_dir.is_dir():
                shutil.rmtree(session_dir)
            
            del self._session_store[session_id]
    
    def clear_all_sessions(self) -> None:
        """Clears all sessions and their temporary directories."""
        for session_id in list(self._session_store.keys()):
            self.clear_session(session_id)

# Global session manager instance
session_manager = SessionManager()