import os
import pygame as p
from PIL import Image

# 1. Define the location logic: (Start_Column, Start_Row, Width_in_Tiles, Height_in_Tiles)
# Note: We use Column (X) and Row (Y) indices, starting at 0.
tileset_items_loc = {
    # Starts at col 0, row 0, 5 tiles wide, 2 high
    "castle":           (0, 0, 5, 2),
    "tower":            (5, 0, 2, 2),
    "flag":             (7, 0, 2, 2),
    "arch":             (9, 0, 1, 2),
    "wall":             (10, 0, 1, 2),
    "ruins_pillar":     (0, 4, 2, 1),
    "tall_tower":       (2, 2, 1, 3),
    "small_tree":       (3, 4, 1, 1),
    "big_tree":         (4, 4, 1, 2),
    "bush":             (5, 4, 1, 1),
    "sakura":           (6, 3, 3, 2),
    "fence_begin":      (9, 4, 1, 1),
    "fence_end":        (9, 3, 1, 1),
    "big_board":        (11, 3, 1, 1),
    "small_board":      (12, 3, 1, 1),
    "weath_begin":      (10, 4, 1, 1),
    "weath_mid":        (11, 4, 1, 1),
    "weath_end":        (12, 4, 1, 1),
    "archer_barracks":  (13, 3, 3, 1),
    "small_house":      (14, 4, 1, 1),
    "knight_barracks":  (0, 5, 2, 2),
    "well":             (2, 6, 1, 1),
    "market_stall":     (3, 6, 2, 1),
    "coastal_house":    (5, 5, 4, 2),
    "ship":             (9, 5, 3, 2),
    "bon_fire_frame":   (12, 5, 3, 2),
    "bottom_line":      (15, 5, 1, 1),
    "top_line":         (15, 6, 1, 1),
}

default_map_layout = [
    [0 for _ in range(65)] for _ in range(24)
]

class TileMap:
    def __init__(self, screen):
        self.scr = screen
        self.scale = 2
        self.height = 25
        self.width = 36
        self.tilesize = 16 * self.scale
        self.map_data = default_map_layout

    def item_picker(self, item_name):
        filepath = f"assets/tileset/items/{item_name}.png"
        try:
            image = Image.open(filepath)
            print(
                f"Loaded item: {filepath} ({image.size[0]}x{image.size[1]} px)")
            return image
        except FileNotFoundError:
            print(f"Error: The item file {filepath} was not found.")
            return None

    def extract_and_save(self, items_dict):
        filepath = "assets/tileset/castle-tileset.png"
        output_folder = "assets/tileset/items"
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        try:
            # Load the full tileset image
            full_image = Image.open(filepath)
            print(
                f"Loaded tileset: {filepath} ({full_image.size[0]}x{full_image.size[1]} px)")

            for name, (col, row, width, height) in items_dict.items():
                # Calculate pixel coordinates
                # Left = Column * TileSize
                # Top = Row * TileSize
                # Right = (Column + Width) * TileSize
                # Bottom = (Row + Height) * TileSize

                left = col * self.tilesize
                top = row * self.tilesize
                right = (col + width) * self.tilesize
                bottom = (row + height) * self.tilesize

                # Perform the crop
                item_image = full_image.crop((left, top, right, bottom))

                # Save the file
                save_path = os.path.join(output_folder, f"{name}.png")
                item_image.save(save_path)
                print(f"Saved: {name}.png")

        except FileNotFoundError:
            print("Error: The image file was not found.")
    
    def builder_view(self):
        pass
    
    def draw(self):
        for row in range(self.height):
            for col in range(self.width):
                tile_x = col * self.tilesize
                tile_y = row * self.tilesize
                p.draw.rect(self.scr, (150, 150, 150),
                            (tile_x, tile_y, self.tilesize, self.tilesize), 1)



class TDGame():
    def __init__(self, screen):
        print("Game initialized")
        self.screen = screen
        self.tileset = TileMap(screen)
        

    def draw(self):
        self.tileset.draw()
