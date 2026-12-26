import importlib
from python.helper.helper import *
measure(importlib.import_module, "python.consts")
from python.consts import *  # all relevant game data



from python.outline import create_tile_outline
from python.DrawMaps.DrawReligionMaps import *
from python.DrawMaps.DrawMarkers import *
from python.DrawMaps.DrawCitySpawns import *
from python.DrawMaps.DrawBarbarianSpawns import *
from python.DrawMaps.DrawStabilityMaps import *
from python.DrawMaps.DrawBirthMaps import *
from python.DrawMaps.DrawUHVMaps import *
from python.DrawMaps.DrawGeograpyhMaps import *
from python.DrawMaps.DrawScenarioCultureMaps import *
from python.DrawMaps.CreateTooltipInfo import *

from config import OUTPUT_PATH, PLOT_DIM_X, PLOT_DIM_Y, PLOT_SIZE_PX, MAP_TILE_SIZE_PX, MAP_DIM_X, MAP_DIM_Y, ZOOM_LEVEL_FACTORS
import json
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, filename="logs/main.log", filemode="w", format="%(asctime)s - %(levelname)s - %(message)s")



### Entry Point for the map creating Process ###



if __name__ == "__main__":

    start_new_log("Main Process")



### json for about and version info ###
    with open(OUTPUT_PATH / "about/about.json", "r") as f:
        header_info = json.load(f)
    header_info["version"] = f"Mod version: {sModVersion}"
    header_info["last_update"] = f"last Atlas update: {time.strftime('%Y-%m-%d %H:%M')}"
    with open(OUTPUT_PATH / "about/about.json", "w") as f:
        json.dump(header_info, f, indent=2)

### json config file for the map constants  ###
    # map image size in px at zoom 0, the leaflet coordinate space
    map_width_px = MAP_DIM_X * MAP_TILE_SIZE_PX * ZOOM_LEVEL_FACTORS[0]
    map_height_px = MAP_DIM_Y * MAP_TILE_SIZE_PX * ZOOM_LEVEL_FACTORS[0]
    map_config = {
        "PLOT_DIM_X": PLOT_DIM_X,
        "PLOT_DIM_Y": PLOT_DIM_Y,
        "PLOT_SIZE_PX": PLOT_SIZE_PX,
        "MAP_DIM_X": MAP_DIM_X,
        "MAP_DIM_Y": MAP_DIM_Y,
        "MAP_TILE_SIZE_PX": MAP_TILE_SIZE_PX,
        "MAP_WIDTH_PX": map_width_px,
        "MAP_HEIGHT_PX": map_height_px,
        # vertical padding between the map image border and the game world
        "MAP_OFFSET_PX": (map_height_px - PLOT_DIM_Y * PLOT_SIZE_PX) / 2,
        "MIN_ZOOM": min(ZOOM_LEVEL_FACTORS),
        "MAX_ZOOM": max(ZOOM_LEVEL_FACTORS),
    }
    with open(OUTPUT_PATH / "json/map_config.json", "w") as f:
        json.dump(map_config, f, indent=2)

### json config file for map layers ###
    layers_config = {
        "Grid": [],
        "Birth and Stability": [],
        "Religion": [],
        "Geography": [],
        "Locations": [],
        "Scenario Culture": []
    }
### json config file for map markers ###
    markers_config ={
        "spawns_and_despawns": []  
    }    
#### json file for Map Objects (layers and markers alike) ###
    MapObjects_config = []
    

    create_tile_outline(
        image_width=PLOT_SIZE_PX * PLOT_DIM_X,
        image_height=PLOT_SIZE_PX * PLOT_DIM_Y,
        tiles_x=PLOT_DIM_X,
        tiles_y=PLOT_DIM_Y,
        output_path=OUTPUT_PATH / "maps/tile_outline_cropped.webp",
        json_config = MapObjects_config
    )


### Draw Stab Maps ###
    measure(DrawStabilityMaps, MapObjects_config)

## Draw Religion Maps ###
    measure(DrawReligionMaps, MapObjects_config)

### Draw Birth Maps, extended Birth and Respawn too ### 
    measure(DrawBirthMaps, MapObjects_config)

## Draw Resource and Feature and Terrain spawns and despawns ###
    measure(draw_tile_markers, MapObjects_config)

### Draw City Spawns ###
    measure(drawCitySpawns, MapObjects_config)
    
## Draw Barbarian Spawns ###
    measure(drawBarbarianSpawns, MapObjects_config)    

### Draw Geography ###
    measure(DrawGeographyMaps, MapObjects_config)
    
### Draw UHV Maps ###
    measure(DrawUHVMaps, MapObjects_config)

### Draw Scenario Culture Maps ###
    measure(DrawScenarioCultureMaps, MapObjects_config)

### dump tooltip info for map interactivity ###
    measure(create_tooltip_info)



### save json config files for layers and markers ###
    with open(OUTPUT_PATH / "json/layers.json", "w") as f:           
        json.dump(layers_config, f, indent = 2)
        
    with open(OUTPUT_PATH / "json/markers.json", "w") as f:
        json.dump(markers_config, f, indent=2)
    
    with open(OUTPUT_PATH / "json/MapObjects.json", "w") as f:
        json.dump(MapObjects_config, f, indent=2)






