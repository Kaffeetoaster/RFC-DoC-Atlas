from PIL import Image
from pathlib import Path
from python.helper.helper import measure
from config import *

def delete_black_borders(image):
    """Trim consecutive rows of non-transparent black pixels from both ends."""
    def is_black_row(y):
        row = image.crop((0, y, image.width, y + 1)).convert("RGBA")
        extrema = row.getextrema()
        return all(channel == (0, 0) for channel in extrema[:3]) and extrema[3][0] > 0

    top = 0
    bottom = image.height
    while top < bottom and is_black_row(top):
        top += 1
    while bottom > top and is_black_row(bottom - 1):
        bottom -= 1

    if top == bottom:
        return image
    return image.crop((0, top, image.width, bottom))





def create_master_map(image_path,output_path, tile_size, Dim_X, Dim_Y, ingame_tile_size, ingame_dim_x, ingame_dim_y):
    # loads a map img, scales it and adds transparent bars on top and bottom to make it fit the tile grid better.
    # assumes all the numbers add up properly and no rounding occurs!!
    # assumes, that the map is already horizontally wrapped and only contains the actual map!
    
    offset =  (Dim_Y*tile_size- ingame_tile_size*ingame_dim_y )/2

    img = Image.open(image_path)
    img = img.resize((ingame_dim_x*ingame_tile_size, ingame_dim_y*ingame_tile_size), Image.Resampling.LANCZOS)
    res = Image.new("RGBA", (Dim_X*tile_size, Dim_Y*tile_size), (0, 0, 0, 0))
    res.paste(img, (0, int(offset)))
    print(f"saving master map to {output_path}")
    res.save(output_path)

def slice_image_to_tiles(image_path, output_folder, zoom_levels, tile_size):
    img = Image.open(image_path)
   
    for z, scale in zoom_levels.items():
        w = int(img.width * scale)
        h = int(img.height * scale)
        print(f"Processing zoom level {z} with {w/tile_size * h/tile_size} tiles")
        level_img = img.resize((w, h), Image.Resampling.LANCZOS)


        
        for x in range(0, w, tile_size):
            for y in range(0, h, tile_size):
                tile = level_img.crop((x, y, x + tile_size, y + tile_size))

                y = y-h  ## some weird stuff about leaflet tile coordinates and my overlays and stuff.
                # probalbly something to do with the fact, that civ coordinates start bottom left.
                if tile.getbbox() is not None:  # check if the tile is fully transparent
                   
                    filename = Path(output_folder) / f"{z}/{x//tile_size}/{y//tile_size}.webp"
                    filename.parent.mkdir(parents=True, exist_ok=True)
                    tile.save(filename, "WEBP", quality=80, method=6)
                else :
                    print(f"Skipping fully transparent tile at zoom {z}, x={x//tile_size}, y={y//tile_size}")
        



image_path = "input/master_new.png"
output_folder = OUTPUT_PATH / "maps/tiles"

Image.MAX_IMAGE_PIXELS = 300_000_000
measure(create_master_map, "input/master.png", "input/master_new.png",
        MAP_TILE_SIZE_PX, MAP_DIM_X, MAP_DIM_Y,
        PLOT_SIZE_SLICING_PX, PLOT_DIM_X, PLOT_DIM_X
        )
measure(slice_image_to_tiles, image_path, output_folder, ZOOM_LEVEL_FACTORS, MAP_TILE_SIZE_PX)