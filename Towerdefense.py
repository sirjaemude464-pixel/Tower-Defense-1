# ==========================================
# REQUIREMENTS
# These are the necessary modules to run the game.
# ==========================================
import pygame
import math
import random

pygame.init()
pygame.mixer.init() 

SCREEN_WIDTH, SCREEN_HEIGHT = 1024, 768
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
font_main = pygame.font.SysFont("Arial", 60, bold=True)
font_menu = pygame.font.SysFont("Arial", 40)
font_small = pygame.font.SysFont("Arial", 25)

DIFFICULTY = {"BASIC": 60, "INTERMEDIATE": 30, "ADVANCED": 15}
current_difficulty = "BASIC"

# ==========================================
# CLASSES (Alternative Data Structures)
# No actual Python 'classes' are used. Instead, lists and 
# dictionaries act as the containers for our game objects.
# ==========================================
towers = []
bullets = []
enemies = []

spawn_timer = 0
enemies_spawned = 0
MAX_ENEMIES = 30 

# ==========================================
# STATES (Initialization)
# This single string variable controls what screen is active.
# ==========================================
game_state = "WELCOME" 

money = 200
tower_cost = 100
fire_rate = 30 
start_time = pygame.time.get_ticks()
global_tower_level = 1
current_volume = 0.5

# ==========================================
# ASSETS
# This attempts to load an external sound file.
# ==========================================
try:
    pygame.mixer.music.load("music.mp3")
    pygame.mixer.music.set_volume(current_volume)
    pygame.mixer.music.play(-1) 
except pygame.error:
    pass

def reset_game():
    global towers, bullets, enemies, spawn_timer, enemies_spawned, money
    towers, bullets, enemies = [], [], []
    spawn_timer, enemies_spawned = 0, 0
    money = 200

