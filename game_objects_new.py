import pygame
import random
import numpy as np
import stored_variables
from button_class import Button

SCREEN_SIZE = stored_variables.SCREEN_SIZE
PIXEL_SCALER = stored_variables.PIXEL_SCALER
PIXEL_SCALER_UI = stored_variables.PIXEL_SCALER_UI

class GameObject:
    def __init__(self, controller, name, pos, size, solid, transparent, interactable, image, colour):
        self.controller = controller
        self.name = name
        self.pos = pos
        self.size = size
        self.solid = solid
        self.transparent = transparent
        self.interactable = interactable
        self.interaction_radius = 10 * PIXEL_SCALER
        self.image = image
        if self.image is not None:
            self.image = pygame.image.load(self.image).convert_alpha()
            self.image = pygame.transform.scale(self.image, (self.size, self.image.get_height() * self.size / self.image.get_width()))
            self.image_rect = pygame.Rect(self.pos[0], self.pos[1] - self.image.get_height(), self.size, self.image.get_height() / self.image.get_width() * self.size)
        self.colour = colour
        if colour is None:
            self.colour = pygame.Color('red')
        self.collision_rect = pygame.Rect(self.pos[0], self.pos[1] - self.size, self.size, self.size)

    def __repr__(self):
        return f'GameObject(name: {self.name}, pos: {self.pos}, size: {self.size}, solid: {self.solid}, transparent: {self.transparent})'

    def get_name(self):
        return self.name
    def get_pos(self):
        return self.pos
    def get_size(self):
        return self.size
    def get_solid(self):
        return self.solid
    def get_transparent(self):
        return self.transparent
    def get_interactable(self):
        return self.interactable
    def get_interaction_radius(self):
        return self.interaction_radius
    def get_collision_rect(self):
        return self.collision_rect

    def collides_with_point(self, point):
        return self.collision_rect.collidepoint(point)

    def draw(self, screen, offset):
        if self.image is None:
            self.draw_collision_rect(screen, offset)
        else:
            self.image_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.image.get_height() - offset[1], self.size, self.image.get_height() / self.image.get_width() * self.size)
            screen.blit(self.image, self.image_rect)

    def draw_collision_rect(self, screen, offset):
        drawn_collision_rect = pygame.Rect(self.collision_rect.x - offset[0], self.collision_rect.y  - offset[1], self.collision_rect.width, self.collision_rect.height)
        pygame.draw.rect(screen, self.colour, drawn_collision_rect)

    def draw_interaction_circle(self, screen, offset):
        pygame.draw.circle(screen, self.colour, (self.pos[0] + self.size//2 - offset[0], self.pos[1] - self.size//2 - offset[1]), self.interaction_radius)

    def interact(self):
        pass

class Floor(GameObject):
    def __init__(self, controller, name, pos, size, image, solid=False, transparent=True, interactable=False, colour=None):
        GameObject.__init__(self, controller, name, pos, size, solid, transparent, interactable, image, colour)

class Water(GameObject):
    def __init__(self, controller, name, pos, size, image='assets/floors/water.png', solid=True, transparent=True, interactable=False, colour=None):
        GameObject.__init__(self, controller, name, pos, size, solid, transparent, interactable, image, colour)
        self.image.set_alpha(128)

class EndBlock(GameObject):
    def __init__(self, controller, name, pos, size, image='assets/walls/empty.png', solid=False, transparent=True, interactable=False, colour=None):
        GameObject.__init__(self, controller, name, pos, size, solid, transparent, interactable, image, colour)


class Wall(GameObject):
    def __init__(self, controller, name, pos, size, images, thick,solid=True, transparent=False, interactable=False, image=None, colour=None):
        GameObject.__init__(self, controller, name, pos, size, solid, transparent, interactable, image, colour)

        if thick:
            self.wall_height = PIXEL_SCALER * 16
        else:
            self.wall_height = PIXEL_SCALER * 4

        self.collision_rect = pygame.Rect(self.pos[0], self.pos[1] - self.wall_height, self.size, self.wall_height)
        self.images = images
        self.lower_image = pygame.image.load(images[0]).convert_alpha()
        self.lower_image = pygame.transform.scale(self.lower_image, (self.size, self.size))
        self.upper_image = pygame.image.load(images[1]).convert_alpha()
        self.upper_image = pygame.transform.scale(self.upper_image, (self.size, self.size))
        self.border_image = pygame.image.load(images[2]).convert_alpha()
        self.border_image = pygame.transform.scale(self.border_image, (self.size, self.size))

    def draw(self, screen, offset):
        lower_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.size- offset[1], self.size, self.size)
        upper_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.size * 2 - offset[1], self.size, self.size)
        screen.blit(self.lower_image, lower_rect)
        screen.blit(self.upper_image, upper_rect)

    def draw_border(self, screen, offset):
        upper_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.size * 2 - offset[1], self.size, self.size)
        screen.blit(self.border_image, upper_rect)

