import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler, Player_1_Mapping, Player_2_Mapping 


class GameController:


    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True



    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)



    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)



    def handle_keydown(self, key: int) -> None:
        """Dispatch key presses according to the current game state."""

        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.CIRCUIT_SELECT:
            self.handle_circuit_select_key(key)
        elif state == GameState.RACING:
            self.handle_race_key(key)
        elif state == GameState.PAUSED:
            self.handle_pause_key(key)

    def handle_race_key(self, key: int) -> None:
        """Item keys during the race, Enter to leave the results screen."""
        # Player 2 drives with the arrows: the main Enter, the keypad Enter
        # and right Shift are all close to them.
        p2_item_keys = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_RSHIFT)
        if self.model.race.is_finished:
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.model.state = GameState.MENU
        elif key == pygame.K_ESCAPE:
            self.model.pause_index = 0
            self.model.state = GameState.PAUSED
        elif key == pygame.K_SPACE:
            self.model.use_item(0)
        elif key in p2_item_keys:
            self.model.use_item(1)
        elif key == pygame.K_r:
            self.model.respawn_player(0)
        elif key == pygame.K_BACKSPACE:
            self.model.respawn_player(1)

    def handle_pause_key(self, key: int) -> None:
        """Pause menu: Up/Down to choose, Enter to confirm, Escape to resume.

        There are only two buttons, so 1 - pause_index switches between them.
        """
        if key in (pygame.K_UP, pygame.K_DOWN):
            self.model.pause_index = 1 - self.model.pause_index
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.RACING
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.model.pause_index == 0:
                self.model.state = GameState.RACING
            else:
                self.model.state = GameState.MENU



    def handle_menu_key(self, key: int) -> None:
        """Open circuit selection with Enter or quit with Escape."""

        if key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT_SELECT
        elif key == pygame.K_ESCAPE:
            self.quit()



    def handle_circuit_select_key(self, key: int) -> None:
        """Change the selected circuit, start the race, or return to the menu."""

        if key == pygame.K_UP:
            self.model.change_circuit(-1)
        elif key == pygame.K_DOWN:
            self.model.change_circuit(1)
        elif key == pygame.K_RETURN:
            self.model.load_circuit(self.model.selected_circuit_path)
            self.model.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU



    def update(self) -> None:
        """Read both players' controls and advance the race by one frame."""

        if self.model.state != GameState.RACING:
            return

        p1_input = self.input_handler.get_inputs(Player_1_Mapping)
        p2_input = self.input_handler.get_inputs(Player_2_Mapping)
        car = self.model.car
        car2 = self.model.car2
        self.apply_input(car, p1_input)
        self.apply_input(car2, p2_input)
        self.model.update()



    def apply_input(self, car, player_input) -> None:
        """Apply acceleration, braking or reverse, and steering to one car."""

        if player_input['accelerate']:
            car.accelerate()
        elif player_input['brake_or_reverse']:
            car.brake_or_reverse()
        if player_input['turn_left']:
            car.turn_left()
        elif player_input['turn_right']:
            car.turn_right()



    def render(self) -> None:
        self.view.draw(self.model)



    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
