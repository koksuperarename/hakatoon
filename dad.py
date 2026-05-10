
import pygame
import random
import math
import sys

pygame.init()

# ---------------- НАЛАШТУВАННЯ ----------------

WIDTH, HEIGHT = 1000, 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Марс")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 210, 0)
RED = (220, 50, 50)
GREEN = (50, 220, 50)
GRAY = (80, 80, 80)
LIGHT_GRAY = (140, 140, 140)

font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 60)

player_img = pygame.image.load("Astronaut.png")
player_img = pygame.transform.scale(player_img, (50, 50))

respawn_time = 5000

# -------------------------------------------------

# ---------------- МЕНЮ ----------------

def draw_button(text, x, y, w, h, color):

    pygame.draw.rect(screen, color, (x, y, w, h), border_radius=10)

    txt = font.render(text, True, WHITE)

    screen.blit(
        txt,
        (
            x + w // 2 - txt.get_width() // 2,
            y + h // 2 - txt.get_height() // 2
        )
    )

def menu():

    while True:

        screen.fill((90, 35, 25))

        title = big_font.render("МАРС", True, WHITE)

        screen.blit(
            title,
            (
                WIDTH // 2 - title.get_width() // 2,
                120
            )
        )

        mx, my = pygame.mouse.get_pos()

        start_color = LIGHT_GRAY
        exit_color = LIGHT_GRAY

        if 350 < mx < 650 and 300 < my < 380:
            start_color = GREEN

        if 350 < mx < 650 and 420 < my < 500:
            exit_color = RED

        draw_button("ПОЧАТИ ГРУ", 350, 300, 300, 80, start_color)
        draw_button("ВИЙТИ", 350, 420, 300, 80, exit_color)

        pygame.display.update()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    # старт
                    if 350 < mx < 650 and 300 < my < 380:
                        return

                    # вихід
                    if 350 < mx < 650 and 420 < my < 500:
                        pygame.quit()
                        sys.exit()

# -------------------------------------------------

menu()

# ---------------- ГРАВЕЦЬ ----------------

player = {
    "x": WIDTH // 2,
    "y": HEIGHT // 2,
    "speed": 7,
    "ore": 0
}

# ---------------- МАГАЗИН ----------------

shop = {
    "x": WIDTH - 170,
    "y": HEIGHT - 170,
    "w": 140,
    "h": 140
}

pickaxe_level = 1
strength_level = 1
speed_level = 1

MAX_PICKAXE = 8
MAX_STRENGTH = 5
MAX_SPEED = 2

pickaxe_cost = 5
strength_cost = 8
speed_cost = 10

player_damage = 20

# -------------------------------------------------

# кратери
craters = []

for i in range(18):

    craters.append((
        random.randint(100, WIDTH - 100),
        random.randint(100, HEIGHT - 100),
        random.randint(20, 60)
    ))

# ---------------- РУДИ ----------------

ores = []

def noise(x, y):

    return (
        math.sin(x * 0.08) +
        math.cos(y * 0.08)
    ) * 40 + random.randint(-15, 15)

for x in range(0, WIDTH, 50):

    for y in range(0, HEIGHT, 50):

        if noise(x, y) > 35:

            ores.append({
                "x": x + random.randint(-10, 10),
                "y": y + random.randint(-10, 10),
                "size": 10,
                "mined": False,
                "mined_time": 0
            })

# -------------------------------------------------

# ---------------- ВОРОГ ----------------

enemy_respawn_time = 60000
enemy_dead_time = 0

enemy = {
    "x": random.randint(100, WIDTH - 100),
    "y": random.randint(100, HEIGHT - 100),
    "size": 40,
    "speed": 2,
    "hp": 100,
    "alive": True,
    "target_ore": None
}

# -------------------------------------------------

running = True

