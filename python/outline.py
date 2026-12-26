from PIL import Image, ImageDraw, ImageFont
from python.helper.helper import *
from pathlib import Path
import config


def create_tile_outline(image_width, image_height, tiles_x, tiles_y, output_path, json_config):
    
    # Create transparent image
    img = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Calculate tile size from counts
    tile_width = image_width / tiles_x
    tile_height = (image_height) / tiles_y
    print(f"tilewidth in pixels: {tile_width}")
    print(f"tileheigth in pixels: {tile_height}")
    

    # Draw vertical lines
    for i in range(tiles_x + 1):
        x = int(round(i * tile_width))
        draw.line([(x, 0), (x, image_height)], fill=(0, 0, 0, 200), width=1)

    # Draw horizontal lines
    offset_y = 0
    for i in range(tiles_y + 1):
        y = int(round(i * tile_height)) + offset_y
        draw.line([(0, y), (image_width, y)], fill=(0, 0, 0, 200), width=1)


    # Draw tile coordinates    
    for x in range(tiles_x):
        for y in range(tiles_y):
            tile_x = x * tile_width
            tile_y = (tiles_y-y-1) * tile_height
            text = f"{x} {y}"
            text_position = (tile_x + 1, tile_y + 1)  # Adjust position as needed
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 8)
            draw.text(text_position, text, fill=(0, 0, 0, 200), font=font_small)
    # Save image
    img.save(output_path, lossless=True)
    add_layer_to_MapObject_config(config_list = json_config, category = "Grid", subcategory = "Grid", image_path=Path(output_path).relative_to(config.OUTPUT_PATH), image_size=(image_width, image_height))

