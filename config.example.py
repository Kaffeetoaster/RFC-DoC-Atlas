from pathlib import Path



# File paths

## base paths, set these for your machine
GAME_PATH = Path("path/to/Sid Meier's Civilization IV Beyond the Sword")  # Civ4 install folder, contains Assets, Warlords and Beyond the Sword
INPUT_PATH = Path("path/to/Beyond the Sword/Mods/<mod name>")  # mod folder
OUTPUT_PATH = Path("output/site-base")  # website folder, use one per mod

## derived input paths
BASE_ASSETS_PATH = GAME_PATH / "Assets"
WARLORDS_ASSETS_PATH = GAME_PATH / "Warlords/Assets"
BTS_ASSETS_PATH = GAME_PATH / "Beyond the Sword/Assets"
MOD_ASSETS_PATH = INPUT_PATH / "Assets"
## asset folders in the game's load order: a file in a later folder overrides the same file in an earlier one
ASSET_PATHS = [BASE_ASSETS_PATH, WARLORDS_ASSETS_PATH, BTS_ASSETS_PATH, MOD_ASSETS_PATH]

## derived output paths, the website (js, json) relies on this folder structure
OUTPUT_BUTTONS_PATH = OUTPUT_PATH / "Assets/Art/Interface/Buttons"
OUTPUT_LAYERS_PATH = OUTPUT_PATH / "maps/layers"

# Map size constants

## game constants
PLOT_DIM_X = 150
PLOT_DIM_Y = 80


## values for leaflet map
MAP_TILE_SIZE_PX = 240   # is supposed to be calculated based on max map size. should be 256 ideally.
MAP_DIM_X = 80
MAP_DIM_Y = 48
ZOOM_LEVEL_FACTORS = {
    -2: 0.0625,
    -1: 0.125,
    0: 0.25,
    1: 0.5,
    2: 1.0
} 


## used for the map overlays (zoom 0)
PLOT_SIZE_PX = 32

## for slicing, is PLOT_SIZE at zoom 2
PLOT_SIZE_SLICING_PX = 128
## probably would make sense to define PLOT_SIZE only once and derive the other value from the Zoom and base PLOT_SIZE
## need to set a a standard (zoom level 0, or zoomlevel max zoomed out like for slicing?)