while running:

    clock.tick(60)

    current_time = pygame.time.get_ticks()

    # відновлення руди
    for ore in ores:

        if ore["mined"] and current_time - ore["mined_time"] > respawn_time:
            ore["mined"] = False

    # респавн ворога
    if not enemy["alive"]:

        if current_time - enemy_dead_time > enemy_respawn_time:

            enemy["x"] = random.randint(100, WIDTH - 100)
            enemy["y"] = random.randint(100, HEIGHT - 100)

            enemy["hp"] = 100
            enemy["alive"] = True
            enemy["target_ore"] = None

    # -------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # копання
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:

                for ore in ores:

                    if not ore["mined"]:

                        dx = player["x"] - ore["x"]
                        dy = player["y"] - ore["y"]

                        dist = math.sqrt(dx * dx + dy * dy)

                        if dist < 45:

                            ore["mined"] = True
                            ore["mined_time"] = current_time

                            # більше руди від рівня кірки
                            player["ore"] += pickaxe_level

        # атака + магазин
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mx, my = pygame.mouse.get_pos()

                # ---------------- МАГАЗИН ----------------

                # кірка
                if (
                    shop["x"] + 10 < mx < shop["x"] + 130 and
                    shop["y"] + 20 < my < shop["y"] + 50
                ):

                    if (
                        player["ore"] >= pickaxe_cost and
                        pickaxe_level < MAX_PICKAXE
                    ):

                        player["ore"] -= pickaxe_cost
                        pickaxe_level += 1
                        pickaxe_cost += 5

                # сила
                if (
                    shop["x"] + 10 < mx < shop["x"] + 130 and
                    shop["y"] + 60 < my < shop["y"] + 90
                ):

                    if (
                        player["ore"] >= strength_cost and
                        strength_level < MAX_STRENGTH
                    ):

                        player["ore"] -= strength_cost
                        strength_level += 1

                        player_damage += 10

                        strength_cost += 7

                # швидкість
                if (
                    shop["x"] + 10 < mx < shop["x"] + 130 and
                    shop["y"] + 100 < my < shop["y"] + 130
                ):

                    if (
                        player["ore"] >= speed_cost and
                        speed_level < MAX_SPEED
                    ):

                        player["ore"] -= speed_cost
                        speed_level += 1

                        player["speed"] += 2

                        speed_cost += 10

                # ---------------- АТАКА ----------------

                if enemy["alive"]:

                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    dx = mouse_x - enemy["x"]
                    dy = mouse_y - enemy["y"]

                    dist = math.sqrt(dx * dx + dy * dy)

                    if dist < enemy["size"]:

                        enemy["hp"] -= player_damage

                        if enemy["hp"] <= 0:

                            enemy["alive"] = False
                            enemy_dead_time = current_time

    # ---------------- РУХ ----------------

    keys = pygame.key.get_pressed()

    dx = 0
    dy = 0

    if keys[pygame.K_w]:
        dy -= 1

    if keys[pygame.K_s]:
        dy += 1

    if keys[pygame.K_a]:
        dx -= 1

    if keys[pygame.K_d]:
        dx += 1

    if dx != 0 or dy != 0:

        length = math.sqrt(dx * dx + dy * dy)

        dx /= length
        dy /= length

        player["x"] += dx * player["speed"]
        player["y"] += dy * player["speed"]

    player["x"] = max(0, min(WIDTH, player["x"]))
    player["y"] = max(0, min(HEIGHT, player["y"]))

    # -------------------------------------------------

    # ---------------- ВОРОГ ----------------

    if enemy["alive"]:

        if enemy["target_ore"] is None or enemy["target_ore"]["mined"]:

            nearest_ore = None
            nearest_dist = 999999

            for ore in ores:

                if not ore["mined"]:

                    dx = ore["x"] - enemy["x"]
                    dy = ore["y"] - enemy["y"]

                    dist = math.sqrt(dx * dx + dy * dy)

                    if dist < nearest_dist:

                        nearest_dist = dist
                        nearest_ore = ore

            enemy["target_ore"] = nearest_ore

        # рух до руди
        if enemy["target_ore"]:

            target = enemy["target_ore"]

            dx = target["x"] - enemy["x"]
            dy = target["y"] - enemy["y"]

            dist = math.sqrt(dx * dx + dy * dy)

            if dist != 0:

                dx /= dist
                dy /= dist

                enemy["x"] += dx * enemy["speed"]
                enemy["y"] += dy * enemy["speed"]

            # краде руду
            if dist < 30:

                target["mined"] = True
                target["mined_time"] = current_time

                enemy["target_ore"] = None

    # -------------------------------------------------

    # фон
    screen.fill((120, 45, 30))

    # кратери
    for cx, cy, r in craters:

        pygame.draw.circle(screen, (95, 35, 25), (cx, cy), r)

        pygame.draw.circle(screen, (70, 25, 18), (cx, cy), r // 2)

    # руди
    for ore in ores:

        if not ore["mined"]:

            pygame.draw.rect(
                screen,
                YELLOW,
                (ore["x"], ore["y"], ore["size"], ore["size"])
            )

    # ворог
    if enemy["alive"]:

        pygame.draw.circle(
            screen,
            RED,
            (int(enemy["x"]), int(enemy["y"])),
            enemy["size"]
        )

        # HP bar
        pygame.draw.rect(
            screen,
            RED,
            (enemy["x"] - 40, enemy["y"] - 60, 80, 10)
        )

        pygame.draw.rect(
            screen,
            GREEN,
            (
                enemy["x"] - 40,
                enemy["y"] - 60,
                80 * (enemy["hp"] / 100),
                10
            )
        )

    # гравець
    screen.blit(player_img, (player["x"] - 25, player["y"] - 25))

    # ---------------- UI ----------------

    screen.blit(font.render(f"Руда: {player['ore']}", True, WHITE), (20, 20))

    screen.blit(
        font.render("WASD рух | SPACE копати", True, WHITE),
        (20, 50)
    )

    screen.blit(
        font.render("ЛКМ = атакувати ворога", True, WHITE),
        (20, 80)
    )

    # ---------------- МАГАЗИН ----------------

    pygame.draw.rect(
        screen,
        GRAY,
        (shop["x"], shop["y"], shop["w"], shop["h"]),
        border_radius=10
    )

    title = font.render("МАГАЗИН", True, WHITE)
    screen.blit(title, (shop["x"] + 10, shop["y"] - 30))

    # кірка
    pygame.draw.rect(
        screen,
        LIGHT_GRAY,
        (shop["x"] + 10, shop["y"] + 20, 120, 30),
        border_radius=5
    )

    screen.blit(
        font.render(
            f"Кірка {pickaxe_level}/{MAX_PICKAXE}",
            True,
            BLACK
        ),
        (shop["x"] + 15, shop["y"] + 25)
    )

    # сила
    pygame.draw.rect(
        screen,
        LIGHT_GRAY,
        (shop["x"] + 10, shop["y"] + 60, 120, 30),
        border_radius=5
    )

    screen.blit(
        font.render(
            f"Сила {strength_level}/{MAX_STRENGTH}",
            True,
            BLACK
        ),
        (shop["x"] + 15, shop["y"] + 65)
    )

    # швидкість
    pygame.draw.rect(
        screen,
        LIGHT_GRAY,
        (shop["x"] + 10, shop["y"] + 100, 120, 30),
        border_radius=5
    )

    screen.blit(
        font.render(
            f"Швидк {speed_level}/{MAX_SPEED}",
            True,
            BLACK
        ),
        (shop["x"] + 15, shop["y"] + 105)
    )

    # ціни
    screen.blit(
        font.render(f"Кірка: {pickaxe_cost}", True, WHITE),
        (20, 120)
    )

    screen.blit(
        font.render(f"Сила: {strength_cost}", True, WHITE),
        (20, 150)
    )

    screen.blit(
        font.render(f"Швидкість: {speed_cost}", True, WHITE),
        (20, 180)
    )

    pygame.display.update()

pygame.quit()

