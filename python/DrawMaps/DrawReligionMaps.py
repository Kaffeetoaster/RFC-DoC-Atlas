from python.helper.helper import *
from python.consts import *
from config import OUTPUT_PATH, OUTPUT_LAYERS_PATH, PLOT_SIZE_PX

from PIL import Image
from pathlib import Path

def getSpreadFactor(iReligion, iRegion):
	if iRegion < 0: 
		return -1
	
	return next((iFactor for iFactor, lRegions in tSpreadFactors[iReligion].items() if iRegion in lRegions), iNone)


def iterate_religion_spread_factors(iReligion):
	for (x,y), Tile in dTileMap.items():
		iRegion = Tile.get("region", -1)
		iSpreadFactor = getSpreadFactor(iReligion, iRegion)
		if iSpreadFactor == iCore:
			yield (x, y), CORE
		
		elif iSpreadFactor == iHistorical:
			yield (x, y), HISTORICAL
		
		elif iSpreadFactor == iPeriphery:
			yield (x, y), PERIPHERY
		
		elif iSpreadFactor == iMinority:
			yield (x, y), MINORITY
		

def draw_religion_map(iReligion, json_config):
	display_name = LReligionXML[iReligion].get("Description")
	print(display_name)
	
	image = Image.new("RGBA", (PLOT_DIM_X, PLOT_DIM_Y), (0, 0, 0, 0))
	pixels = image.load()
	
	for (x, y), spread_factor_type in iterate_religion_spread_factors(iReligion):
		pixels[x, y] = plot_colors[spread_factor_type]
	
	image, offset = crop_image_to_content(image)  # Crop to content
	
	w,h = image.size
	image = image.resize((w * PLOT_SIZE_PX, h * PLOT_SIZE_PX), resample=Image.Resampling.NEAREST)
	image_path = OUTPUT_LAYERS_PATH / "Religions" / f"{display_name}.webp"
	image.save(image_path, "WEBP", quality=80, method=6)  # Save as WebP with good compression

	add_layer_to_MapObject_config(json_config, "Religions", display_name, Path(image_path).relative_to(OUTPUT_PATH), image.size, time_frame= None, offset = offset)
 
def DrawReligionMaps(json_config):
    for iReligion in range(iNumReligions):
        draw_religion_map(iReligion, json_config)