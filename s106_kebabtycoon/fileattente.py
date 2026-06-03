import pygame
import random

class Client:
    def __init__(self, image, start_pos, target_pos):
        self.image = image
        self.pos = pygame.Vector2(start_pos)
        self.target_pos = pygame.Vector2(target_pos)

        self.speed = 150
        self.state = "walking"

        self.max_patience = 20
        self.wait_timer = 0.0

    def update(self, dt):
        if self.state in ("walking", "leaving"):
            direction = self.target_pos - self.pos
            distance = direction.length()

            if distance < 5:
                if self.state == "leaving":
                    return "gone"

                self.pos = self.target_pos
                self.state = "waiting"
            else:
                self.pos += direction.normalize() * self.speed * dt

        elif self.state == "waiting":
            self.wait_timer += dt
            if self.wait_timer >= self.max_patience:
                self.state = "leaving"
                self.target_pos = pygame.Vector2(self.pos.x, 800)
                return "timeout"

        return "ok"

    def draw(self, surface):
        surface.blit(self.image, self.pos)

        if self.state == "waiting":
            ratio = 1 - (self.wait_timer / self.max_patience)
            ratio = max(0, ratio)

            pygame.draw.rect(surface, (50, 50, 50),
                             (self.pos.x, self.pos.y - 10, 50, 5))
            pygame.draw.rect(surface, (0, 200, 0),
                             (self.pos.x, self.pos.y - 10, 50 * ratio, 5))


class FileAttente:
    def __init__(self):
        self.clients = []
        self.images = []

        for i in range(1, 10):
            try:
                img = pygame.image.load(f"assets/Persos/Pers{i}.png").convert_alpha()
                self.images.append(pygame.transform.scale(img, (50, 100)))
            except:
                pass

        self.start_x = 150
        self.start_y = 150
        self.spacing_x = 80
        self.spacing_y = 70
        self.max_per_line = 5
        self.max_visible_clients = 10

        self.spawn_timer = 0
        self.base_spawn_delay = 10000

    def compute_target_position(self, index):
        col = index // self.max_per_line
        row = index % self.max_per_line

        x = self.start_x - col * self.spacing_x
        y = self.start_y + row * self.spacing_y

        return x, y

    def refresh_queue(self):
        visible = [c for c in self.clients if c.state not in ("leaving", "outside")]
        outside = [c for c in self.clients if c.state == "outside"]

        for i, c in enumerate(visible):
            x, y = self.compute_target_position(i)
            c.target_pos = pygame.Vector2(x, y)
            if c.state == "waiting":
                c.state = "walking"

        free_slots = self.max_visible_clients - len(visible)

        for i in range(min(free_slots, len(outside))):
            c = outside[i]
            index = len(visible) + i
            x, y = self.compute_target_position(index)
            c.target_pos = pygame.Vector2(x, y)
            c.state = "walking"

    def ajouter_client(self, game_data):
        active = [c for c in self.clients if c.state != "leaving"]

        if len(active) >= game_data.max_capacity or not self.images:
            return

        image = random.choice(self.images)
        spawn_pos = (self.start_x, 650)

        if len(active) < self.max_visible_clients:
            index = len(active)
            target = self.compute_target_position(index)
            client = Client(image, spawn_pos, target)
        else:
            client = Client(image, spawn_pos, spawn_pos)
            client.state = "outside"

        self.clients.append(client)

    def update(self, dt, game_session):
        rep = game_session.reputation

        if rep >= 0:
            rep_factor = 1 + (rep / 200)
        else:
            rep_factor = 1 + (rep / 40)

        rep_factor = max(0.15, rep_factor)
        delay = self.base_spawn_delay / rep_factor
        delay = delay + random.randint(-1000, 1000)

        self.spawn_timer += dt * 1000
        if self.spawn_timer >= delay:
            self.ajouter_client(game_session)
            self.spawn_timer = 0

        to_remove = []

        for c in self.clients:
            status = c.update(dt)

            if status == "timeout":
                game_session.client_lost("patience")

            elif status == "gone":
                to_remove.append(c)

        for c in to_remove:
            self.clients.remove(c)

        if to_remove:
            self.refresh_queue()

    def get_first_client(self):
        for c in self.clients:
            if c.state == "waiting":
                return c
        return None

    def servir_client(self):
        client = self.get_first_client()
        if not client:
            return

        client.state = "leaving"
        client.target_pos = pygame.Vector2(client.pos.x, 800)

        self.refresh_queue()

    def client_quitte(self, client):
        if client not in self.clients:
            return

        if client.state == "leaving":
            return

        client.state = "leaving"
        client.target_pos = pygame.Vector2(client.pos.x, 800)

        self.refresh_queue()


    def clear(self):
        self.clients.clear()
        self.spawn_timer = 0

    def draw(self, surface):
        for c in sorted(self.clients, key=lambda c: c.pos.y):
            if c.state != "outside":
                c.draw(surface)
