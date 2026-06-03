import json
import pygame

def load_map(path):
    with open(path, "r") as f:
        return json.load(f)

def compute_tile_size(map_data, screen_size):
    tile_w = (screen_size[0] / map_data["imagewidth"]) * map_data["tilewidth"]
    tile_h = (screen_size[1] / map_data["imageheight"]) * map_data["tileheight"]
    return tile_w, tile_h

def tile_id_to_grid(tile_id, columns):
    return tile_id % columns, tile_id // columns

def build_largest_rectangles(map_data, zone_type, tile_size):
    columns = map_data["columns"]
    rows = map_data["tilecount"] // columns
    tile_w, tile_h = tile_size

    grid = [[False] * columns for _ in range(rows)]

    for tile in map_data["tiles"]:
        if tile.get("type") == zone_type:
            x, y = tile_id_to_grid(tile["id"], columns)
            grid[y][x] = True

    used = [[False] * columns for _ in range(rows)]
    rects = []

    for y in range(rows):
        for x in range(columns):
            if not grid[y][x] or used[y][x]:
                continue

            width = 1
            while x + width < columns and grid[y][x + width] and not used[y][x + width]:
                width += 1

            height = 1
            while y + height < rows:
                if any(
                    not grid[y + height][x + dx] or used[y + height][x + dx]
                    for dx in range(width)
                ):
                    break
                height += 1

            for dy in range(height):
                for dx in range(width):
                    used[y + dy][x + dx] = True

            rects.append(
                pygame.Rect(
                    x * tile_w,
                    y * tile_h,
                    width * tile_w,
                    height * tile_h,
                )
            )

    return rects


def get_all_interaction_zones(map_data, zone_types, tile_size):
    return {
        zone: build_largest_rectangles(map_data, zone, tile_size) for zone in zone_types
    }

def load_fridge(tile_id, map_data, tile_size):
    tile_w, tile_h = tile_size
    columns = map_data["columns"]

    image = pygame.image.load("assets/supplies/Frigo.png").convert_alpha()
    image = pygame.transform.scale(image, (225, 140))

    x, y = tile_id_to_grid(tile_id, columns)
    pos = pygame.Vector2(x * tile_w, y * tile_h)
    rect = image.get_rect(topleft=pos)

    return image, pos, rect

def load_broche(tile_id, map_data, tile_size):
    tile_w, tile_h = tile_size
    columns = map_data["columns"]

    image = pygame.image.load("assets/supplies/brochepleine.png").convert_alpha()
    image = pygame.transform.scale(image, (80, 140))

    x, y = tile_id_to_grid(tile_id, columns)
    pos = pygame.Vector2(x * tile_w, y * tile_h)
    rect = image.get_rect(topleft=pos)

    return image, pos, rect

def load_preparation(tile_id, map_data, tile_size):
    tile_w, tile_h = tile_size
    columns = map_data["columns"]

    image = pygame.image.load("assets/supplies/Caisse2.png").convert_alpha()
    image = pygame.transform.scale(image, (120, 180))

    x, y = tile_id_to_grid(tile_id, columns)
    pos = pygame.Vector2(x * tile_w, y * tile_h)
    rect = image.get_rect(topleft=pos)

    return image, pos, rect