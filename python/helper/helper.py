

import time
from config import PLOT_DIM_X, PLOT_DIM_Y


def transform_coordinates(coor, new_width = PLOT_DIM_X, new_height = PLOT_DIM_Y, offset = (0,0)):
    # assumes coordinates in (x,y) format with (0,0) at bottom left
    # and with Map Width and Height of PLOT_DIM_X and PLOT_DIM_Y, which are 150 and 80 base values
    # transforms to smaller map with new_Width and new_Height
    x, y = coor
    return (x + offset[0], new_height - 1 - y - offset[1])

def transform_area_coordinates(area, new_width = PLOT_DIM_X, new_height = PLOT_DIM_Y, offset = (0,0)):
    (x_min,y_min), (x_max, y_max) = area
    TL_transformed = transform_coordinates((x_min, y_min), new_width, new_height, offset)
    BR_transformed = transform_coordinates((x_max, y_max), new_width, new_height, offset)
    return ((TL_transformed[0],TL_transformed[1]-(y_max-y_min)),(BR_transformed[0],BR_transformed[1]+(y_max-y_min)))

def calculate_center_of_area(area):
    (x_min,y_min), (x_max, y_max) = area
    center_x = (x_min + x_max) / 2
    center_y = (y_min + y_max) / 2
    return (center_x, center_y)





def add_layer_config_entry(config, text, category, image_path, image_size, offset = (0,0)):

    entry = {
        "x": offset[0], # offset if needed
        "y": offset[1],
        "display_name": text,
        "source": str(image_path),
        "w": image_size[0],
        "h": image_size[1],
        "category": category,
    }
    config[category].append(entry)


def add_marker_config_entry(config_dict, coords, text, path_art, category, bSpawn, bonusType = None):
    entry = {
        "x": coords[0],
        "y": coords[1],
        "text": text,
        "source": str(path_art),
        "category": category,
        "spawn": bSpawn, # important for color
        "bonusType": bonusType
    }
    config_dict["spawns_and_despawns"].append(entry)

def add_layer_to_MapObject_config(config_list, category, subcategory, image_path, image_size, time_frame = None, offset = (0,0), id = None):
    entry = {
        "x": offset[0], # offset if needed
        "y": offset[1],
        "source": str(image_path),
        "category": category,
        "subcategory": subcategory,
        "time_frame": time_frame,
        "type": "layer",
        "w": image_size[0],
        "h": image_size[1],
        "id": id
    }
    config_list.append(entry)




def add_marker_to_MapObject_config(config_list, coords, text, path_art, category, subcategory, bSpawn,time_frame = None, bonusType = None, bonusCategory = None, id = None):
    entry = {
        "x": coords[0],
        "y": coords[1],
        "source": str(path_art),
        "category": category,
        "subcategory": subcategory,
        "time_frame": time_frame,
        "type": "marker",
        "text": text,
        "spawn": bSpawn, # important for color
        "bonusType": bonusType,
        "bonusCategory": bonusCategory,
        "id": id
    }
    config_list.append(entry)


def is_in_area(rectangle, exceptions, tile):
    x, y = tile
    exceptions = set(exceptions)
    (x1, y1), (x2, y2) = rectangle
    return x1 <= x <= x2 and y1 <= y <= y2 and (x, y) not in exceptions



def add_terrain_exceptions(tArea, LExceptions, dTileMap):
    
    (x1, y1), (x2, y2) = tArea
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            if dTileMap[transform_coordinates((x, y))]["plot"] == "PLOT_OCEAN":
                LExceptions.append((x, y))
    

def convert_list_to_area_and_exceptions(lCoords):
    if not lCoords:
        return ((0, 0), (0, 0)), []
    
    x_values = [coor[0] for coor in lCoords]
    y_values = [coor[1] for coor in lCoords]
    
    x_min, x_max = min(x_values), max(x_values)
    y_min, y_max = min(y_values), max(y_values)
    
    area = ((x_min, y_min), (x_max, y_max))
    exceptions = []
    for x in range(x_min, x_max + 1):
        for y in range(y_min, y_max + 1):
            if (x, y) not in lCoords:
                exceptions.append((x, y))
    
    return area, exceptions



def measure(func,*args, **kwargs):
    start = time.perf_counter()
    print(f"Starting {func.__name__}... ")
    func(*args, **kwargs)
    end = time.perf_counter()
    duration = end - start
    print(f"Finished {func.__name__} in {duration:.6f}s ")

    with open("time.log", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | {func.__name__} | {duration:.6f}s\n")

    return duration

def start_new_log(name):
    with open("time.log", "a", encoding="utf-8") as f:
        f.write("="*50 + "\n")
        f.write(f"New log started at {time.strftime('%Y-%m-%d %H:%M:%S')} for {name}\n")




def crop_image_to_content(image):
    # Get bounding box of non-transparent pixels
    bbox = image.getbbox()
    w,h = image.size
    offset = (bbox[0], h-bbox[3]) if bbox else (0, 0)
    if bbox:
        return image.crop(bbox), offset
    else:
        return image, offset  # Return original if no content found

