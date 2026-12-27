from python.consts import *
from python.helper.helper import *
from config import OUTPUT_PATH

from PIL import Image, ImageDraw
from pathlib import Path
import json

import logging

logger = logging.getLogger(__name__)



def getBonusCategory(iresource):
    resource_info = LBonusXML[iresource]
    
    if int(resource_info.get("iHappiness", 0)) > 0:
        return "happiness"
    elif int(resource_info.get("iHealth", 0)) > 0:
        return "health"
    else:
        return "general"

def getBonusType(iresource):
    return LBonusXML[iresource].get("Description", "UnknownType")


def update_resource_despawn():
    # updates the resource despawn entries, by getting the resource, that spawned there before or the starting resource.
    dRemovedResourcesDictExtended = dRemovedResourcesDict
    for (x,y), event in dRemovedResourcesDictExtended.items():
        if (x,y) in dResourcesDict and dResourcesDict[(x,y)][0] < event:
            # maybe a spawned resource will despawn
            iresource = dResourcesDict[(x,y)][1]
            dRemovedResourcesDictExtended[(x,y)] = (event, iresource)
        elif (x,y) in dSpawnResourcesDict and dSpawnResourcesDict[(x,y)][0] < event:
            # maybe a civ based spawned resource will despawn
            iresource = dSpawnResourcesDict[(x,y)][1]
            dRemovedResourcesDictExtended[(x,y)] = (event, iresource)
        elif (x,y) in dCivGroupResourcesDict and dCivGroupResourcesDict[(x,y)][2] < event:
            # maybe a area based spawned resource will despawn
            iresource = dCivGroupResourcesDict[(x,y)][1]
            dRemovedResourcesDictExtended[(x,y)] = (event, iresource)    
        else:
            # otherwise its just the starting resource that despawns
            dRemovedResourcesDictExtended[(x,y)] = (event, dTileMap[(x, PLOT_DIM_Y-1-y)].get("bonus", None))
    return dRemovedResourcesDictExtended

def update_feature_despawn():
    dRemovedFeaturesDictExtended = dRemovedFeaturesDict
    for (x,y), event in dRemovedFeaturesDictExtended.items():
        if (x,y) in dFeaturesDict:
            # maybe a spawned feature will despawn
            ifeature = dFeaturesDict[(x,y)][1]
            dRemovedFeaturesDictExtended[(x,y)] = (event, ifeature)
        else:
            # otherwise its just the starting feature that despawns
            dRemovedFeaturesDictExtended[(x,y)] = (event, dTileMap[(x, PLOT_DIM_Y-1-y)].get("feature", None))
    return dRemovedFeaturesDictExtended

def update_Spawn_resources():
    dSpawnResourcesDictExtended = dSpawnResourcesDict
    for (x,y), event in dSpawnResourcesDictExtended.items():
        iresource = event[1]
        iCiv = event[0]
        desc = LCivXML[iCiv]['Description'] if LCivXML[iCiv]['ShortDescription'].startswith("TXT_KEY_CIV_") else LCivXML[iCiv]['ShortDescription']
        new_event = f"{dBirth[iCiv]} \n {desc} spawn" 
        dSpawnResourcesDictExtended[(x,y)] = (new_event, iresource)
    return dSpawnResourcesDictExtended



#### resource spawns ###
def draw_resource_spawns(json_config):
    for coords, event in dResourcesDict.items():
        year = str(event[0])
        iresource = event[1]
        resource_info = LBonusXML[iresource]
        bonus_type = getBonusType(iresource)
        bonus_category = getBonusCategory(iresource)
        path_art = resource_info["ArtDefineTag"]
        old_img = Image.open(path_art)
        new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
        if old_img.size == (64,64):
            img = old_img.crop((3,3,60,60))
            img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       coords, 
                                       year, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Resource spawns and despawns", 
                                       subcategory = "Resource spawns", 
                                       bSpawn=True, 
                                       bonusType=bonus_type,
                                       bonusCategory=bonus_category)

