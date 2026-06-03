import pygame
import sys
import os

import map_loader
import fileattente
import morning_manager
from player import Player, CarryState
from game_session import GameSession
from eco_manager import DailyReport

# --- CORRECTIF PATH ---
os.chdir(os.path.dirname(os.path.abspath(__file__)))

pygame.init()
pygame.font.init()

SCREEN_SIZE = (800, 600)
screen = pygame.display.set_mode(SCREEN_SIZE)
clock = pygame.time.Clock()

class GameState:
    MORNING = "morning"
    DAY = "day"
    GAME_OVER = "game over"

game_state = GameState.MORNING
time_in_state = 0
DAY_DURATION = 180

START_HOUR = 11
END_HOUR = 14
INGAME_DURATION_HOURS = END_HOUR - START_HOUR 

ma_police = pygame.font.SysFont("Arial", 18)

background = pygame.image.load("assets/background.png").convert()
background = pygame.transform.scale(background, SCREEN_SIZE)

SCREEN_SIZE = (800, 600)
ZONE_TYPES = ["Solid", "Pain", "Frigo", "CookKebab", "GiveKebab"]

daily_report = DailyReport()
fileDattente = fileattente.FileAttente()
morning_screen = morning_manager.MorningScreen()

map_data = map_loader.load_map("assets/background.json")
tile_size = map_loader.compute_tile_size(map_data, SCREEN_SIZE)

interaction_zones = map_loader.get_all_interaction_zones(
    map_data,
    ZONE_TYPES,
    tile_size
)

frigo_img, frigo_pos, frigo_rect = map_loader.load_fridge(
    tile_id=455,
    map_data=map_data,
    tile_size=tile_size
)

broche_img, broche_pos, broche_rect = map_loader.load_broche(
    tile_id=913,
    map_data=map_data,
    tile_size=tile_size
)

prep_img, prep_pos, prep_rect = map_loader.load_preparation(
    tile_id=1938,
    map_data=map_data,
    tile_size=tile_size
)

game = GameSession()

player = Player((400, 300), interaction_zones)
was_clicking = False

def get_ingame_time(time_in_state, day_duration):
    ratio = min(time_in_state / day_duration, 1.0)

    total_minutes = int(ratio * INGAME_DURATION_HOURS * 60)
    hours = START_HOUR + total_minutes // 60
    minutes = 0 if total_minutes % 60 < 30 else 30

    return hours, minutes

def draw_broche(screen, game, pos=(200, 563)):
    screen.blit(ma_police.render("Viande : ", True, (0, 0, 0)), (pos[0]+50, pos[1]-20))
    pygame.draw.rect(screen, (200, 200, 200), (*pos, 150, 10))
    if game.broche_meat > 0 and not game.broche_cooked:
        ratio = min(game.broche_timer / game.broche_cook_time, 1.0)
        pygame.draw.rect(screen, (139, 69, 19), (*pos, 150 * ratio, 10))
    elif game.broche_cooked:
        ratio = min(game.broche_meat / game.broche_max, 1.0)
        pygame.draw.rect(screen, (139, 69, 19), (*pos, 150 * ratio, 10))

def draw_pain(screen, game, pos=(400, 563)):
    screen.blit(ma_police.render("Préparation : ", True, (0, 0, 0)), (pos[0]+40, pos[1]-20))
    pygame.draw.rect(screen, (200, 200, 200), (*pos, 150, 10))
    ratio = min(game.assembly_timer / game.assembly_time, 1.0)
    pygame.draw.rect(screen, (245, 222, 179), (*pos, 150 * ratio, 10))  # beige

def draw_carry(screen, player, pos=(600, 555)):
    x, y = pos
    if player.carry == CarryState.RAW_MEAT:
        for i in range(player.carry_count):
            pygame.draw.rect(screen, (255, 105, 180), (x + i*20, y, 15, 15))  # rose

    elif player.carry == CarryState.COOKED_MEAT:
        pygame.draw.rect(screen, (139, 69, 19), (x, y, 20, 20))  # marron

    elif player.carry == CarryState.KEBAB:
        pygame.draw.rect(screen, (245, 222, 179), (x, y, 20, 20))  # beige
        pygame.draw.rect(screen, (139, 69, 19), (x+2, y+2, 16, 16))  # marron dessus

