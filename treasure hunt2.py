import pygame
import random
import sys
import json
import os
import heapq
import textwrap

pygame.init()

WIDTH, HEIGHT = 800, 600
TILE_SIZE = 50
ROWS, COLS = HEIGHT // TILE_SIZE, WIDTH // TILE_SIZE

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
SAND = (238, 214, 175)
DARK_TEXT = (50, 50, 50)
PLAYER_COLOR = (0, 100, 255)
LIGHT_PINK = (255, 224, 224)
LIGHT_BLUE = (204, 204, 153)
LIGHT_PURPLE=(175,214,255)
PEACH=(255,218,185)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Treasure Hunt Adventure")

font = pygame.font.SysFont('bookmanoldstyle', 24)
big_font = pygame.font.SysFont('bookmanoldstyle', 42, bold=True)

# Load riddles
def load_riddles():
    try:
        with open('riddles.json', 'r') as file:
            riddles = json.load(file)
            return riddles
    except Exception as e:
        print(f"Error loading riddles: {e}")
        pygame.quit()
        sys.exit()

riddles_pool = load_riddles()
used_riddles = []

# Clickable Popup
def show_popup(message, buttons):
    popup_width, popup_height = 500, 250
    popup = pygame.Surface((popup_width, popup_height))
    popup.fill(WHITE)
    pygame.draw.rect(popup, DARK_TEXT, popup.get_rect(), 3)

    msg_lines = message.split('\n')
    for i, line in enumerate(msg_lines):
        msg_text = font.render(line, True, DARK_TEXT)
        popup.blit(msg_text, (popup_width//2 - msg_text.get_width()//2, 40 + i * 30))

    btn_rects = []
    for i, (label, action) in enumerate(buttons):
        rect = pygame.Rect(100 + i*150, 170, 120, 40)
        pygame.draw.rect(popup, LIGHT_PURPLE, rect)
        pygame.draw.rect(popup, DARK_TEXT, rect, 2)
        text = font.render(label, True, DARK_TEXT)
        popup.blit(text, (rect.x + (120 - text.get_width())//2, rect.y + 10))
        btn_rects.append((rect, action))

    screen.blit(popup, (WIDTH//2 - popup_width//2, HEIGHT//2 - popup_height//2))
    pygame.display.update()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                for rect, action in btn_rects:
                    global_rect = rect.move(WIDTH//2 - popup_width//2, HEIGHT//2 - popup_height//2)
                    if global_rect.collidepoint(mouse_x, mouse_y):
                        return action()

# Instructions Screen
def show_instructions():
    while True:
        screen.fill(LIGHT_PINK)
        border_rect = pygame.Rect(50, 50, WIDTH - 100, HEIGHT - 100)
        pygame.draw.rect(screen,WHITE , border_rect, border_radius=20)
        pygame.draw.rect(screen, DARK_TEXT, border_rect, 4, border_radius=20)

        title = big_font.render("Welcome to the Treasure Hunt!", True, DARK_TEXT)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))

        instructions = [
            "1.Use Arrow Keys to move your pirate.",
            "2.Reach bright yellow stars to face riddles.",
            "3.Solve riddles to earn coins!",
            "4.Wrong answer? You lose a life.",
            "5.You have 3 lives. Use them wisely!",
            "6.Collect bonus coins for perfect solving!",
            "7.Reach the red square after solving all riddles.",
            "8.Be aware, donot hit rocks or trees.",
            "9.At the end, you can continue or quit the game.",
            "10.Press SPACE to begin your adventure!"
        ]

        for i, line in enumerate(instructions):
            rendered = font.render(line, True, DARK_TEXT)
            screen.blit(rendered, (WIDTH//2 - rendered.get_width()//2, 160 + i * 40))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

# Difficulty Selection
def choose_difficulty():
    while True:
        screen.fill(LIGHT_BLUE)
        title = big_font.render("Select Difficulty", True, DARK_TEXT)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))

        options = ["E - Easy", "M - Medium", "H - Hard"]
        for i, option in enumerate(options):
            text = font.render(option, True, DARK_TEXT)
            screen.blit(text, (WIDTH//2 - text.get_width()//2, 200 + i*50))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    return "easy"
                elif event.key == pygame.K_m:
                    return "medium"
                elif event.key == pygame.K_h:
                    return "hard"

# Ask a riddle with textwrap
def ask_riddle():
    global used_riddles
    available = [r for r in riddles_pool if r not in used_riddles]
    if not available:
        return True

    riddle = random.choice(available)
    used_riddles.append(riddle)

    input_box = pygame.Rect(WIDTH//2-150, HEIGHT//2+50, 300, 40)
    user_text = ''
    while True:
        screen.fill(LIGHT_PURPLE)

        wrapped_lines = textwrap.wrap(riddle['question'], width=40)
        for i, line in enumerate(wrapped_lines):
            question_line = font.render(line, True, DARK_TEXT)
            screen.blit(question_line, (WIDTH//2 - question_line.get_width()//2, HEIGHT//4 + i * 35))

        pygame.draw.rect(screen, WHITE, input_box, 2)
        text_surface = font.render(user_text, True, DARK_TEXT)
        screen.blit(text_surface, (input_box.x+5, input_box.y+5))

        prompt = font.render("Type answer and Press Enter", True, DARK_TEXT)
        screen.blit(prompt, (WIDTH//2 - prompt.get_width()//2, HEIGHT - 100))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    answer = user_text.strip().lower()
                    if answer in [ans.lower() for ans in riddle['answers']]:
                        return True
                    else:
                        return False
                elif event.key == pygame.K_BACKSPACE:
                    user_text = user_text[:-1]
                else:
                    user_text += event.unicode

# Map generation and drawing
def generate_map(settings):
    grid = [['' for _ in range(COLS)] for _ in range(ROWS)]
    def place(item, count):
        for _ in range(count):
            while True:
                x = random.randint(0, COLS-1)
                y = random.randint(0, ROWS-1)
                if grid[y][x] == '':
                    grid[y][x] = item
                    break
    place('tree', settings['trees'])
    place('rock', settings['rocks'])
    place('coin', settings['coins'])
    place('riddle', settings['riddles'])
    place('treasure', 1)
    return grid

def draw_map(grid, player_pos):
    for y in range(ROWS):
        for x in range(COLS):
            tile = grid[y][x]
            rect = pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE)
            if tile == 'tree':
                pygame.draw.rect(screen, (34,139,34), rect)
            elif tile == 'rock':
                pygame.draw.rect(screen, (105,105,105), rect)
            elif tile == 'coin':
                pygame.draw.circle(screen, (255,223,0), rect.center, TILE_SIZE//3)
            elif tile == 'riddle':
                pygame.draw.circle(screen, (255,255,0), rect.center, TILE_SIZE//4)
            elif tile == 'treasure':
                pygame.draw.rect(screen, (255,0,0), rect)
    pygame.draw.rect(screen, PLAYER_COLOR, (player_pos[0]*TILE_SIZE, player_pos[1]*TILE_SIZE, TILE_SIZE, TILE_SIZE))

# Main Game Loop
def main():
    show_instructions()
    while True:
        difficulty = choose_difficulty()
        settings = {
            "easy": {"trees": 10, "rocks": 5, "coins": 5, "riddles": 5},
            "medium": {"trees": 15, "rocks": 10, "coins": 10, "riddles": 7},
            "hard": {"trees": 20, "rocks": 15, "coins": 15, "riddles": 10}
        }[difficulty]

        lives = 3
        coins = 0
        player_pos = [0, 0]
        grid = generate_map(settings)
        clock = pygame.time.Clock()
        riddle_count = 0
        total_riddles = settings['riddles']
        level_completed = False

        while True:
            screen.fill(SAND)
            draw_map(grid, player_pos)

            info = font.render(f"Lives: {lives} | Coins: {coins}", True, DARK_TEXT)
            screen.blit(info, (10, 10))
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            keys = pygame.key.get_pressed()
            dx, dy = 0, 0
            if keys[pygame.K_LEFT]: dx = -1
            if keys[pygame.K_RIGHT]: dx = 1
            if keys[pygame.K_UP]: dy = -1
            if keys[pygame.K_DOWN]: dy = 1

            new_x = player_pos[0] + dx
            new_y = player_pos[1] + dy

            if 0 <= new_x < COLS and 0 <= new_y < ROWS:
                if grid[new_y][new_x] != 'rock':
                    player_pos = [new_x, new_y]

            tile = grid[player_pos[1]][player_pos[0]]
            if tile == 'coin':
                coins += 1
                grid[player_pos[1]][player_pos[0]] = ''

            elif tile == 'riddle':
                result = ask_riddle()
                if result:
                    coins += 5
                else:
                    lives -= 1
                    if lives <= 0:
                        def retry():
                            main()
                        show_popup("You lost all your lives!", [("Retry", retry), ("Quit", lambda: sys.exit())])
                riddle_count += 1
                grid[player_pos[1]][player_pos[0]] = ''

                if riddle_count >= total_riddles and not level_completed:
                    if lives > 0:
                        coins += 50
                        def play_again():
                            main()
                        def quit_game():
                            pygame.quit()
                            sys.exit()
                        show_popup(f"Congratulations!\nCoins: {coins}\nLives: {lives}", [
                            ("Play Again", play_again),
                            ("Quit", quit_game)
                        ])
                    else:
                        def quit_game():
                            pygame.quit()
                            sys.exit()
                        show_popup("You have no lives left! Game over.", [
                            ("Quit", quit_game)
                        ])
                    return

            elif tile == 'treasure' and riddle_count >= total_riddles:
                def play_again():
                    main()
                def quit_game():
                    pygame.quit()
                    sys.exit()
                show_popup("You found the treasure!", [("Play Again", play_again), ("Quit", quit_game)])
                return

            clock.tick(10)

if __name__ == "__main__":
    main()
