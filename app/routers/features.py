from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.models.Features import FeatureCalculationRequestBody, FeatureCalculationResponse
from app.services.nickyspatial_service import NickySpatialService
from app.services.session_manager import session_manager

router = APIRouter()

@router.post("/features/calculate/{session_id}", response_model=FeatureCalculationResponse)
async def calculate_features(
    session_id: str,
    request_body: FeatureCalculationRequestBody
):
    try:
        session_data = session_manager.get_session_data(session_id)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")

        layer_name = request_body.segmentation_layer_name
        selected_layer = session_data["manager"].get_layer(layer_name)
        if selected_layer is None:
            raise HTTPException(status_code=404, detail=f"Layer '{layer_name}' not found in session")

        plotUrl = None

        if request_body.calculate_ndvi and request_body.ndvi_params:
           plotUrl = NickySpatialService.calculate_ndvi(
              session_id,
              selected_layer,
              request_body.ndvi_params.nir_column,
              request_body.ndvi_params.red_column,
              request_body.ndvi_params.ndvi_output
           )

        if request_body.calculate_spectral_indices:
           plotUrl = NickySpatialService.calculate_spectral_indices(selected_layer, session_id, band_mappings=request_body.spectral_indices_params)

        if request_body.calculate_shape_metrics:
           plotUrl = NickySpatialService.calculate_shape_metrics(selected_layer, session_id)

        return FeatureCalculationResponse(message="Features calculated successfully!", plot_url=f"/plots/{plotUrl}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))