from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import settings

router = APIRouter()

@router.get("/plots/{filename}")
async def get_plot(filename: str):
    """Serves generated plot images."""
    file_path = settings.TEMP_OUTPUT_DIR / filename
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Plot not found")
    return FileResponse(file_path, media_type="image/png")

@router.get("/rasters/{filename}")
async def get_raster(filename: str):
    """Serves generated raster TIFF files."""
    file_path = settings.TEMP_OUTPUT_DIR / filename
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Raster not found")
    return FileResponse(file_path, media_type="image/tiff")