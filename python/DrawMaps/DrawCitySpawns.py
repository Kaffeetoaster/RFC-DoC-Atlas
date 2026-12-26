from python.consts import *
from python.helper.helper import *
from config import INPUT_PATH, OUTPUT_PATH

from PIL import Image
from pathlib import Path



def drawCityspawn(city, json_config):
    # args
    spawn_year, iCiv, location, City_name = city.get("args")
    # kwargs
    iPopulation = city.get("kwargs").get("iPopulation", 1)
    iUnits = sum([v for k,v in city.get("kwargs").get("units", {}).items()]) 
    conditional = "(conditional!)" if city.get("kwargs").get("condition", False) == None else ""
    civ_name = LCivXML[iCiv].get("ShortDescription")
    
    
    text = f"{spawn_year}{conditional} \n {City_name} \n {iPopulation} pop, {iUnits} unit(s)"
    
    path_art = INPUT_PATH.parent.parent.parent/ "Assets/Art/interface/buttons/actions/foundcity.dds"
    old_img = Image.open(path_art)
    new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
    if old_img.size == (64,64):
        img = old_img.crop((3,3,60,60))
        img.save(new_path, lossless=True)
    
    add_marker_to_MapObject_config(json_config,
                                   location, 
                                   text, 
                                   Path(new_path).relative_to(OUTPUT_PATH), 
                                   category="Barbarian spawns and City spawns", 
                                   subcategory="City spawns", 
                                   time_frame=(spawn_year, spawn_year),
                                   bSpawn=True)






def drawCitySpawns(json_config):
    for city in minor_cities:
        drawCityspawn(city, json_config)
    
    