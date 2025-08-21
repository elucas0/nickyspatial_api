from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import layers, segmentation, classification, plots, sessions, features
from app.utils.cleanup import startup_cleanup, shutdown_cleanup

# --- Startup and Shutdown Events ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup_cleanup()
    yield
    await shutdown_cleanup()
    
# Initialize FastAPI app
app = FastAPI(
    title="NickySpatial Geo-processing API",
    description="API for performing geo-spatial analysis using the nickyspatial library.",
    version="1.0.0",
    lifespan=lifespan
)

# --- CORS Configuration ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Include Routers ---
app.include_router(segmentation.router, prefix="/v1", tags=["segmentation"])
app.include_router(classification.router, prefix="/v1", tags=["classification"])
app.include_router(plots.router, prefix="/v1", tags=["files"])
app.include_router(sessions.router, prefix="/v1", tags=["sessions"])
app.include_router(layers.router, prefix="/v1", tags=["layers"])
app.include_router(features.router, prefix="/v1", tags=["features"])

@app.get("/")
async def root():
    return {"message": "Welcome to NickySpatial Geo-processing API!"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)