### resource despawns ###
def draw_resource_despawns(json_config):
    dRemovedResourcesDictExtended = update_resource_despawn()
    # print(dRemovedResourcesDictExtended)
    for coords, event in dRemovedResourcesDictExtended.items():
        year = str(event[0])
        if event[1] is None:
            new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/Deletion.webp"
            bonus_type = None
            bonus_category = None
        else:
            iresource = event[1]
            resource_info = LBonusXML[iresource]
            bonus_type = getBonusType(iresource)
            bonus_category = getBonusCategory(iresource)
            path_art = resource_info["ArtDefineTag"]

            new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_despawn.webp"
            old_img = Image.open(path_art)
            deletion_img = Image.open(OUTPUT_PATH / "Assets/Art/Interface/Buttons/Deletion.webp")

            if old_img.size == (64,64):
                old_img = old_img.crop((3,3,60,60))
            old_img.paste(deletion_img, (0,0), deletion_img)
            old_img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       coords, 
                                       year, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Resource spawns and despawns", 
                                       subcategory = "Resource despawns", 
                                       bSpawn=False, 
                                       bonusType=bonus_type,
                                       bonusCategory=bonus_category)

## civ spawn resources
def draw_civ_spawn_resources(json_config):
    dSpawnResourcesDictExtended = update_Spawn_resources()
    for (x,y), event in dSpawnResourcesDictExtended.items():
        iresource = event[1]
        text = event[0]
        resource_info = LBonusXML[iresource]
        bonus_type = getBonusType(iresource)
        bonus_category = getBonusCategory(iresource)
        path_art = resource_info["ArtDefineTag"]
        old_img = Image.open(path_art)
        new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
        if old_img.size == (64,64):
            img = old_img.crop((3,3,60,60))
            img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       (x,y), 
                                       text, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Resource spawns and despawns", 
                                       subcategory = "Civ spawn Resources", 
                                       bSpawn=True, 
                                       bonusType=bonus_type,
                                       bonusCategory=bonus_category)



### Feature spawns and despawns ###
def draw_feature_spawns(json_config):
    for (x,y), event in dFeaturesDict.items():
        ifeature = event[1]
        year = str(event[0])
        feature_info = LFeatureXML[ifeature]
        text = f"{year} \n {feature_info['Description']}"
        path_art = feature_info["ArtDefineTag"]
        old_img = Image.open(path_art)
        new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
        if old_img.size == (64,64):
            img = old_img.crop((3,3,60,60))
            img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       (x,y), 
                                       text, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Markers", 
                                       subcategory = "Feature spawns and despawns", 
                                       bSpawn=True)

def draw_feature_despawns(json_config):
    dRemovedFeaturesDictExtended = update_feature_despawn()
    for (x,y), event in dRemovedFeaturesDictExtended.items():
        year = str(event[0])
        if event[1] is None:
            new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/Deletion.webp"
            text = f"{year} \n Unknown feature"
        else:
            ifeature = event[1]
            feature_info = LFeatureXML[ifeature]
            path_art = feature_info["ArtDefineTag"]
            text = f"{year} \n {feature_info['Description']}"
            new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_despawn.webp"
            old_img = Image.open(path_art)
            deletion_img = Image.open(OUTPUT_PATH / "Assets/Art/Interface/Buttons/Deletion.webp")

            if old_img.size == (64,64):
                old_img = old_img.crop((3,3,60,60))
            old_img.paste(deletion_img, (0,0), deletion_img)
            old_img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       (x,y), 
                                       text, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Markers", 
                                       subcategory = "Feature spawns and despawns", 
                                       bSpawn=False)

