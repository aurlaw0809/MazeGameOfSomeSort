import ast
import os

import stored_variables

SCREEN_SIZE = stored_variables.SCREEN_SIZE
PIXEL_SCALER = stored_variables.PIXEL_SCALER
PIXEL_SCALER_UI = stored_variables.PIXEL_SCALER_UI
SCREEN_PADDING = stored_variables.SCREEN_PADDING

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
    p_player = p_map_data['player']
    p_walls = p_map_data['walls']
    p_floors = p_map_data['floors']
    p_keys = p_map_data['keys']
    p_water = p_map_data['water']
    p_npcs = p_map_data['npcs']
    p_end_block = p_map_data['end']

    bg_colour = p_map_data['bg_colour']
    bg_image = p_map_data['bg_image']
    bg_image_pos = p_map_data['bg_image_pos']
    bg_image_dimensions = p_map_data['bg_image_dimensions']

    walls, glass_walls = convert_walls(p_walls, p_dimensions)
    floors = convert_floors(p_floors, p_dimensions)
    water = convert_water(p_water, p_dimensions)
    keys, scavenger = convert_keys(p_keys)
    npcs = convert_npcs(p_npcs)
    player = convert_player(p_player, p_start)
    end_block = [None, convert_pos(p_end_block), 16 * PIXEL_SCALER]

    return walls, glass_walls, floors, water, keys, scavenger, npcs, player, end_block, bg_colour, bg_image, bg_image_pos, bg_image_dimensions

def convert_walls(p_walls, p_dimensions):
    cols, rows = p_dimensions[0], p_dimensions[1]
    walls = []
    glass_walls = []

    for col in range(cols):
        for row in range(rows):
            if p_walls[row][col] != '':
                if p_walls[row][col] == 'G':
                    image = 'assets/walls/big_window.png'
                    glass_walls.append([None, convert_pos((col, row)), 16 * PIXEL_SCALER, image])

                else:
                    wallpaper_type = (p_walls[row][col])[1]

                    wall_to_left = False
                    wall_to_right = False
                    wall_to_top = False
                    wall_to_bottom = False

                    if row != 0:
                        if p_walls[row-1][col] != '':
                            if (p_walls[row-1][col])[0] == 'W':
                                wall_to_top = True

                    if row != rows-1:
                        if p_walls[row+1][col] != '':
                            if (p_walls[row+1][col])[0] == 'W':
                                wall_to_bottom = True

                    if col != 0:
                        if p_walls[row][col-1] != '':
                            if (p_walls[row][col-1])[0] == 'W':
                                wall_to_left = True

                    if col != cols-1:
                        if p_walls[row][col+1] != '':
                            if (p_walls[row][col+1])[0] == 'W':
                                wall_to_right = True

                    thick = wall_to_top

                    if not wall_to_right and not wall_to_left:
                        wall_type = 4
                        if not wall_to_top:
                            border_type = 5
                        else:
                            border_type = 4
                    elif wall_to_right and wall_to_left:
                        wall_type = 2
                        if not wall_to_top:
                            border_type = 2
                        else:
                            border_type = 7
                    elif wall_to_right:
                        wall_type = 1
                        if not wall_to_top:
                            border_type = 1
                        else:
                            border_type = 6
                    else:
                        wall_type = 3
                        if not wall_to_top:
                            border_type = 3
                        else:
                            border_type = 8

                    if wall_to_bottom:
                        border_orientation = 'vertical'
                    else:
                        border_orientation = 'horizontal'

                    bottom_image = f'assets/walls/{wallpaper_type}/B{wall_type}.png'
                    top_image = f'assets/walls/{wallpaper_type}/T{wall_type}.png'
                    border_image = f'assets/walls/borders/white/{border_orientation}_{border_type}.png'

                    walls.append([None, convert_pos((col, row)), 16 * PIXEL_SCALER, [bottom_image, top_image, border_image], thick])

    return walls, glass_walls

def convert_floors(p_floors, p_dimensions):
    cols, rows = p_dimensions[0], p_dimensions[1]
    floors = []

    for row in range(rows):
        for col in range(cols):
            if p_floors[row][col] != '':
                floor_type = (p_floors[row][col])[1]
                floors.append([None, convert_pos((col, row)), 16 * PIXEL_SCALER, f'assets/floors/{floor_type}.png'])

    return floors

def convert_water(p_water, p_dimensions):
    water = []

    for thing in p_water:
        water.append([None, convert_pos(thing), 16 * PIXEL_SCALER])

    return water

def convert_keys(p_keys):
    keys = []
    scavenger = []

    for key in p_keys:
        button_images = [f'assets/buttons/{key[0]}/1.png', f'assets/buttons/{key[0]}/3.png', f'assets/buttons/{key[0]}/2.png']
        length_key_images = len(os.listdir(f'assets/doors/{key[0]}')) - 2
        key_images = [f'assets/doors/{key[0]}/{i+1}.png' for i in range(length_key_images)]
        door_images = [f'assets/doors/{key[0]}/DC.png', f'assets/doors/{key[0]}/DO.png']

        if key[1] is not None:
            pos = convert_pos((key[1][0] + 2 / 16, key[1][1] - 3 / 16))
            on_map = True
        else:
            pos = convert_pos((0, 0))
            on_map = False

        keys.append([key[0], pos, 11 * PIXEL_SCALER, key_images, None, convert_pos(key[2]), 17 * PIXEL_SCALER, door_images, on_map])

        button_row = len(scavenger)%2
        button_col = len(scavenger)//2

        scavenger.append([SCREEN_PADDING + 16 * (8 + button_col) * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI * (button_row+1), 16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None, button_images])

    return keys, scavenger

def convert_npcs(p_npcs):
    npcs = []

    for npc in p_npcs:
        length_npc_images = len(os.listdir(f'assets/npcs/{npc[0]}')) - 1
        npc_images = [f'assets/npcs/{npc[0]}/{i+1}.png' for i in range(length_npc_images)]
        pos = convert_pos((npc[1][0], npc[1][1] - 4 / 16))
        npcs.append([npc[0], pos, 16 * PIXEL_SCALER, npc_images, f'assets/npcs/{npc[0]}/icon.png', npc[2]])

    return npcs

def convert_player(p_player, p_start):
    images = {}

    for direction in ['S', 'A', 'D', 'W']:
        images[direction] = [
            f'assets/{p_player}/{direction}{i}.png'
            for i in range(7)
        ]

    player = [p_player, convert_pos(p_start), 16 * PIXEL_SCALER, 10, images]

    return player

def convert_pos(pos):
    x_pos = pos[0] * 16 * PIXEL_SCALER
    y_pos = pos[1] * 16 * PIXEL_SCALER

    return (x_pos, y_pos)

#load_map('map1.txt')