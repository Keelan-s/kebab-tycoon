import pygame

PLAYER_SPEED = 200
PLAYER_SIZE = (50, 100)

HITBOX_OFFSET = pygame.Vector2(10, 30)
HITBOX_SIZE = (30, 70)

class CarryState:
    EMPTY = "empty"
    RAW_MEAT = "raw_meat"
    COOKED_MEAT = "cooked_meat"
    KEBAB = "kebab"


class Player:
    def __init__(self, start_pos, interaction_zones):
        self.pos = pygame.Vector2(start_pos)
        self.dir = "down"
        self.interaction_zones = interaction_zones
        self.state = ""
        self.carry = CarryState.EMPTY
        self.carry_count = 0

        self.sprites = {
            "up": pygame.image.load("assets/player_back.png").convert_alpha(),
            "down": pygame.image.load("assets/player_front.png").convert_alpha(),
            "left": pygame.image.load("assets/player_left.png").convert_alpha(),
            "right": pygame.image.load("assets/player_right.png").convert_alpha(),
        }

        for k in self.sprites:
            self.sprites[k] = pygame.transform.scale(self.sprites[k], PLAYER_SIZE)

    def get_hitbox(self):
        return pygame.Rect(
            self.pos.x + HITBOX_OFFSET.x,
            self.pos.y + HITBOX_OFFSET.y,
            HITBOX_SIZE[0],
            HITBOX_SIZE[1]
        )

    def get_input(self):
        keys = pygame.key.get_pressed()
        move = pygame.Vector2(0, 0)

        if keys[pygame.K_z]:
            move.y -= 1
            self.dir = "up"
        if keys[pygame.K_s]:
            move.y += 1
            self.dir = "down"
        if keys[pygame.K_q]:
            move.x -= 1
            self.dir = "left"
        if keys[pygame.K_d]:
            move.x += 1
            self.dir = "right"

        return move

    def resolve_solid_collision(self, hitbox, direction, axis):
        for solid in self.interaction_zones["Solid"]:
            if not hitbox.colliderect(solid):
                continue

            if axis == "x":
                if direction.x > 0:
                    hitbox.right = solid.left
                elif direction.x < 0:
                    hitbox.left = solid.right
                self.pos.x = hitbox.x - HITBOX_OFFSET.x

            elif axis == "y":
                if direction.y > 0:
                    hitbox.bottom = solid.top
                elif direction.y < 0:
                    hitbox.top = solid.bottom
                self.pos.y = hitbox.y - HITBOX_OFFSET.y


    def detect_interaction(self):
        self.interaction = None
        hitbox = self.get_hitbox()

        in_zone = False
        for key, zones in self.interaction_zones.items():
            if key == "Solid":
                continue

            for zone in zones:
                if hitbox.colliderect(zone):
                    in_zone = True
                    self.state = key
                    return
                
        if not in_zone:
            self.state = ""


    def move(self, direction, dt):
        if direction.length() == 0:
            return

        direction = direction.normalize()

        self.pos.x += direction.x * PLAYER_SPEED * dt
        hitbox = self.get_hitbox()
        self.resolve_solid_collision(hitbox, direction, "x")

        self.pos.y += direction.y * PLAYER_SPEED * dt
        hitbox = self.get_hitbox()
        self.resolve_solid_collision(hitbox, direction, "y")

    def update(self, dt):
        move = self.get_input()
        self.move(move, dt)
        self.detect_interaction()

    def draw(self, screen):
        screen.blit(self.sprites[self.dir], self.pos)
