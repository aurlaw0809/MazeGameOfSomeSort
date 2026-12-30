import ast
import os

PIXEL_SCALER = 3
PIXEL_SCALER_UI = 3
BUTTON_PADDING = 70
SCREEN_SIZE = (1200, 600)

def load_map(filename):
    map_data = {}

    with open(filename, 'r') as file:
        contents = file.read()

    tree = ast.parse(contents)

    for node in tree.body:
        if isinstance(node, ast.Assign):
            name = node.targets[0].id
            value = ast.literal_eval(node.value)
            map_data[name] = value

    return convert_format(map_data)

def convert_format(p_map_data):

    p_dimensions = p_map_data['dimensions']
    p_start = p_map_data['start']
    p_walls = p_map_data['walls']
    p_floors = p_map_data['floors']
    p_keys = p_map_data['keys']
    p_water = p_map_data['water']
    p_npcs = p_map_data['npcs']

    walls, glass_walls = convert_walls(p_walls, p_dimensions)
    floors = convert_floors(p_floors, p_dimensions)
    water = convert_water(p_water, p_dimensions)
    keys, scavenger = convert_keys(p_keys, p_dimensions)

def convert_walls(p_walls, p_dimensions):
    rows, cols = p_dimensions[0], p_dimensions[1]
    walls = []
    glass_walls = []

    for row in range(rows):
        for col in range(cols):
            if p_walls[row][col] != '':
                if p_walls[row][col] == 'G':
                    image = 'assets/walls/window.png'
                    glass_walls.append([None, convert_pos((row, col)), 16 * PIXEL_SCALER, image])

                else:
                    wallpaper_type = (p_walls[row][col])[1]

                    wall_to_left = False
                    wall_to_right = False
                    wall_to_top = False
                    wall_to_bottom = False

                    if row != 0:
                        if p_walls[row-1][col][0] == 'W':
                            wall_to_top = True

                    if row != rows-1:
                        if p_walls[row+1][col][0] == 'W':
                            wall_to_bottom = True

                    if col != 0:
                        if p_walls[row][col-1][0] == 'W':
                            wall_to_left = True

                    if col != cols-1:
                        if p_walls[row][col+1][0] == 'W':
                            wall_to_right = True

                    thick = wall_to_top

                    if not wall_to_right and not wall_to_left:
                        wall_type = 4
                    elif wall_to_right and wall_to_left:
                        wall_type = 2
                    elif wall_to_right:
                        wall_type = 1
                    else:
                        wall_type = 3

                    if wall_to_bottom:
                        border_type = 'vertical'
                    else:
                        border_type = 'horizontal'

                    bottom_image = f'assets/walls/{wallpaper_type}/B{wall_type}.png'
                    top_image = f'assets/walls/{wallpaper_type}/T{wall_type}.png'
                    border_image = f'assets/walls/white/{border_type}_{wall_type}.png'

                    walls.append([None, convert_pos((row, col)), 16 * PIXEL_SCALER, [bottom_image, top_image, border_image], thick])

    return walls, glass_walls

def convert_floors(p_floors, p_dimensions):
    rows, cols = p_dimensions[0], p_dimensions[1]
    floors = []

    for row in range(rows):
        for col in range(cols):
            if p_floors[row][col] != '':
                floor_type = (p_floors[row][col])[1]
                floors.append([None, convert_pos((row, col)), 16 * PIXEL_SCALER, f'assets/floors/{floor_type}.png'])

    return floors

def convert_water(p_water, p_dimensions):
    rows, cols = p_dimensions[0], p_dimensions[1]
    water = []

    for row in range(rows):
        for col in range(cols):
            if p_water[row][col] != '':
                water.append([None, convert_pos((row, col)), 16 * PIXEL_SCALER])

    return water

def convert_keys(p_keys, p_dimensions):
    rows, cols = p_dimensions[0], p_dimensions[1]
    keys = []
    scavenger = []

    for key in p_keys:
        button_images = [f'assets/buttons/{key[0]}/1.png', f'assets/buttons/{key[0]}/2.png', f'assets/buttons/{key[0]}/3.png']
        length_key_images = len(os.listdir(f'assets/doors/{key[0]}')) - 2
        key_images = [f'assets/doors/{key[0]}/{i+1}.png' for i in range(length_key_images)]
        door_images = [f'assets/doors/{key[0]}/DC.png', f'assets/doors/{key[0]}/DO.png']

        keys.append([key[0], convert_pos(key[1]), 11 * PIXEL_SCALER, key_images, None, convert_pos(key[2]), 17 * PIXEL_SCALER, door_images])

        button_row = len(scavenger)%2
        button_col = len(scavenger)//2

        scavenger.append([20 + 16 * (8 + button_col) * PIXEL_SCALER_UI, SCREEN_SIZE[1] - BUTTON_PADDING - 16 * PIXEL_SCALER_UI * button_row, 16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None, button_images])

        return keys, scavenger

def convert_pos(pos):
    x_pos = pos[0] * 16 * PIXEL_SCALER
    y_pos = pos[1] * 16 * PIXEL_SCALER

    return (x_pos, y_pos)

#load_map('map1.txt')