class GlassWall(Wall):
    def __init__(self, controller, name, pos, size, image, thick=False):
        Wall.__init__(self, controller, name, pos, size, [image, image, image], thick, solid=True, transparent=True, interactable=False, image=None, colour=None)
        self.lower_image = pygame.image.load(self.images[0]).convert_alpha()
        self.lower_image = pygame.transform.scale(self.lower_image, (self.size, self.size * 2))

    def draw(self, screen, offset):
        surface = pygame.Surface((self.size, self.size * 2), pygame.SRCALPHA)
        surface.fill((207, 255, 249, 100))
        screen.blit(surface, (self.pos[0] - offset[0], self.pos[1] - self.size * 2 - offset[1]))
        lower_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.size * 2 - offset[1], self.size, self.size * 2)
        screen.blit(self.lower_image, lower_rect)


#--------------------------------------------------------------------------------------------------------------------------------------------------------------------------
#__init__

class Player(GameObject):
    def __init__(self, controller, name, pos, size, speed, images):
        GameObject.__init__(self, controller, name, pos, size, solid = True, transparent = False, interactable = False, image = None, colour = None)

        self.speed = speed

        self.collision_rect = pygame.Rect(self.pos[0] + self.size / 4, self.pos[1] - self.size /2, self.size / 2, self.size / 2)
        self.drawn_collision_rect = pygame.Rect(self.collision_rect.x, self.collision_rect.y, self.size // 2, self.size // 2)

        self.direction = 'S'
        self.moving = False
        self.walking_slower_down = 0

        self.images = images
        self.image = None
        self.image_rect = None
        self.update_image((0, 0))
        self.image_index = 0

        self.shadow_image = None
        self.shadow_pos = None
        self.s_direction = 0
        self.s_angle = 315
        self.s_length = 1
        self.s_end_pos_rect = None
        self.shadow_clipped = False

        self.rotating_c = False
        self.rotating_ac = False

        self.s_colour = (30, 30, 30, 100)

        self.update_shadow_image()

        self.interacting_npc = None

    def __repr__(self):
        return f'Player(name: {self.name}, pos: {self.pos}, size: {self.size}, solid: {self.solid}, transparent: {self.transparent}, speed: {self.speed}, s_angle: {self.s_angle}, s_length: {self.s_length})'

#--------------------------------------------------------------------------------------------------------------------------------------------------------------------------
#getters

    def get_s_end_pos_rect(self):
        return self.s_end_pos_rect
    def get_s_end_pos(self):
        return self.s_end_pos_rect.x, self.s_end_pos_rect.y

    def get_speed(self):
        return self.speed

    def get_s_direction(self):
        return self.s_direction
    def get_s_angle(self):
        return self.s_angle
    def get_s_length(self):
        return self.s_length

    def get_rotating_c(self):
        return self.rotating_c
    def get_rotating_ac(self):
        return self.rotating_ac

    def get_direction(self):
        return self.direction
    def get_moving(self):
        return self.moving
    def get_walking_slower_down(self):
        return self.walking_slower_down
    def get_shadow_clipped(self):
        return self.shadow_clipped

    def get_interacting_npc(self):
        return self.interacting_npc

#--------------------------------------------------------------------------------------------------------------------------------------------------------------------------
#setters

    def set_rotating_c(self, rotating_c):
        self.rotating_c = rotating_c
    def set_rotating_ac(self, rotating_ac):
        self.rotating_ac = rotating_ac

    def set_direction(self, direction):
        self.direction = direction
    def set_moving(self, moving):
        self.moving = moving

    def set_interacting_npc(self, npc):
        self.interacting_npc = npc

    def increment_walking_slower_down(self):
        self.walking_slower_down += 1
        self.walking_slower_down %= 5
        if self.walking_slower_down == 0:
            self.image_index += 1
            self.image_index %= 7

#--------------------------------------------------------------------------------------------------------------------------------------------------------------------------
#finding position and moving player, setters with conditions

    def find_next_location(self, key):
        if key == 'W':
            return self.pos[0], self.pos[1] - 1
        elif key == 'A':
            return self.pos[0] - 1, self.pos[1]
        elif key == 'S':
            return self.pos[0], self.pos[1] + 1
        elif key == 'D':
            return self.pos[0] + 1, self.pos[1]
        return None

    def move(self, key):
        pos_offset = ((self.find_next_location(key)[0] - self.pos[0]), (self.find_next_location(key)[1] - self.pos[1]))
        self.pos = self.find_next_location(key)
        self.collision_rect = pygame.Rect(self.pos[0] + self.size / 4, self.pos[1] - self.size /2, self.size / 2, self.size / 2)
        self.image_rect.move(pos_offset)

    def move_to_pos(self, pos):
        self.pos = pos
        self.collision_rect = pygame.Rect(self.pos[0] + self.size / 4, self.pos[1] - self.size /2, self.size / 2, self.size / 2)
        self.image_rect.move(self.pos[0], self.pos[1])

#--------------------------------------------------------------------------------------------------------------------------------------------------------------------------
#changing shape of shadow, setters with keys

    def s_rotate(self, key):
        if key == 'P':
            self.s_angle += 4
        elif key == 'O':
            self.s_angle -= 4
        self.s_angle %= 360

    def s_lengthen(self, key):
        if key == 'K':
            self.s_length -= .5
            if self.s_length <= 0:
                self.s_length = 0
        elif key == 'L':
            self.s_length += .5
            if self.s_length >= 4:
                self.s_length = 4

    def s_rotate_by(self, degrees):
        self.s_angle += degrees
        self.s_angle %= 360

#--------------------------------------------------------------------------------------------------------------------------------------------------------------------------
#updating images

    def update_image(self, offset):
        if self.moving:
            self.increment_walking_slower_down()
        else:
            self.image_index = 0
        self.image = pygame.image.load(self.images[self.direction][self.image_index]).convert_alpha()
        ratio = self.size / self.image.get_width()
        self.image = pygame.transform.scale(self.image, (self.size, self.image.get_height() * ratio))
        self.image_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.image.get_height() - offset[1] , self.image.get_width(), self.image.get_height())

    def draw_player(self, screen, offset):
        self.update_image(offset)
        self.update_shadow_image()
        if self.s_length != 0:
            screen.blit(self.shadow_image, (self.shadow_pos[0] - offset[0], self.shadow_pos[1] - offset[1]))
        screen.blit(self.image, self.image_rect)

        """
        pygame.draw.rect(screen, 'red', self.image_rect)
        pygame.draw.rect(screen, 'blue', self.collision_rect)
        pygame.draw.rect(screen, 'green', self.s_end_pos_rect)
        """

    def draw_player_separate(self, screen, offset):
        self.update_image(offset)
        screen.blit(self.image, self.image_rect)

        '''
        drawn_s_end_pos_rect = (self.s_end_pos_rect.x - offset[0], self.s_end_pos_rect.y - offset[1], self.s_end_pos_rect.width, self.s_end_pos_rect.height)
        pygame.draw.rect(screen, 'green', drawn_s_end_pos_rect)

        self.drawn_collision_rect = pygame.Rect(self.collision_rect.x - offset[0], self.collision_rect.y - offset[1], self.size // 2, self.size // 2)
        pygame.draw.rect(screen, 'blue', self.drawn_collision_rect)
        '''


    def draw_shadow_separate(self, screen, offset, objects):
        self.update_shadow_image()
        self.clip_shadow(objects)
        if self.s_length != 0:
            screen.blit(self.shadow_image, (self.shadow_pos[0] - offset[0], self.shadow_pos[1] - offset[1]))

    def make_shadow_image(self):
        width, height = self.image.get_size()

        new_image = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(height):
            for x in range(width):
                pixel = self.image.get_at((x, y))
                if pixel.a != 0:
                    new_image.set_at((x, y), self.s_colour)
        return new_image

    def shear_image(self, offset):
        width, height = self.shadow_image.get_size()

        new_width = width + abs(offset)
        result = pygame.Surface((new_width, height), pygame.SRCALPHA)

        for y in range(height):
            x_offset = int(offset * (height - y) / height)

            if offset < 0:
                x_offset += abs(offset)

            for x in range(width):
                pixel = self.shadow_image.get_at((x, y))
                result.set_at((int(x + x_offset), int(y)), pixel)

        return result

    def update_shadow_image(self):

        move_vector = pygame.Vector2(self.s_length * self.image.get_height(), 0).rotate(self.s_angle)
        self.shadow_image = self.make_shadow_image()
        self.shadow_image = pygame.transform.smoothscale(self.shadow_image, (self.size, abs(move_vector.y)))

        self.shadow_image = self.shear_image(move_vector[0])

        if 270 <= self.s_angle <= 360 or 0 <= self.s_angle <= 90:
            corner_x = self.pos[0]
            r_corner_x = corner_x + self.shadow_image.get_width() - self.size
        else:
            corner_x = self.pos[0] - self.shadow_image.get_width() + self.image.get_width()
            r_corner_x = corner_x

        if 0 <= self.s_angle <= 180:
            corner_y = self.pos[1]
            r_corner_y = self.pos[1] + self.shadow_image.get_height() - self.size / 2
            self.shadow_image = pygame.transform.flip(self.shadow_image, False, True)
        else:
            corner_y = self.pos[1] - self.shadow_image.get_height()
            r_corner_y = corner_y - self.size / 2

        self.shadow_pos = (corner_x, corner_y)
        self.s_end_pos_rect = pygame.Rect(r_corner_x + self.size / 4, r_corner_y, self.size / 2, self.size / 2)

