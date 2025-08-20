import shutil
from pathlib import Path

from app.config import settings

def clean_session_dir(session_dir: Path) -> None:
    """Cleans up a specific session's temporary directory."""
    if session_dir.exists() and session_dir.is_dir():
        shutil.rmtree(session_dir)

def clean_output_dir(dir_path: Path) -> None:
    """Cleans up the main output artifacts directory."""
    if dir_path.exists() and dir_path.is_dir():
        shutil.rmtree(dir_path)
    dir_path.mkdir(parents=True, exist_ok=True)

async def startup_cleanup() -> None:
    """Cleans up temporary directories on startup."""
    print("NickySpatial API starting up. Cleaning old temporary directories...")
    
    # Clean up all previous session directories
    if settings.BASE_PROCESSING_DIR.exists():
        shutil.rmtree(settings.BASE_PROCESSING_DIR)
    settings.BASE_PROCESSING_DIR.mkdir(parents=True, exist_ok=True)
    
    # Clean outputs from previous runs
    clean_output_dir(settings.TEMP_OUTPUT_DIR)

async def shutdown_cleanup() -> None:
    """Cleans up temporary directories on shutdown."""
    print("NickySpatial API shutting down. Cleaning all temporary session directories...")
    
    # Clean up all session directories on shutdown
    if settings.BASE_PROCESSING_DIR.exists():
        shutil.rmtree(settings.BASE_PROCESSING_DIR)
    
    print("Temporary session directories cleaned.")