def draw_game_over(screen, daily_report):
    width, height = SCREEN_SIZE
    overlay = pygame.Surface(SCREEN_SIZE)
    overlay.set_alpha(220)
    overlay.fill((10, 10, 10))
    screen.blit(overlay, (0, 0))

    title_font = pygame.font.Font(None, 96)
    text_font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 28)

    title = title_font.render("GAME OVER", True, (200, 40, 40))
    reason = text_font.render("Trésorerie négative", True, (220, 220, 220))
    money = text_font.render(f"Chiffre d'affaires total : {daily_report.total_income} €", True, (180, 180, 180))
    day = small_font.render(f"Nombre de jour réalisé : {daily_report.day}", True, (150, 150, 150))

    title_rect = title.get_rect(center=(width // 2, height // 2 - 120))
    reason_rect = reason.get_rect(center=(width // 2, height // 2 - 40))
    money_rect = money.get_rect(center=(width // 2, height // 2 + 10))
    day_rect = day.get_rect(center=(width // 2, height // 2 + 100))

    screen.blit(title, title_rect)
    screen.blit(reason, reason_rect)
    screen.blit(money, money_rect)
    screen.blit(day, day_rect)


running = True
while running:
    dt = clock.tick(60) / 1000
    time_in_state += dt

    clicked = False
    left_click = pygame.mouse.get_pressed()[0]
    if left_click and not was_clicking:
        was_clicking = True
        clicked = True
    elif not left_click:
        was_clicking = False

    # --- EVENTS ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == GameState.MORNING:
            daily_report.money_spent += morning_screen.handle_event(
                event, game, daily_report
            )

            if morning_screen.start_day:
                daily_report.new_day()
                game_state = GameState.DAY
                time_in_state = 0
                morning_screen.start_day = False

    # --- UPDATE ---
    game.money = round(game.money, 1)
    if game_state == GameState.DAY:
        player.update(dt)
        game.update(dt)

        fileDattente.update(dt, game)

        if pygame.mouse.get_pressed()[2] and player.state == "Frigo":
            game.interact_frigo(player, False)

        if clicked:
            if player.state == "Frigo":
                game.interact_frigo(player)

            elif player.state == "CookKebab":
                game.interact_broche(player)

            elif player.state == "GiveKebab":
                game.interact_client(player, fileDattente, daily_report)

        if player.state == "Pain":
            game.interact_pain(player, dt)
        else:
            game.assembly_timer = 0

        if time_in_state >= DAY_DURATION:
            if player.carry != CarryState.EMPTY:
                daily_report.lost += player.carry_count
                player.carry_count = 0
                player.carry = CarryState.EMPTY

            game.broche_meat = 0
            game.broche_timer = 0.0
            game.broche_cooked = False
            
            daily_report.end_day(game)
            fileDattente.clear()
            if game.marketing_active:
                game.marketing_active = False
                game.reputation -= 15

            game_state = GameState.MORNING
            time_in_state = 0

            if game.money < 0:
                game_state = GameState.GAME_OVER

    elif game_state == GameState.MORNING:
        if pygame.key.get_pressed()[pygame.K_SPACE] and game.stock != 0:
            daily_report.new_day()
            game_state = GameState.DAY
            time_in_state = 0

    # --- DRAW ---
    screen.fill((0, 0, 0))

    if game_state == GameState.DAY:
        screen.blit(background, (0, 0))
        screen.blit(frigo_img, frigo_pos)
        screen.blit(broche_img, broche_pos)
        screen.blit(prep_img, prep_pos)

        player.draw(screen)
        fileDattente.draw(screen)

        stock_surface = ma_police.render(
            f"Stock : {game.stock} / {game.max_stock}", True, (0, 0, 0)
        )
        argent_surface = ma_police.render(
            f"Trésorerie : {game.money} €", True, (0, 0, 0)
        )
        
        hours, minutes = get_ingame_time(time_in_state, DAY_DURATION)
        time_surface = ma_police.render(
            f"Heure : {hours:02d}:{minutes:02d}",
            True,
            (0, 0, 0)
        )

        screen.blit(stock_surface, (570, 80))
        screen.blit(argent_surface, (50, 550))
        screen.blit(time_surface, (50, 50))

        draw_broche(screen, game)
        draw_pain(screen, game)
        draw_carry(screen, player)


    elif game_state == GameState.MORNING:
        morning_screen.draw(
            screen, game, daily_report
        )
    elif game_state == GameState.GAME_OVER:
        draw_game_over(screen, daily_report)

    pygame.display.flip()

pygame.quit()
sys.exit()