#----------------

    def clip_shadow(self, obstacles):

        width, height = self.shadow_image.get_size()

        origin_x = self.pos[0] + self.size / 2
        origin_y = self.pos[1]

        rects = [obstacle.get_collision_rect() for obstacle in obstacles if not obstacle.get_transparent()]

        xs = (self.shadow_pos[0] + np.arange(width)).astype(int)[:, None]
        ys = (self.shadow_pos[1] + np.arange(height)).astype(int)[None, :]

        dx = xs - origin_x
        dy = ys - origin_y

        blocked = np.zeros((width, height), dtype=bool)

        for rect in rects:
            with np.errstate(divide='ignore', invalid='ignore'):
                tx1 = np.divide(
                    rect.left - origin_x, dx,
                    out=np.zeros_like(dx, dtype=float),
                    where=dx != 0
                )

                tx2 = np.divide(
                    rect.right - origin_x - 1, dx,
                    out=np.zeros_like(dx, dtype=float),
                    where=dx != 0
                )

                ty1 = np.divide(
                    rect.top - origin_y, dy,
                    out=np.zeros_like(dy, dtype=float),
                    where=dy != 0
                )

                ty2 = np.divide(
                    rect.bottom - origin_y - 1, dy,
                    out=np.zeros_like(dy, dtype=float),
                    where=dy != 0
                )

            x_enter = np.where(dx == 0, np.full_like(dx, -np.inf, dtype=float), np.minimum(tx1, tx2))
            x_exit = np.where(dx == 0, np.full_like(dx, np.inf, dtype=float), np.maximum(tx1, tx2))

            y_enter = np.where(dy == 0, np.full_like(dy, -np.inf, dtype=float), np.minimum(ty1, ty2))
            y_exit = np.where(dy == 0, np.full_like(dy, np.inf, dtype=float), np.maximum(ty1, ty2))

            x_valid = (dx != 0) | (
                    (origin_x >= rect.left) & (origin_x <= rect.right)
            )

            y_valid = (dy != 0) | (
                    (origin_y >= rect.top) & (origin_y <= rect.bottom)
            )

            entry = np.maximum(x_enter, y_enter)
            exit = np.minimum(x_exit, y_exit)

            intersection = (
                    x_valid &
                    y_valid &
                    (entry <= exit) &
                    (exit > 0.000001) &
                    (entry <= 1)
            )

            blocked |= intersection

        alpha = pygame.surfarray.pixels_alpha(self.shadow_image)

        if height >= 1:

            if 0 < self.s_angle <= 180:
                furthest_row = height - 1
                # have to -1 as it's a row index
            else:
                furthest_row = 0

            visible_pixels = alpha[:, furthest_row] > 0
            blocked_pixels = blocked[:, furthest_row]

            total_pixels = np.count_nonzero(visible_pixels)
            clipped_pixels = np.count_nonzero(blocked_pixels & visible_pixels)

            if total_pixels > 0:
                clipped_percentage = clipped_pixels / total_pixels
            else:
                clipped_percentage = 0

        else:
            clipped_percentage = 0

        self.shadow_clipped = clipped_percentage > 0.5

        alpha[blocked] = 0
        del alpha















