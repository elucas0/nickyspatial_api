import json
from pathlib import Path
from typing import Dict, Any, Tuple

from nickyspatial import (
    LayerManager,
    RuleSet,
    SlicSegmentation,
    attach_area_stats,
    attach_ndvi,
    attach_shape_metrics,
    attach_spectral_indices,
    layer_to_raster,
    layer_to_vector,
    plot_classification,
    plot_layer,
    read_raster,
)

from app.config import settings
from app.models.Classification import ClassificationRules
from app.models.Segmentation import SlicParameters

class NickySpatialService:
    """Service class for handling NickySpatial operations."""
    
    @staticmethod
    def load_raster(file_path: Path) -> Tuple[Any, Any, Any, LayerManager]:
        """Loads raster data and initializes LayerManager."""
        image_data, transform, crs = read_raster(file_path)
        manager = LayerManager()
        return image_data, transform, crs, manager
    
    @staticmethod
    def perform_segmentation(
        image_data: Any,
        transform: Any,
        crs: Any,
        manager: LayerManager,
        slic_params: SlicParameters,
        segmentation_name: str,
        session_dir: Path,
        session_id: str
    ) -> Tuple[Dict[str, Any], str]:
        """Performs SLIC segmentation and returns GeoJSON data and plot filename."""
        
        # Perform segmentation
        segmenter = SlicSegmentation(
            scale=slic_params.scale,
            compactness=slic_params.compactness,
        )
        segmentation_layer = segmenter.execute(
            image_data,
            transform,
            crs,
            layer_manager=manager,
            layer_name=segmentation_name,
        )
        
        # Convert to GeoJSON
        temp_geojson_path = session_dir / f"{session_id}_segmentation.geojson"
        layer_to_vector(segmentation_layer, temp_geojson_path)
        
        with open(temp_geojson_path, 'r') as f:
            geojson_data = json.load(f)
        
        # Save plot
        plot_filename = f"{session_id}_{segmentation_name}_segmentation.png"
        plot_path = settings.TEMP_OUTPUT_DIR / plot_filename
        fig = plot_layer(segmentation_layer, image_data, rgb_bands=(3, 2, 1), show_boundaries=True)
        fig.savefig(plot_path)
        
        return geojson_data, plot_filename
    
    @staticmethod
    def perform_classification(
        manager: LayerManager,
        ruleset_data: ClassificationRules,
        session_dir: Path,
        session_id: str
    ) -> Tuple[Dict[str, Any], Dict[str, Any], str, str]:
        """Performs classification and returns results."""
        
        # Get base layer
        base_layer = manager.get_layer(ruleset_data.base_layer_name)
        if not base_layer:
            raise ValueError(f"Base layer '{ruleset_data.base_layer_name}' not found in session.")
        
        # Apply rules
        ruleset = RuleSet(name=ruleset_data.layer_name)
        for rule in ruleset_data.rules:
            ruleset.add_rule(name=rule.name, condition=rule.condition)
        
        classified_layer = ruleset.execute(
            base_layer,
            layer_manager=manager,
            layer_name=ruleset_data.layer_name,
            result_field=ruleset_data.result_field,
        )
        
        # Attach area statistics
        classified_layer.attach_function(
            attach_area_stats, 
            name="area_by_class", 
            by_class=ruleset_data.result_field
        )
        area_stats = classified_layer.get_function_result("area_by_class")
        
        # Convert to GeoJSON
        layer_name_safe = ruleset_data.layer_name.replace(' ', '_').lower()
        temp_geojson_path = session_dir / f"{session_id}_{layer_name_safe}.geojson"
        layer_to_vector(classified_layer, temp_geojson_path)
        
        with open(temp_geojson_path, 'r') as f:
            geojson_data = json.load(f)
        
        # Save plot
        plot_filename = f"{session_id}_{layer_name_safe}.png"
        plot_path = settings.TEMP_OUTPUT_DIR / plot_filename
        fig = plot_classification(classified_layer, class_field=ruleset_data.result_field)
        fig.savefig(plot_path)
        
        # Save raster
        raster_filename = f"{session_id}_{layer_name_safe}.tif"
        raster_output_path = settings.TEMP_OUTPUT_DIR / raster_filename
        layer_to_raster(
            classified_layer,
            raster_output_path,
            column=ruleset_data.result_field,
        )
        
        return geojson_data, area_stats, plot_filename, raster_filename
    
    @staticmethod
    def calculate_ndvi(
        session_id: str,
        layer: Any,
        nir_column: str,
        red_column: str,
        ndvi_output: str = "NDVI"
    ) -> str | None:
        """Calculates NDVI and attaches it to the layer."""
        try :
            layer.attach_function(attach_ndvi, name="ndvi_stats", nir_column=nir_column, red_column=red_column, output_column=ndvi_output)
            # Save plot
            plot_filename = f"{session_id}_{ndvi_output}.png"
            plot_path = settings.TEMP_OUTPUT_DIR / plot_filename
            fig = plot_layer(layer, attribute=ndvi_output, title=f"{ndvi_output} Values", cmap="RdYlGn")
            fig.savefig(plot_path)

            return plot_filename
        except Exception as e:
            print(f"Error calculating NDVI: {e}")


    @staticmethod
    def calculate_spectral_indices(sessionId: str, layer: Any, band_mappings) -> str | None:
        """Calculates spectral indices and attaches them to the layer."""
        try:
            layer.attach_function(attach_spectral_indices, name="spectral_indices", bands=band_mappings)
            return ""
        except Exception as e:
            print(f"Error calculating spectral indices: {e}")
            return ""

    @staticmethod
    def calculate_shape_metrics(sessionId: str, layer: Any) -> str | None:
        """Calculates shape metrics and attaches them to the layer."""
        try:
            layer.attach_function(attach_shape_metrics, name="shape_metrics")
            return ""
        except Exception as e:
            print(f"Error calculating shape metrics: {e}")
            return ""