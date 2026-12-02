from PIL import Image
from pathlib import Path
from python.helper.helper import measure
import config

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



def create_master_map(image_path,output_path):
    # loads a map img, scales it and adds transparent bars on top and bottom to make it fit the tile grid better.
    # assumes all the numbers add up properly and no rounding occurs!!
    # assumes, that the map is already horizontally wrapped and only contains the actual map!
    Tile_Size = 240
    Dim_X =80
    Dim_Y = 48
    ingame_tile_size = 128
    ingame_dim_x = 150
    ingame_dim_y = 80
    offset =  (Dim_Y*Tile_Size- ingame_tile_size*ingame_dim_y )/2

    img = Image.open(image_path)
    # delete black borders, if any, and scale the image to ingame size
    img = delete_black_borders(img)
    img = img.resize((ingame_dim_x*ingame_tile_size, ingame_dim_y*ingame_tile_size), Image.Resampling.LANCZOS)
    res = Image.new("RGBA", (Dim_X*Tile_Size, Dim_Y*Tile_Size), (0, 0, 0, 0))
    res.paste(img, (0, int(offset)))
    print(f"saving master map to {output_path}")
    res.save(output_path)

def slice_image_to_tiles(image_path, output_folder, zoom_levels):
    img = Image.open(image_path)
    MAP_TILE_SIZE = 240 ## is supposed to be calculated based on max map size.
        # should be 256 ideally.
    for z, scale in zoom_levels.items():
        w = int(img.width * scale)
        h = int(img.height * scale)
        print(f"Processing zoom level {z} with {w/MAP_TILE_SIZE * h/MAP_TILE_SIZE} tiles")
        level_img = img.resize((w, h), Image.Resampling.LANCZOS)


        
        for x in range(0, w, MAP_TILE_SIZE):
            for y in range(0, h, MAP_TILE_SIZE):
                tile = level_img.crop((x, y, x + MAP_TILE_SIZE, y + MAP_TILE_SIZE))

                y = y-h  ## some weird stuff about leaflet tile coordinates and my overlays and stuff.
                # probalbly something to do with the fact, that civ coordinates start bottom left.
                if tile.getbbox() is not None:  # check if the tile is fully transparent
                   
                    filename = Path(output_folder) / f"{z}/{x//MAP_TILE_SIZE}/{y//MAP_TILE_SIZE}.webp"
                    filename.parent.mkdir(parents=True, exist_ok=True)
                    tile.save(filename, "WEBP", quality=80, method=6)
                else :
                    print(f"Skipping fully transparent tile at zoom {z}, x={x//MAP_TILE_SIZE}, y={y//MAP_TILE_SIZE}")
        




ZOOMS = {
    -2: 0.0625,
    -1: 0.125,
    0: 0.25,
    1: 0.5,
    2: 1.0
}
image_path = "input/master_new.png"
output_folder = config.OUTPUT_PATH / "maps/tiles"

Image.MAX_IMAGE_PIXELS = 300_000_000
measure(create_master_map, "input/master.png", "input/master_new.png")
measure(slice_image_to_tiles, image_path, output_folder, ZOOMS)