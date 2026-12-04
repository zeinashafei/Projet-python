import pygame

Player_1_Mapping = {
    pygame.K_w:      "accelerate",
    pygame.K_s:      "brake_or_reverse",
    pygame.K_a:      "turn_left",
    pygame.K_d:      "turn_right",
}

Player_2_Mapping = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "brake_or_reverse",
    pygame.K_LEFT:   "turn_left",
    pygame.K_RIGHT:  "turn_right",
}


class InputHandler:

    def get_inputs(self, mapping) -> dict:
        """Return which driving actions are active for the given player's key mapping."""
        
        keys = pygame.key.get_pressed()
        p = {action: False for action in mapping.values()}

        for key, action in mapping.items():
            if keys[key]:
                p[action] = True

        return p
