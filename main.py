import os
import pygame
import sys

from player import Player
from levels import LEVELS, create_level_by_number
from level import TILE_SIZE
from ui import draw_hud, draw_message, draw_menu, draw_game_over, draw_pause_menu


# Инициализация игры
pygame.init()

WIDTH = 800
HEIGHT = 600
FPS = 60

BLACK = (20, 20, 25)
GREEN = (50, 200, 100)
GOLD = (255, 200, 50)
WHITE = (240, 240, 240)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dungeon Escape")

clock = pygame.time.Clock()

title_font = pygame.font.SysFont("arial", 42)
font = pygame.font.SysFont("arial", 28)
small_font = pygame.font.SysFont("arial", 22)


# Загрузка графики карты
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "tiles")

floor_background = pygame.image.load(
    os.path.join(ASSET_DIR, "floor_background.png")
).convert()
floor_background = pygame.transform.scale(floor_background, (WIDTH, HEIGHT))

wall_tiles = [
    pygame.image.load(os.path.join(ASSET_DIR, filename)).convert()
    for filename in ("wall.png", "wall_moss.png", "wall_cracked.png")
]
wall_tiles = [pygame.transform.scale(tile, (TILE_SIZE, TILE_SIZE)) for tile in wall_tiles]


# Состояния игры
MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
WON = "won"
GAME_OVER = "game_over"

game_state = MENU

# Текущий уровень
level_number = 1

# Создание первого уровня
walls, player_start, exit_rect = create_level_by_number(level_number)
player = Player(*player_start)


# Загрузка следующего уровня
def load_level():
    global walls, exit_rect, player

    new_walls, start, new_exit = create_level_by_number(level_number)

    walls = new_walls
    exit_rect = new_exit

    # Сохраняем здоровье и очки игрока
    player.rect.topleft = start


# Перезапуск игры
def restart_game():
    global player, level_number, game_state, walls, exit_rect

    level_number = 1

    new_walls, start, new_exit = create_level_by_number(level_number)

    player = Player(*start)
    walls = new_walls
    exit_rect = new_exit

    game_state = PLAYING


# Переход на следующий уровень
def next_level():
    global level_number, game_state

    if level_number < len(LEVELS):
        level_number += 1
        load_level()
    else:
        game_state = WON


# Отрисовка пола и текстурированных стен
def draw_dungeon_map():
    screen.blit(floor_background, (0, 0))

    for wall in walls:
        tile_x = wall.x // TILE_SIZE
        tile_y = wall.y // TILE_SIZE
        variation = (tile_x * 7 + tile_y * 11) % 17

        if variation == 0:
            tile = wall_tiles[1]  # стена со мхом
        elif variation == 8:
            tile = wall_tiles[2]  # стена с трещиной
        else:
            tile = wall_tiles[0]  # обычная стена

        screen.blit(tile, wall.topleft)


# Главный игровой цикл
running = True

while running:

    clock.tick(FPS)

    # Обработка событий
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Главное меню
            if game_state == MENU:

                if event.key == pygame.K_RETURN:
                    game_state = PLAYING

                elif event.key == pygame.K_ESCAPE:
                    running = False

            # Игровой процесс
            elif game_state == PLAYING:

                if event.key == pygame.K_ESCAPE:
                    game_state = PAUSED

            # Меню паузы
            elif game_state == PAUSED:

                if event.key == pygame.K_RETURN:
                    game_state = PLAYING

                elif event.key == pygame.K_m:
                    game_state = MENU

                elif event.key == pygame.K_ESCAPE:
                    running = False

            # Перезапуск после победы или поражения
            elif game_state in (WON, GAME_OVER):

                if event.key == pygame.K_r:
                    restart_game()

    # Игровой процесс
    if game_state == PLAYING:

        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1

        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1

        player.move(dx, dy, walls)

        # Проверка здоровья
        if player.health <= 0:
            game_state = GAME_OVER

        # Проверка выхода
        elif exit_rect and player.rect.colliderect(exit_rect):
            next_level()

    # Отрисовка
    screen.fill(BLACK)

    if game_state == MENU:

        draw_menu(screen, title_font, small_font)

    elif game_state in (PLAYING, PAUSED, WON, GAME_OVER):

        # Карта: текстурированный пол и каменные стены
        draw_dungeon_map()

        # Выход
        if exit_rect:
            pygame.draw.rect(screen, GREEN, exit_rect, border_radius=5)
            pygame.draw.rect(screen, GOLD, exit_rect, 2, border_radius=5)

        # Игрок
        player.draw(screen)

        # Заголовок
        title = font.render("DUNGEON ESCAPE", True, GOLD)
        screen.blit(title, (10, 10))

        # Номер уровня
        level_text = small_font.render(
            f"Level: {level_number}/{len(LEVELS)}",
            True,
            WHITE
        )

        screen.blit(level_text, (WIDTH - 160, 15))

        # Интерфейс
        draw_hud(screen, font, player.health, player.score)

        # Финальная победа
        if game_state == WON:

            draw_message(
                screen,
                font,
                "YOU ESCAPED!",
                "You completed all 3 levels! Press R to play again"
            )

        # Поражение
        elif game_state == GAME_OVER:

            draw_game_over(screen, font)

        # Меню паузы
        elif game_state == PAUSED:

            draw_pause_menu(screen, title_font, small_font)

    # Обновление экрана
    pygame.display.flip()


# Завершение игры
pygame.quit()
sys.exit()
