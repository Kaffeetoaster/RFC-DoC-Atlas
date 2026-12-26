from turtle import color

from python.consts import *
from python.helper.helper import *

from config import OUTPUT_PATH, PLOT_SIZE_PX

def DrawCultureMap(layers_config, scenario_name):
	print(scenario_name)
	display_name = scenario_name.replace("RFC_", "")
	display_name = display_name[:-2] + " " + display_name[-2:] 
	image = Image.new("RGBA", (PLOT_DIM_X, PLOT_DIM_Y), (0, 0, 0, 0))
	pixels = image.load()
	
	for (x, y), tile_info in dTileMap.items():
		culture_key = f"culture_{scenario_name}"
     
		iCiv = tile_info.get(culture_key)
		if iCiv is not None:
			#print(f"Owner for tile {(x, y)}: {iCiv}")
			color = LCivXML[iCiv]["Color"].get("ColorTypePrimary", (0, 0, 0, 255))
			tile_color = color[:3] + (150,) 
			pixels[x, y] = tile_color
			
	
	image, offset = crop_image_to_content(image)  # Crop to content
	
	w,h = image.size
	image = image.resize((int(w * PLOT_SIZE_PX), int(h * PLOT_SIZE_PX)), resample=Image.Resampling.NEAREST)
	image_path = config.OUTPUT_PATH / "maps/layers/Culture" / f"{scenario_name}.webp"
	image.save(image_path, "WEBP", quality=80, method=6)  # Save as WebP with good compression
	
	add_layer_to_MapObject_config(layers_config, category="Scenario Culture", subcategory=display_name, image_path=Path(image_path).relative_to(config.OUTPUT_PATH), image_size=image.size, offset=offset)
 
def DrawScenarioCultureMaps(layers_config):
	for iyear in lScenarioStartYears:
		if iyear != -3000:  # Skip the -3000 scenario
			scenario_name = f"RFC_{str(-iyear)}BC" if iyear < 0 else f"RFC_{iyear}AD"
			DrawCultureMap(layers_config, scenario_name)