### Terrain changes ###
def draw_terrain_changes(json_config):
    for (x,y), event in dTerrainsDict.items():
        iterrain = event[1]
        year = str(event[0])
        terrain_info = LTerrainXML[iterrain]
        text = f"{year} \n {terrain_info['Description']}"
        path_art = terrain_info["ArtDefineTag"]
        old_img = Image.open(path_art)
        new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
        if old_img.size == (64,64):
            img = old_img.crop((4,4,59,59))
            img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       (x,y), 
                                       text, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Markers", 
                                       subcategory = "Terrain changes", 
                                       bSpawn=True)

### Plot changes ###
def draw_plot_changes(json_config):
    for (x,y), event in dConquerorPlotTypesDict.items():
        iCiv = event[0]
        text = f"Inca conquerer spawn" 
        ## be careful only hill spawns are supported right now.
        button_Lookup = buildButtonLookup()
        old_img = load_button_from_atlas(["Art/Interface/Buttons/BaseTerrain_TerrainFeatures_Atlas.dds",4,1], button_Lookup)
        
        if old_img.size == (64,64):
            img = old_img.crop((4,4,59,59))
            img.save(OUTPUT_PATH / "Assets/Art/Interface/Buttons/Hill_spawn.webp", lossless=True)

        add_marker_to_MapObject_config(json_config, 
                                       (x,y), 
                                       text, 
                                       Path(OUTPUT_PATH / "Assets/Art/Interface/Buttons/Hill_spawn.webp").relative_to(OUTPUT_PATH), 
                                       category = "Markers", 
                                       subcategory = "Plot changes", 
                                       bSpawn=True)    

### Region based resource spawns ###
def draw_region_based_resource_spawns(json_config):
    for (x,y), event in dCivGroupResourcesDict.items():
        tCivs = event[0]
        iResource = event[1]
        text = f"{event[2]} \n {', '.join([LCivXML[iCiv]['ShortDescription'] for iCiv in tCivs])}"
        resource_info = LBonusXML[iResource]
        bonus_type = getBonusType(iResource)
        bonus_category = getBonusCategory(iResource)
        path_art = resource_info["ArtDefineTag"]
        old_img = Image.open(path_art)
        new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
        if old_img.size == (64,64):
            img = old_img.crop((3,3,60,60))
            img.save(new_path, lossless=True)
        add_marker_to_MapObject_config(json_config, 
                                       (x,y), 
                                       text, 
                                       Path(new_path).relative_to(OUTPUT_PATH), 
                                       category = "Resource spawns and despawns", 
                                       subcategory = "City in same region", 
                                       bSpawn=True, 
                                       bonusType=bonus_type,
                                       bonusCategory=bonus_category)


### start resources ###
def draw_start_resources(json_config):
    for (x,y), Tile in dTileMap.items():
        if "bonus" in Tile:
            iResource = Tile["bonus"]
            resource_info = LBonusXML[iResource]
            bonus_type = getBonusType(iResource)
            bonus_category = getBonusCategory(iResource)
            path_art = resource_info["ArtDefineTag"]
            old_img = Image.open(path_art)
            new_path = OUTPUT_PATH / "Assets/Art/Interface/Buttons/" / f"{Path(path_art).stem}_cropped.webp"
            if old_img.size == (64,64):
                img = old_img.crop((3,3,60,60))
                img.save(new_path, lossless=True)
            text = ""
            add_marker_to_MapObject_config(json_config, 
                                           (x,PLOT_DIM_Y-1-y), 
                                           text, 
                                           Path(new_path).relative_to(OUTPUT_PATH), 
                                           category = "Resource spawns and despawns", 
                                           subcategory = "Start resources", 
                                           bSpawn=True, 
                                           bonusType=bonus_type,
                                           bonusCategory=bonus_category)


def draw_tile_markers(json_config):
    draw_resource_spawns(json_config)
    draw_resource_despawns(json_config)
    draw_civ_spawn_resources(json_config)
    draw_feature_spawns(json_config)
    draw_feature_despawns(json_config)
    draw_terrain_changes(json_config)
    draw_plot_changes(json_config)
    draw_region_based_resource_spawns(json_config)
    draw_start_resources(json_config)