running = True
while running:
    current_time = pygame.time.get_ticks()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            
            # ==========================================
            # STATES (Transitions)
            # Click behaviors change depending on the current state.
            # ==========================================
            if game_state == "WELCOME": 
                if (current_time - start_time) > 15000 and 350 < mx < 670 and 400 < my < 460:
                    game_state = "MENU"
                    
            elif game_state == "MENU":
                if 400 < mx < 600:
                    if 200 < my < 250:
                        current_difficulty = "BASIC"
                    elif 260 < my < 310:
                        current_difficulty = "INTERMEDIATE"
                    elif 320 < my < 370:
                        current_difficulty = "ADVANCED"
                
                if 650 < mx < 900 and 480 < my < 530:
                    if money >= 150 and global_tower_level < 3:
                        money -= 150
                        global_tower_level += 1

                if 400 < mx < 600 and 600 < my < 660:
                    reset_game()
                    game_state = "PLAYING"
                    
            elif game_state == "PLAYING":
                if 800 < mx < 900 and 20 < my < 60:
                    game_state = "PAUSED"
                elif 910 < mx < 1010 and 20 < my < 60:
                    game_state = "MENU"
                elif 680 < mx < 780 and 20 < my < 60:
                    current_volume -= 0.1
                    if current_volume < 0: 
                        current_volume = 1.0 
                    pygame.mixer.music.set_volume(current_volume)
                elif my > 80:
                    if money >= tower_cost:
                        # ==========================================
                        # CLASSES (Instantiation equivalent)
                        # Appending a new "Tower" object (as a list).
                        # ==========================================
                        towers.append([mx, my, global_tower_level])
                        money -= tower_cost
                
            elif game_state == "PAUSED":
                if 400 < mx < 600 and 300 < my < 360:
                    game_state = "PLAYING"
                elif 400 < mx < 600 and 400 < my < 460:
                    game_state = "MENU"
                    
            elif game_state in ["WON", "LOST"]:
                if 350 < mx < 450 and 500 < my < 550:
                    game_state = "MENU"
                elif 500 < mx < 600 and 500 < my < 550:
                    running = False

    if game_state == "PLAYING":
        spawn_timer += 1
        if spawn_timer > DIFFICULTY[current_difficulty] and enemies_spawned < MAX_ENEMIES:
            enemy_type = random.choice(["DRONE", "HELICOPTER", "JET", "MISSILE"])
            
            if enemy_type == "DRONE":
                hp, speed = 50, 2
            elif enemy_type == "HELICOPTER":
                hp, speed = 100, 1.5
            elif enemy_type == "JET":
                hp, speed = 150, 3.5
            elif enemy_type == "MISSILE":
                hp, speed = 200, 5
                
            if current_difficulty == "INTERMEDIATE":
                speed *= 1.5
            elif current_difficulty == "ADVANCED":
                speed *= 2.0
                
            # ==========================================
            # CLASSES (Instantiation equivalent)
            # Appending a new "Enemy" object (as a dictionary).
            # ==========================================
            enemies.append({'x': -50, 'y': random.randint(100, 600), 'hp': hp, 'type': enemy_type, 'speed': speed})
            enemies_spawned += 1
            spawn_timer = 0
        
        for e in enemies[:]:
            e['x'] += e['speed']
            if e['x'] > SCREEN_WIDTH: 
                game_state = "LOST"
            for t in towers:
                if random.randint(1, 10) == 1: 
                    # ==========================================
                    # CLASSES (Instantiation equivalent)
                    # Appending a new "Bullet" object.
                    # ==========================================
                    bullets.append({'pos': [t[0], t[1]], 'target': e, 'damage': t[2] * 50})
                    
        for b in bullets[:]:
            target = b['target']
            if target not in enemies:
                bullets.remove(b)
                continue
            dx, dy = target['x'] - b['pos'][0], target['y'] - b['pos'][1]
            dist = math.hypot(dx, dy)
            if dist > 10:
                b['pos'][0] += (dx / dist) * 20
                b['pos'][1] += (dy / dist) * 20
            else:
                bullets.remove(b)
                target['hp'] -= b['damage']
                if target['hp'] <= 0 and target in enemies:
                    enemies.remove(target)
                    money += 20
                    
        if enemies_spawned >= MAX_ENEMIES and len(enemies) == 0: 
            game_state = "WON"

    screen.fill((25, 45, 65))

    # ==========================================
    # STATES (Rendering)
    # The game draws different things based on the state.
    # ==========================================
    if game_state in ["PLAYING", "PAUSED"]:
        for e in enemies:
            ex, ey = int(e['x']), int(e['y'])
            
            # ==========================================
            # SPRITES (Enemies)
            # Instead of image files, sprites are drawn manually 
            # using Pygame's geometric shapes.
            # ==========================================
            if e['type'] == "DRONE":
                pygame.draw.circle(screen, (150, 150, 150), (ex, ey), 8)
                pygame.draw.line(screen, (200, 200, 200), (ex-12, ey-12), (ex+12, ey+12), 3)
                pygame.draw.line(screen, (200, 200, 200), (ex-12, ey+12), (ex+12, ey-12), 3)
                pygame.draw.circle(screen, (50, 50, 50), (ex-12, ey-12), 4)
                pygame.draw.circle(screen, (50, 50, 50), (ex+12, ey+12), 4)
                pygame.draw.circle(screen, (50, 50, 50), (ex-12, ey+12), 4)
                pygame.draw.circle(screen, (50, 50, 50), (ex+12, ey-12), 4)
                
            elif e['type'] == "HELICOPTER":
                pygame.draw.ellipse(screen, (0, 100, 0), (ex-15, ey-8, 30, 16))
                pygame.draw.rect(screen, (0, 80, 0), (ex-25, ey-2, 15, 4))
                pygame.draw.polygon(screen, (0, 100, 0), [(ex-25, ey-6), (ex-30, ey-2), (ex-25, ey+2)])
                pygame.draw.line(screen, (200, 200, 200), (ex-15, ey-10), (ex+15, ey-10), 2)
                pygame.draw.line(screen, (100, 100, 100), (ex, ey-8), (ex, ey-10), 2)
                
            elif e['type'] == "JET":
                pygame.draw.polygon(screen, (100, 100, 150), [(ex+20, ey), (ex-15, ey-8), (ex-15, ey+8)])
                pygame.draw.polygon(screen, (80, 80, 120), [(ex+5, ey), (ex-10, ey-20), (ex-20, ey-20), (ex-5, ey)])
                pygame.draw.polygon(screen, (80, 80, 120), [(ex+5, ey), (ex-10, ey+20), (ex-20, ey+20), (ex-5, ey)])
                pygame.draw.circle(screen, (200, 255, 255), (ex+5, ey), 3)
                
            elif e['type'] == "MISSILE":
                pygame.draw.rect(screen, (200, 200, 200), (ex-15, ey-4, 30, 8))
                pygame.draw.polygon(screen, (255, 0, 0), [(ex+15, ey-4), (ex+25, ey), (ex+15, ey+4)])
                pygame.draw.polygon(screen, (100, 100, 100), [(ex-15, ey-4), (ex-20, ey-8), (ex-10, ey-4)])
                pygame.draw.polygon(screen, (100, 100, 100), [(ex-15, ey+4), (ex-20, ey+8), (ex-10, ey+4)])
                pygame.draw.polygon(screen, (255, 165, 0), [(ex-15, ey-3), (ex-25, ey), (ex-15, ey+3)])
            
        for t in towers:
            tx, ty, lvl = t[0], t[1], t[2]
            c1 = (100, 50, 50) if lvl == 1 else (50, 100, 50) if lvl == 2 else (50, 50, 100)
            c2 = (120, 60, 60) if lvl == 1 else (60, 120, 60) if lvl == 2 else (60, 60, 120)
            c3 = (140, 70, 70) if lvl == 1 else (70, 140, 70) if lvl == 2 else (70, 70, 140)
            
            # ==========================================
            # SPRITES (Towers)
            # Hand-drawn geometry for the towers.
            # ==========================================
            pygame.draw.rect(screen, c1, (tx-15, ty+5, 30, 15))
            pygame.draw.rect(screen, c2, (tx-10, ty-10, 20, 15))
            pygame.draw.rect(screen, c3, (tx-5, ty-25, 10, 15))
            
            for i in range(lvl):
                pygame.draw.circle(screen, (255, 255, 0), (tx - 8 + (i * 8), ty + 12), 2)
            
        for b in bullets: 
            # ==========================================
            # SPRITES (Bullets)
            # Yellow circles representing the bullets.
            # ==========================================
            pygame.draw.circle(screen, (255, 255, 0), (int(b['pos'][0]), int(b['pos'][1])), 5)
        
        pygame.draw.rect(screen, (0, 150, 150), (680, 20, 100, 40), border_radius=5)
        screen.blit(font_small.render("VOL -", True, (255, 255, 255)), (700, 25))

        pygame.draw.rect(screen, (150, 150, 0), (800, 20, 100, 40), border_radius=5)
        screen.blit(font_small.render("PAUSE", True, (0, 0, 0)), (815, 25))
        
        pygame.draw.rect(screen, (200, 0, 0), (910, 20, 100, 40), border_radius=5)
        screen.blit(font_small.render("EXIT", True, (255, 255, 255)), (935, 25))

        if game_state == "PAUSED":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(150)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            
            screen.blit(font_main.render("GAME PAUSED", True, (255, 255, 255)), (330, 200))
            
            pygame.draw.rect(screen, (0, 150, 0), (400, 300, 200, 60), border_radius=10)
            screen.blit(font_menu.render("RESUME", True, (255, 255, 255)), (425, 305))
            
            pygame.draw.rect(screen, (200, 0, 0), (400, 400, 200, 60), border_radius=10)
            screen.blit(font_menu.render("EXIT", True, (255, 255, 255)), (460, 405))
    
    elif game_state == "WELCOME":
        pulse = math.sin(current_time / 500) * 15
        screen.blit(font_main.render("WELCOME", True, (173, 216, 230)), (350, 200 + pulse))
        
        if (current_time - start_time) > 15000:
            screen.blit(font_small.render("Created by: Sir JAE MUDE", True, (255, 165, 0)), (350, 270))
            pygame.draw.rect(screen, (0, 100, 100), (350, 400, 300, 60), border_radius=10)
            screen.blit(font_small.render("Click to Continue", True, (255, 255, 255)), (410, 418))
    
    elif game_state == "MENU":
        screen.blit(font_menu.render("SELECT DIFFICULTY", True, (255, 255, 255)), (350, 100))
        for i, diff in enumerate(["BASIC", "INTERMEDIATE", "ADVANCED"]):
            color = (0, 255, 0) if diff == current_difficulty else (150, 150, 150)
            screen.blit(font_menu.render(diff, True, color), (400, 200 + (i * 60)))
            
        screen.blit(font_menu.render("TOWERS AVAILABLE:", True, (255, 255, 255)), (350, 420))
        tx, ty = 390, 500
        
        lvl = global_tower_level
        c1 = (100, 50, 50) if lvl == 1 else (50, 100, 50) if lvl == 2 else (50, 50, 100)
        c2 = (120, 60, 60) if lvl == 1 else (60, 120, 60) if lvl == 2 else (60, 60, 120)
        c3 = (140, 70, 70) if lvl == 1 else (70, 140, 70) if lvl == 2 else (70, 70, 140)
        
        # Menu Tower Sprite preview
        pygame.draw.rect(screen, c1, (tx-15, ty+5, 30, 15))
        pygame.draw.rect(screen, c2, (tx-10, ty-10, 20, 15))
        pygame.draw.rect(screen, c3, (tx-5, ty-25, 10, 15))
        
        for i in range(lvl):
            pygame.draw.circle(screen, (255, 255, 0), (tx - 8 + (i * 8), ty + 12), 2)
            
        screen.blit(font_small.render(f"Standard Turret (Level {lvl})", True, (200, 200, 200)), (430, 480))
        
        pygame.draw.rect(screen, (150, 100, 0) if global_tower_level < 3 else (100, 100, 100), (650, 480, 270, 50), border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), (650, 480, 270, 50), 3, border_radius=10)
        text = f"UPGRADE LVL {global_tower_level + 1} ($150)" if global_tower_level < 3 else "MAX LEVEL REACHED"
        screen.blit(font_small.render(text, True, (255, 255, 255)), (665, 490))

        pygame.draw.rect(screen, (0, 200, 0), (400, 600, 200, 60), border_radius=10)
        screen.blit(font_main.render("PLAY", True, (255, 255, 255)), (430, 595))
            
    elif game_state in ["WON", "LOST"]:
        msg = "ENEMY DEFEATED!" if game_state == "WON" else "YOU HAVE LOST!"
        screen.blit(font_main.render(msg, True, (0, 255, 0) if game_state == "WON" else (255, 0, 0)), (250, 100))
        screen.blit(font_menu.render(f"Score: {money}", True, (255, 255, 255)), (400, 200))
        
        pygame.draw.rect(screen, (0, 100, 200), (350, 500, 100, 50), border_radius=5)
        screen.blit(font_small.render("MENU", True, (255, 255, 255)), (365, 510))
        
        pygame.draw.rect(screen, (200, 0, 0), (500, 500, 100, 50), border_radius=5)
        screen.blit(font_small.render("EXIT", True, (255, 255, 255)), (525, 510))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()