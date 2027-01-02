import pygame
import time
from game_controller_new import Game
from game_objects_new import NPC
from reading_map import load_map
import stored_variables

SCREEN_SIZE = stored_variables.SCREEN_SIZE
PIXEL_SCALER = stored_variables.PIXEL_SCALER
PIXEL_SCALER_UI = stored_variables.PIXEL_SCALER_UI
GAME_TITLE = stored_variables.GAME_TITLE
SCREEN_PADDING = stored_variables.SCREEN_PADDING

class GameGUI:

    def __init__(self):

        pygame.init()
        pygame.display.set_caption(GAME_TITLE)

        #set clock so that FPS can be limited
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        self.running = True
        self.game_state = 'start'

        '''
        game states include
        
        start - entry page
        
        level select - selecting a level
        
        playing - playing a level
        paused - paused a level
        finished - finished a level
        
        add some more pages later
        '''

        self.moving_by_click = False
        self.moving_by_key = False
        self.rotating_by_click = False
        self.rotating_by_key = False
        self.offset = (0, 0)
        self.offset_speed = 10
        self.game = None
        self.current_e_button = None
        self.player = None
        self.starting_player_pos = (SCREEN_SIZE[0] // 2 - 50, SCREEN_SIZE[1] // 2)
        self.bg_colour = (0, 0, 0)
        self.bg_image = None
        self.bg_image_pos = None
        self.bg_image_dimensions = None
        self.last_counted_time = 0
        self.elapsed_time = 0
        self.time_bg = pygame.image.load('assets/text_box_interactions/time_bg.png')
        self.time_bg = pygame.transform.scale(self.time_bg, (32 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI))
        self.time_text_font = pygame.font.Font('assets/fonts/pixeled.ttf', 5 * PIXEL_SCALER_UI)
        self.time_text_colour = (98, 78, 80)



        self.game_state = 'playing'
        self.set_up_game('map2.txt')

    def set_up_pause_menu(self):
        pass

    def set_up_game(self, map_name):
        self.moving_by_click = False
        self.moving_by_key = False

        self.rotating_by_click = False
        self.rotating_by_key = False

        self.offset = (0, 0)
        self.offset_speed = 10


        # order = A, D, S, W, O, P, settings
        buttons = [
            [self.screen, SCREEN_PADDING, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0,
             None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/a_key/1.png', 'assets/buttons/a_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * 2 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/d_key/1.png', 'assets/buttons/d_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/s_key/1.png', 'assets/buttons/s_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 32 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/w_key/1.png', 'assets/buttons/w_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * 4 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/o_key/1.png', 'assets/buttons/o_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * 5 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/p_key/1.png', 'assets/buttons/p_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * 4 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 32 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/k_key/1.png', 'assets/buttons/k_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * 5 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 32 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/l_key/1.png', 'assets/buttons/l_key/2.png']],
            [self.screen, SCREEN_PADDING + 16 * 6 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 32 * PIXEL_SCALER_UI,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/space_key/1.png', 'assets/buttons/space_key/2.png']],
            [self.screen, SCREEN_PADDING, SCREEN_PADDING,
             16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P', False, None,
             ['assets/buttons/settings_key/1.png', 'assets/buttons/settings_key/2.png']],
            ]

        e_buttons = [[self.screen, SCREEN_PADDING + 16 * 6 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI,
                      16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P',
                      False, None, ['assets/buttons/e_key/1.png', 'assets/buttons/e_key/2.png']],
                     [self.screen, SCREEN_PADDING + 16 * 6 * PIXEL_SCALER_UI, SCREEN_SIZE[1] - SCREEN_PADDING - 16 * PIXEL_SCALER_UI,
                      16 * PIXEL_SCALER_UI, 16 * PIXEL_SCALER_UI, 0, None, None, None, None, None, None, None, 'P',
                      False, None, ['assets/buttons/e_key_active/1.png', 'assets/buttons/e_key_active/2.png']]
                     ]

        walls, glass_walls, floors, water, keys, scavenger, npcs, player, end_block, self.bg_colour, self.bg_image, self.bg_image_pos, self.bg_image_dimensions = load_map(map_name)

        npcs = [npc + [self.screen] for npc in npcs]
        scavenger = [[self.screen] + thing for thing in scavenger]

        self.game = Game(keys, player, walls, glass_walls, floors, water, buttons, e_buttons, scavenger, npcs, end_block)
        self.game.set_up()

        game_keys = self.game.get_keys()
        scavenger_buttons = self.game.get_scavenger()
        for i in range(len(game_keys)):
            game_keys[i].add_button(scavenger_buttons[i])

        self.current_e_button = self.game.get_e_buttons()[0]

        self.player = self.game.player

        if self.bg_image is not None:
            self.bg_image = pygame.image.load(self.bg_image)
            self.bg_image = pygame.transform.scale(self.bg_image, self.bg_image_dimensions)

        self.last_counted_time = time.time()
        self.elapsed_time = 0


    def main_loop(self):
        while self.running:
            if self.game_state == 'playing':
                self._update_game_offset()
                self._handle_game_input()
                self._process_game_logic()
                self._draw_game()
                self._update_game_time()
                if self.game.check_end():
                    self.game_state = 'finished'
            if self.game_state == 'paused':
                self._draw_game()

            self.clock.tick(60)
            # cap to 60 FPS
        pygame.quit()

    def _update_game_time(self):
        self.elapsed_time += time.time() - self.last_counted_time
        self.last_counted_time = time.time()

    def _update_game_offset(self):
        aim_offset = (self.player.get_pos()[0] - self.starting_player_pos[0], self.player.get_pos()[1] - self.starting_player_pos[1])

        x_change = self.offset[0] - aim_offset[0]
        if abs(x_change) < self.offset_speed:
            x_change = -x_change
        elif x_change < 0:
            x_change = self.offset_speed
        elif x_change > 0:
            x_change = -self.offset_speed
        else:
            x_change = 0

        y_change = self.offset[1] - aim_offset[1]
        if abs(y_change) < self.offset_speed:
            y_change = -y_change
        elif y_change < 0:
            y_change = self.offset_speed
        elif y_change > 0:
            y_change = -self.offset_speed
        else:
            y_change = 0

        self.offset = (self.offset[0] + x_change, self.offset[1] + y_change)

    def _handle_game_input(self):
        for event in pygame.event.get():

            choices = []
            number_of_choices = 0

            if self.player.get_interacting_npc() is not None:
                if self.player.get_interacting_npc().get_current_text_box() is not None:
                    choices = self.player.get_interacting_npc().get_current_text_box().get_choices_buttons()
                    number_of_choices = len(choices)

                    if self.player.get_interacting_npc().get_current_text_box().get_object() is not None:
                        for thing in self.game.get_keys():
                            if thing.get_name() == self.player.get_interacting_npc().get_current_text_box().get_object():
                                thing.interact()

            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN and self.running:

                # key_options = {'pygame O': self.player.rotate, }
                # key_options[event.key]()

                if event.key == pygame.K_o:
                    self.player.set_rotating_ac(True)
                    self.rotating_by_key = True
                if event.key == pygame.K_p:
                    self.player.set_rotating_c(True)
                    self.rotating_by_key = True

                if event.key == pygame.K_SPACE:
                    self.old_pos = self.player.get_pos()
                    self.game.make_swap()

                if event.key == pygame.K_w:
                    self.player.set_direction('W')
                    self.player.set_moving(True)
                    self.moving_by_key = True
                if event.key == pygame.K_s:
                    self.player.set_direction('S')
                    self.player.set_moving(True)
                    self.moving_by_key = True
                if event.key == pygame.K_a:
                    self.player.set_direction('A')
                    self.player.set_moving(True)
                    self.moving_by_key = True
                if event.key == pygame.K_d:
                    self.player.set_direction('D')
                    self.player.set_moving(True)
                    self.moving_by_key = True

                if event.key == pygame.K_k:
                    self.player.s_lengthen('K')
                if event.key == pygame.K_l:
                    self.player.s_lengthen('L')

                if event.key == pygame.K_e:
                    possibilities = self.game.scan_radius()
                    if possibilities is None:
                        pass
                    else:
                        thing = possibilities[0]
                        thing.interact()
                        if isinstance(thing, NPC):
                            self.player.set_interacting_npc(thing)

                if event.key == pygame.K_ESCAPE:
                    self.game_state = 'paused'

                if event.unicode.isdigit():
                    number = int(event.unicode)
                    if 0 < number <= number_of_choices != 0:
                        self.player.get_interacting_npc().choose_button(choices[number-1][3])



            if event.type == pygame.KEYUP and self.running:

                if event.key == pygame.K_o or event.key == pygame.K_p:
                    self.player.set_rotating_c(False)
                    self.player.set_rotating_ac(False)
                    self.rotating_by_key = False

                if event.key == pygame.K_w or event.key == pygame.K_s or event.key == pygame.K_a or event.key == pygame.K_d:
                    self.player.set_moving(False)
                    self.moving_by_key = False

                if event.unicode.isdigit():
                    number = int(event.unicode)
                    if 0 < number <= number_of_choices != 0:
                        choices[number-1][0].make_inactive()

            if event.type == pygame.MOUSEMOTION and self.running:

                for button in self.game.get_buttons():
                    if button.check_collision(event.pos):
                        button.make_active()
                    else:
                        button.make_inactive()

                if self.current_e_button.check_collision(event.pos):
                    self.current_e_button.make_active()
                else:
                    self.current_e_button.make_inactive()

                if number_of_choices > 0:
                    for thing in choices:
                        button = thing[0]
                        if button.check_collision(event.pos):
                            button.make_active()
                        else:
                            button.make_inactive()

            if event.type == pygame.MOUSEBUTTONDOWN and self.running:

                for i in range(len(self.game.get_buttons())):
                    button = self.game.buttons[i]
                    if button.check_collision(event.pos):
                        button.make_active()

                        #A, D, S, W, O, P, K, L, settings
                        if i == 0:
                            self.player.set_direction('A')
                            self.player.set_moving(True)
                            self.moving_by_click = True
                        elif i == 1:
                            self.player.set_direction('D')
                            self.player.set_moving(True)
                            self.moving_by_click = True
                        elif i == 2:
                            self.player.set_direction('S')
                            self.player.set_moving(True)
                            self.moving_by_click = True
                        elif i == 3:
                            self.player.set_direction('W')
                            self.player.set_moving(True)
                            self.moving_by_click = True
                        elif i == 4:
                            self.player.set_rotating_ac(True)
                            self.rotating_by_click = True
                        elif i == 5:
                            self.player.set_rotating_c(True)
                            self.rotating_by_click = True
                        elif i == 6:
                            self.player.s_lengthen('K')
                        elif i == 7:
                            self.player.s_lengthen('L')
                        elif i == 8:
                            self.old_pos = self.player.get_pos()
                            self.game.make_swap()
                        elif i == 9:
                            self.game_state = 'paused'
                            button.make_inactive()

                if self.current_e_button.check_collision(event.pos):
                    self.current_e_button.make_active()
                    possibilities = self.game.scan_radius()
                    if possibilities is None:
                        pass
                    else:
                        thing = possibilities[0]
                        thing.interact()
                        if isinstance(thing, NPC):
                            self.player.set_interacting_npc(thing)
                else:
                    self.current_e_button.make_inactive()

                if number_of_choices > 0:
                    for thing in choices:
                        if thing[0].is_active():
                            self.player.get_interacting_npc().choose_button(thing[3])


            if event.type == pygame.MOUSEBUTTONUP and self.running:

                if self.moving_by_click and not self.moving_by_key:
                    self.player.set_moving(False)

                if self.rotating_by_click and not self.rotating_by_key:
                    self.player.set_rotating_c(False)
                    self.player.set_rotating_ac(False)



    def _process_game_logic(self):
        if self.running and self.player.get_moving():
            for i in range(self.player.get_speed()):
                self.game.move_character_by_key(self.player.get_direction())
        if self.running and self.player.get_rotating_c():
            self.player.s_rotate('P')
        if self.running and self.player.get_rotating_ac():
            self.player.s_rotate('O')

        if self.game.scan_radius() is not None:
            self.current_e_button = self.game.get_e_buttons()[1]
        else:
            self.current_e_button = self.game.get_e_buttons()[0]

    def _draw_game(self):
        self.screen.fill(self.bg_colour)
        if self.bg_image is not None:
            self.screen.blit(self.bg_image, (self.bg_image_pos[0] - self.offset[0], self.bg_image_pos[1] - self.offset[1]))
        self._draw_layering_properly()
        self.screen.blit(self.time_bg, (SCREEN_PADDING + 17 * PIXEL_SCALER_UI, SCREEN_PADDING))
        text = self.time_text_font.render(f"{self.elapsed_time:.1f}", True, self.time_text_colour)
        self.screen.blit(text, (SCREEN_PADDING + 22 * PIXEL_SCALER_UI, SCREEN_PADDING))
        pygame.display.flip()


    def _draw_layering_properly(self):
        player_drawn = False
        shadow_drawn = False

        for thing in self.game.get_floors():
            thing.draw(self.screen, self.offset)
        for thing in self.game.get_water():
            thing.draw(self.screen, self.offset)


        for thing in self.game.get_everything():
            if self.player.get_s_end_pos()[1] <= thing.get_pos()[1] and not shadow_drawn:
                self.player.draw_shadow_separate(self.screen, self.offset, self.game.get_everything())
                shadow_drawn = True
            if self.player.get_pos()[1] <= thing.get_pos()[1] and not player_drawn:
                if not shadow_drawn:
                    self.player.draw_shadow_separate(self.screen, self.offset, self.game.get_everything())
                    shadow_drawn = True
                self.player.draw_player_separate(self.screen, self.offset)
                player_drawn = True

            '''
            thing.draw_collision_rect(self.screen, self.offset)
            if thing.get_interactable():
                thing.draw_interaction_circle(self.screen, self.offset)
            '''


            thing.draw(self.screen, self.offset)
        if not shadow_drawn:
            self.player.draw_shadow_separate(self.screen, self.offset, self.game.get_everything())
        if not player_drawn:
            self.player.draw_player_separate(self.screen, self.offset)

        for thing in self.game.get_walls():
            thing.draw_border(self.screen, self.offset)

        '''
        for thing in self.game.get_keys():
            thing.draw(self.screen, self.offset)
            '''

        for thing in self.game.get_npcs():
            thing.draw_text_box(self.screen, self.offset)


        for thing in self.game.get_ui():
            thing.draw()

        self.current_e_button.draw()


#

if __name__ == "__main__":
    game = GameGUI()
    game.main_loop()