class Key(GameObject):
    def __init__(self, controller, name, pos, size, key_images, colour, door_pos, door_size, door_images, on_map):
        GameObject.__init__(self, controller, name, pos, size, False, True, True, None, colour)
        self.image = pygame.image.load(key_images[0]).convert_alpha()
        self.on_map = on_map
        self.key_images = key_images
        self.animate = 0
        self.index = 0
        self.slower_down = 0
        self.key_found = False
        self.door = Door(controller, f'{name}_door', door_pos, door_size, door_images, colour, None)
        self.interaction_radius = 15 * PIXEL_SCALER
        self.button = None

    def __repr__(self):
        return f'Key(name: {self.name}, pos: {self.pos}, size: {self.size}, colour: {self.colour}, button: {self.button})'

    def get_key_found(self):
        return self.key_found
    def get_colour(self):
        return self.colour
    def get_on_map(self):
        return self.on_map

    def add_button(self, button):
        self.button = button
        self.door.add_button(button)

    def set_key_found(self):
        self.key_found = True
        self.button.make_active()

    def draw(self, screen, offset):
        if self.on_map:
            self.slower_down += 1
            self.slower_down %= 10
            if self.slower_down == 0:
                if self.index == 0:
                    self.animate = random.randint(0, 10)
                if self.animate == 0:
                    self.index += 1
                    self.index %= len(self.key_images)
                    self.image = pygame.image.load(self.key_images[self.index]).convert_alpha()
            if not self.key_found:
                ratio = self.size / self.image.get_width()
                self.image = pygame.transform.scale(self.image, (self.size, self.image.get_height() * ratio))
                self.image_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.image.get_height() - offset[1], self.image.get_width(), self.image.get_height())

                screen.blit(self.image, self.image_rect)

    def draw_interaction_circle(self, screen, offset):
        if not self.key_found:
            super().draw_interaction_circle(screen, offset)

    def interact(self):
        self.set_key_found()
        self.door.set_key_found()

