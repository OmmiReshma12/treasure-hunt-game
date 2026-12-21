import pygame
import random
import sys
import json
import os
import heapq

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 800, 600
TILE_SIZE = 50
ROWS, COLS = HEIGHT // TILE_SIZE, WIDTH // TILE_SIZE

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
SAND = (238, 214, 175)
DARK_TEXT = (50, 50, 50)
PLAYER_COLOR = (0, 100, 255)

# Screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Treasure Hunt Adventure")

# Font
font = pygame.font.SysFont(None, 32)
big_font = pygame.font.SysFont(None, 48)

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

# Instructions Screen
def show_instructions():
    while True:
        screen.fill(SAND)
        title = big_font.render("Welcome to the Treasure Hunt!", True, DARK_TEXT)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
        
        instructions = [
            "Find the treasure by solving riddles!",
            "Move using Arrow keys.",
            "Reach riddle stars and answer them.",
            "Each correct riddle gives you coins!",
            "3 Lives. Wrong answer = lose 1 life.",
            "Press SPACE to continue..."
        ]
        
        for i, line in enumerate(instructions):
            text = font.render(line, True, DARK_TEXT)
            screen.blit(text, (80, 150 + i * 40))
        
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
        screen.fill(SAND)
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

# Ask a riddle
def ask_riddle():
    global used_riddles
    available = [r for r in riddles_pool if r not in used_riddles]
    
    if not available:
        return True
    
    riddle = random.choice(available)
    used_riddles.append(riddle)
    
    input_box = pygame.Rect(WIDTH//2-150, HEIGHT//2+50, 300, 40)
    user_text = ''
    active = True
    
    while True:
        screen.fill(SAND)
        
        question = font.render(riddle['question'], True, DARK_TEXT)
        screen.blit(question, (WIDTH//2 - question.get_width()//2, HEIGHT//4))
        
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

# Heuristic for A*
def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

# A* Pathfinding
def a_star_search(grid, start, goal):
    frontier = []
    heapq.heappush(frontier, (0, start))
    came_from = {}
    cost_so_far = {start: 0}
    
    while frontier:
        _, current = heapq.heappop(frontier)
        
        if current == goal:
            break
        
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            next = (current[0]+dx, current[1]+dy)
            if 0 <= next[0] < COLS and 0 <= next[1] < ROWS:
                if grid[next[1]][next[0]] != 'rock':
                    new_cost = cost_so_far[current] + 1
                    if next not in cost_so_far or new_cost < cost_so_far[next]:
                        cost_so_far[next] = new_cost
                        priority = new_cost + heuristic(goal, next)
                        heapq.heappush(frontier, (priority, next))
                        came_from[next] = current
                        
    return came_from

# Generate map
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

# Draw Map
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

# Main Game
def main():
    show_instructions()
    difficulty = choose_difficulty()
    
    settings = {
        "easy": {"trees": 10, "rocks": 5, "coins": 5, "riddles": 5},
        "medium": {"trees": 15, "rocks": 10, "coins": 10, "riddles": 7},
        "hard": {"trees": 20, "rocks": 15, "coins": 15, "riddles": 10}
    }[difficulty]
    
    lives = 3
    coins = 0
    grid = generate_map(settings)
    player_pos = [0,0]
    clock = pygame.time.Clock()
    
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
        if tile == 'riddle':
            if ask_riddle():
                coins += 5
            else:
                lives -= 1
                if lives <= 0:
                    pygame.quit()
                    sys.exit()
            grid[player_pos[1]][player_pos[0]] = ''
        if tile == 'treasure':
            print(f"You found the treasure with {coins} coins!")
            pygame.quit()
            sys.exit()
        
        clock.tick(10)

if __name__ == "__main__":
    main()
