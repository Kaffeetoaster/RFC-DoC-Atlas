from python.consts import *
from python.helper.helper import *
from python.helper.DrawHelper import *
from config import PLOT_SIZE_PX, OUTPUT_PATH



def draw_birth_map(json_config, iCiv, area, exceptions, folder,line_width, iPeriod=None, extendedCore = False, respawn = False):
    
    add_terrain_exceptions(area, exceptions, dTileMap)
    ## get color from xml and from LCivXML
    color = (round(0), round(0), round(0),round(255))

    color = LCivXML[iCiv]["Color"].get("ColorTypePrimary", color)
    
    name = LCivXML[iCiv].get("ShortDescription")  
        
    
    filename = name.replace(" ", "_")
    category = "Birth and Stability"
    Capital_x, Capital_y = dCapitals.get(iCiv, (None, None))
    if iPeriod is not None:
        filename = f"{name}_{dPeriodNames.get(iPeriod, '')}".replace(" ", "_")
        name = f"{name.replace('_', ' ')} -> {dPeriodNames.get(iPeriod, '').replace('_', ' ')}"
        if respawn:
            name = f"{name} respawn"
        else:
            name = f"{name} (Birth)"
        
        Capital_x, Capital_y = dPeriodCapitals.get(iPeriod, (Capital_x, Capital_y))
    elif extendedCore:
        name = f"{name} extended (AI only)"
    elif respawn:
        name = f"{name} respawn"
        Capital_x, Capital_y = dRespawnCapitals.get(iCiv, (Capital_x, Capital_y))
    else:
        name = f"{name} (Birth)"
    
    print(f"Drawing birth map for {name}... ")

    # draw fill in and outlines
    img = Image.new("RGBA", (PLOT_DIM_X * PLOT_SIZE_PX, PLOT_DIM_Y * PLOT_SIZE_PX), (0, 0, 0, 0))

    area= transform_area_coordinates(area)
    exceptions = [transform_coordinates(coor) for coor in exceptions]
    Capital_x, Capital_y = transform_coordinates((Capital_x, Capital_y))

    # draw hatching, Capital location and outline
    draw_fill_in_area(area, exceptions, color, img, Hatching=True)
    fill_in_tile(Capital_x, Capital_y, color, img, Hatching=False)
    draw_outlines_for_area(area, exceptions, color, line_width, img)
    
    
    
    img, offset = crop_image_to_content(img)  # Crop to content
    offset = (offset[0] // PLOT_SIZE_PX, offset[1] // PLOT_SIZE_PX)

    image_path = OUTPUT_PATH / folder / f"{filename}.webp"
    img.save(image_path)

    add_layer_to_MapObject_config(config_list = json_config,
                            category = category,
                            subcategory = name,
                            image_path = Path(image_path).relative_to(OUTPUT_PATH),
                            image_size = img.size,
                            offset = offset
                            )


def DrawBirthMaps(layers_config):
    for iCiv in range(iNumCivs):
        if iCiv in dBirthArea:
            draw_birth_map(layers_config, iCiv, dBirthArea[iCiv], dBirthAreaExceptions.get(iCiv, []), "maps/layers/Spawns", line_width=3)
        else:
            if iCiv in dCoreArea:
                draw_birth_map(layers_config, iCiv, dCoreArea[iCiv], dCoreAreaExceptions.get(iCiv, []), "maps/layers/Spawns", line_width=3)
                
        for iPeriod in dCivPeriods.get(iCiv, []):
            if iPeriod in dPeriodCoreArea:
                draw_birth_map(layers_config, iCiv, dPeriodCoreArea[iPeriod], dPeriodCoreAreaExceptions.get(iPeriod, []), "maps/layers/Spawns/Periods", 3,iPeriod)
            
            if iPeriod in dPeriodRespawnArea:
                draw_birth_map(layers_config, iCiv, dPeriodRespawnArea[iPeriod], dPeriodRespawnAreaExceptions.get(iPeriod, []), "maps/layers/Spawns/Respawns", 7,iPeriod, respawn=True)
            
            
        if iCiv in dExtendedBirthArea:
            draw_birth_map(layers_config, iCiv, dExtendedBirthArea[iCiv], dExtendedBirthAreaExceptions.get(iCiv, []), "maps/layers/Spawns/Extended", line_width=5,extendedCore=True)
        
        if iCiv in dRespawnArea:
            draw_birth_map(layers_config, iCiv, dRespawnArea[iCiv], dRespawnAreaExceptions.get(iCiv, []), "maps/layers/Spawns/Respawns", line_width=7, respawn=True)