class Door(Key):
    def __init__(self, controller, name, pos, size, image, colour, button):
        GameObject.__init__(self, controller, name, pos, size, True, False, True, None, colour)
        self.wall_height = PIXEL_SCALER * 4
        self.door_open = False
        self.key_found = False
        self.interaction_radius = self.size
        self.button = button

        self.images = []
        if image is not None:
            for img in image:
                self.images.append(img)

        self.image = pygame.image.load(self.images[0]).convert_alpha()

        self.collision_rect = pygame.Rect(self.pos[0], self.pos[1] - self.wall_height, self.size, self.wall_height)

    def get_key_found(self):
        return self.key_found
    def get_door_open(self):
        return self.door_open
    def get_door_width(self):
        return self.size
    def get_door_height(self):
        return self.image.get_height() * self.size / self.image.get_width()

    def set_key_found(self):
        self.key_found = True
    def set_door_open(self):
        self.button.make_used()
        self.door_open = True
        self.solid = False
        self.transparent = True

    def add_button(self, button):
        self.button = button

    def draw(self, screen, offset):
        if self.door_open:
            image = self.images[len(self.images) - 1]
        else:
            image = self.images[0]
        self.image = pygame.image.load(image).convert_alpha()
        self.image = pygame.transform.scale(self.image, (self.size, self.image.get_height() * self.size / self.image.get_width()))
        if not self.door_open:
            self.image_rect = pygame.Rect(self.pos[0] - offset[0], self.pos[1] - self.image.get_height() - offset[1], self.size, self.image.get_height() * self.size / self.image.get_width())
        else:
            self.image_rect = pygame.Rect(self.pos[0] - offset[0] - PIXEL_SCALER, self.pos[1] - self.image.get_height() - offset[1], self.size, self.image.get_height() * self.size / self.image.get_width())

        screen.blit(self.image, self.image_rect)




    def draw_interaction_circle(self, screen, offset):
        if not self.door_open:
            pygame.draw.circle(screen, 'blue', (self.pos[0] + self.size // 2 - offset[0], self.pos[1] - offset[1]), self.interaction_radius)
            pygame.draw.circle(screen, 'blue', (self.pos[0] + self.size // 2 - offset[0], self.pos[1] - self.wall_height - offset[1]), self.interaction_radius)

    def interact(self):
        if self.key_found:
            self.set_door_open()

class NPC(GameObject):
    def __init__(self, controller, name, pos, size, images, icon, text, screen):
        GameObject.__init__(self, controller, name, pos, size, solid=True, transparent=True, interactable=True, image=images[0], colour=None)

        self.collision_rect = pygame.Rect(self.pos[0] + self.size / 4, self.pos[1] - self.size / 2, self.size / 2, self.size / 2)

        self.interaction_radius = 25 * PIXEL_SCALER
        self.slower_down = 0
        self.index = 0
        self.images = images
        self.interacting = False
        self.current_text_box = None
        self.text = text
        self.text_boxes = {}
        self.icon = icon
        self.text_font = pygame.font.Font('assets/fonts/pressstart2p.ttf', 20)
        self.text_colour = (255, 255, 255)

        self.add_text_boxes(screen)

    def get_icon(self):
        return self.icon
    def set_icon(self, icon):
        self.icon = icon

    def get_current_text_box(self):
        return self.current_text_box

    def add_text_boxes(self, screen):
        if self.text is not None:
            for text in self.text:
                if text[1]['speaker'] == 1:
                    text[1]['speaker'] = self.icon
                self.text_boxes[text[0]] = TextBox(self.controller, screen, text[0], text[1]['text'], text[1]['speaker'], text[1]['object'], text[1]['choices'])
            #controller, screen, name, text, icon, object


    def interact(self):
        if not self.interacting:
            self.interacting = True
            if len(self.text_boxes) != 0:
                if self.current_text_box is None:
                    self.current_text_box = self.text_boxes['start']

        else:
            self.stop_interaction()

    def choose_button(self, name):
        if name is not None:
            self.current_text_box = self.text_boxes[name]
        else:
            self.stop_interaction()

    def stop_interaction(self):
        self.interacting = False
        self.current_text_box = None



    def draw(self, screen, offset):
        self.slower_down += 1
        self.slower_down %= 10
        if self.slower_down == 0:
            if self.index == 0:
                self.animate = random.randint(0, 20)
            if self.animate == 0:
                self.index += 1
                self.index %= len(self.images)
                self.image = pygame.image.load(self.images[self.index]).convert_alpha()
            self.image = pygame.transform.scale(self.image, (self.size, self.image.get_height() * self.size / self.image.get_width()))

        GameObject.draw(self, screen, offset)

    def draw_text_box(self, screen, offset):
        if self.interacting and self.current_text_box is not None:
            self.current_text_box.draw()

class TextBox:
    def __init__(self, controller, screen, name, text, icon, object, choices):
        self.controller = controller
        self.text = text
        self.object = object
        self.choices = choices
        self.name = name
        self.text_font = pygame.font.Font('assets/fonts/pixeled.ttf', 5*PIXEL_SCALER_UI)
        self.text_colour = (98, 78, 80)
        self.screen = screen
        self.pos = (SCREEN_SIZE[0] - 162 * PIXEL_SCALER_UI - 20, 32 * PIXEL_SCALER_UI + 20)

        self.text = self.text_font.render(f"{self.text}", True, self.text_colour)

        self.next_box = None

        self.text_bg = pygame.image.load('assets/text_box_interactions/text_bg.png').convert_alpha()
        self.text_bg = pygame.transform.scale(self.text_bg, (self.text_bg.get_width() * PIXEL_SCALER_UI, self.text_bg.get_height() * PIXEL_SCALER_UI))
        self.text_bg_rect = pygame.Rect(self.pos[0], self.pos[1] - self.text_bg.get_height(), self.text_bg.get_width(), self.text_bg.get_height())

        self.icon_bg = pygame.image.load('assets/text_box_interactions/icon_bg.png').convert_alpha()
        self.icon_bg = pygame.transform.scale(self.icon_bg, (self.icon_bg.get_width() * PIXEL_SCALER_UI, self.icon_bg.get_height() * PIXEL_SCALER_UI))
        self.icon_bg_rect = pygame.Rect(self.pos[0] + 130 * PIXEL_SCALER_UI, self.pos[1] - self.icon_bg.get_height(), self.icon_bg.get_width(), self.icon_bg.get_height())

        if icon == 0:
            self.icon = pygame.image.load('assets/text_box_interactions/test_icon.png').convert_alpha()
            #player
        elif icon is None:
            self.icon = pygame.image.load('assets/walls/empty.png').convert_alpha()
            #game master icon tbd
        else:
            self.icon = pygame.image.load(icon).convert_alpha()
            #npc icon

        self.icon = pygame.transform.scale(self.icon, (self.icon.get_width() * PIXEL_SCALER_UI, self.icon.get_height() * PIXEL_SCALER_UI))
        self.icon_rect = pygame.Rect(self.pos[0] + 138 * PIXEL_SCALER_UI, self.pos[1] - self.icon_bg.get_height() + 3 * PIXEL_SCALER_UI, self.icon.get_width(), self.icon.get_height())

        self.choices_box = pygame.image.load('assets/text_box_interactions/option_bg.png').convert_alpha()
        self.choices_box = pygame.transform.scale(self.choices_box, (self.choices_box.get_width() * PIXEL_SCALER_UI, self.choices_box.get_height() * PIXEL_SCALER_UI))

        self.choices_buttons = []
        number_of_buttons = 0
        for choice in self.choices:
            button = Button(self.screen, self.pos[0] - 1 * PIXEL_SCALER_UI, self.pos[1] + 16 * PIXEL_SCALER_UI * number_of_buttons + 2 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/option_key/1.png', 'assets/buttons/option_key/2.png'])
            text_rect = pygame.Rect(self.pos[0] + 16 * PIXEL_SCALER_UI,
                                    self.pos[1] + 16 * PIXEL_SCALER_UI * number_of_buttons + 2 * PIXEL_SCALER_UI,
                                         self.choices_box.get_width(), self.choices_box.get_height())
            text = self.text_font.render(f"{choice[0]}", True, self.text_colour)

            self.choices_buttons.append([button, text_rect, text, choice[1]])

            number_of_buttons += 1

    def get_object(self):
        return self.object

    def get_choices(self):
        return self.choices

    def get_choices_buttons(self):
        return self.choices_buttons

    def draw(self):
        self.screen.blit(self.text_bg, self.text_bg_rect)
        self.screen.blit(self.icon_bg, self.icon_bg_rect)
        self.screen.blit(self.icon, self.icon_rect)
        self.screen.blit(self.text, (self.text_bg_rect.x + 4 * PIXEL_SCALER_UI, self.text_bg_rect.y + 0 * PIXEL_SCALER_UI))

        for button in self.choices_buttons:
            button[0].draw()
            self.screen.blit(self.choices_box, button[1])
            self.screen.blit(button[2], pygame.Rect(button[1].x + 4 * PIXEL_SCALER_UI, button[1].y, button[1].width, button[1].height))


#

