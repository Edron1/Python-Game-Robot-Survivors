# This game is made in the spirit of the game Vampire Survivors. From the given materials, except for door.png
# Completed in 22 May of 2026
# Author Edvard Moiseev
import pygame
import random
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 1000
FPS = 60

clock = pygame.time.Clock()

class Game:
    def __init__(self):
        pygame.init()
        
        self.load_images()
        self.state = "menu"
        self.font = pygame.font.SysFont("Arial", 24)

        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

        pygame.display.set_caption("My Game")

        self.enemies= []
        self.projectiles = []
        self.coins = []

        self.wave_count = 1
        self.killed_in_wave = 0

        self.spawn_timer = 0
        self.spawn_delay = 0    
        self.enemies_to_spawn_in_wave = 0
        self.enemies_spawned_in_wave = 0

        self.boss_active = False
        self.boss_type = None
        self.final_boss_phase = 1
        self.final_boss_spawn_timer = 0
        self.spawned_phase_2 = False
        self.spawned_phase_3 = False
        self.spawned_final_bosses = False

        self.main_loop()
    def load_images(self):
        self.images = {}
        for name in ["coin", "robot", "door", "monster"]:
            self.images[name] = pygame.image.load(name + ".png")
    def main_loop(self):
        while True:
            if self.state == "menu":
                self.handle_menu()
            elif self.state == "game":
                self.handle_game()
            elif self.state == "upgrade":
                self.handle_upgrade()
            elif self.state == "game_over":
                self.handle_game_over()
            elif self.state == "victory":
                self.handle_victory()
            clock.tick(FPS)
    def handle_menu(self):
        self.window.fill((0, 0, 0))
        
        title = self.font.render("ROBOT SURVIVORS", True, (255, 0, 0))
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 150))
        self.window.blit(title, title_rect)
        
        # Инструкции
        controls = self.font.render("Controls: WASD to move | Auto-attack", True, (255, 255, 255))
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH//2, 300))
        self.window.blit(controls, controls_rect)
        
        goal = self.font.render("Goal: Survive 20 waves and defeat the final boss!", True, (255, 255, 255))
        goal_rect = goal.get_rect(center=(SCREEN_WIDTH//2, 350))
        self.window.blit(goal, goal_rect)
        
        upgrade_info = self.font.render("Level up: Choose upgrades to become stronger!", True, (255, 255, 255))
        upgrade_rect = upgrade_info.get_rect(center=(SCREEN_WIDTH//2, 400))
        self.window.blit(upgrade_info, upgrade_rect)
        
        start = self.font.render("Press ENTER to start", True, (255, 255, 0))
        start_rect = start.get_rect(center=(SCREEN_WIDTH//2, 500))
        self.window.blit(start, start_rect)
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.state = "game"
                    self.player = Player(SCREEN_WIDTH//2, SCREEN_HEIGHT//2, self.images)
                    self.wave_count = 20
                    self.init_wave()
                    self.ui = UI(self.player)
                    return
            if event.type == pygame.QUIT:
                exit()

    def handle_game(self):
        self.window.fill((153, 255, 153))
        self.player.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                    exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    self.player.moving_up = True
                if event.key == pygame.K_s:
                    self.player.moving_down = True
                if event.key == pygame.K_a:
                    self.player.moving_left = True
                if event.key == pygame.K_d:
                    self.player.moving_right = True
                if event.key == pygame.K_SPACE:
                    self.player.exp += 10

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_w:
                    self.player.moving_up = False
                if event.key == pygame.K_s:
                    self.player.moving_down = False
                if event.key == pygame.K_a:
                    self.player.moving_left = False
                if event.key == pygame.K_d:
                    self.player.moving_right = False
                    

        self.window.blit(self.player.image, (self.player.x , self.player.y))
        self.ui.draw(self.window)

        for enemy in self.enemies[:]: 
            self.window.blit(enemy.image, (enemy.x, enemy.y))
            enemy.draw_health_bar(self.window)
            distance = enemy.move_towards(self.player.x, self.player.y)
            player_rect = pygame.Rect(self.player.x, self.player.y, self.player.image.get_width(), self.player.image.get_height())
            enemy_rect = pygame.Rect(enemy.x, enemy.y, enemy.image.get_width(), enemy.image.get_height())
            if player_rect.colliderect(enemy_rect):
                if self.player.take_damage(enemy.damage):
                    self.state = "game_over"
                    return
            if distance <= self.player.attack_radius and self.player.attack_timer >= self.player.attack_speed:
                for i in range(self.player.projectile_count):
                    angle_offset = (i - (self.player.projectile_count - 1) / 2) * 0.3
                    projectile = Projectile(self.player.x, self.player.y, self.enemies, self.player.attack_damage, angle_offset)
                    self.projectiles.append(projectile)
                self.player.attack_timer = 0
            
            if enemy.health <= 0:
                if isinstance(enemy, Boss):
                    for _ in range(enemy.reward):
                        offset_x = random.randint(-30, 30)
                        offset_y = random.randint(-30, 30)
                        self.coins.append(Coin(enemy.x + offset_x, enemy.y + offset_y, self.images))
                    
                    if enemy.boss_type == "final":
                        self.spawn_boss("blue")
                        self.spawn_boss("blue")
                        self.spawn_boss("orange")
                        self.spawn_boss("orange")
                        self.spawned_final_bosses = True
                
                self.coins.append(Coin(enemy.x, enemy.y, self.images))
                self.enemies.remove(enemy)
                self.killed_in_wave += 1
            if self.boss_type == "final" and isinstance(enemy, Boss) and enemy.boss_type == "final":
                health_percent = enemy.health / enemy.max_health
                
                if health_percent <= 0.8 and not self.spawned_phase_2:
                    self.spawn_boss("blue")
                    self.spawned_phase_2 = True
                
                if health_percent <= 0.5 and not self.spawned_phase_3:
                    self.spawn_boss("orange")
                    self.spawned_phase_3 = True
                
                if health_percent <= 0.25:
                    self.final_boss_spawn_timer += 1
                    if self.final_boss_spawn_timer >= 60:
                        for _ in range(5):
                            self.spawn_enemy()
                        self.final_boss_spawn_timer = 0
            if self.killed_in_wave >= self.enemies_to_spawn_in_wave:
                if self.boss_type == "final" and not self.spawned_final_bosses:
                    if len(self.enemies) == 0:
                        self.state = "victory"
                else:
                    self.wave_count += 1
                    self.ui.wave += 1
                    self.init_wave()
                pygame.display.flip()
                continue
        for projectile in self.projectiles[:]:
            if projectile.target is None:
                self.projectiles.remove(projectile)
                continue
            projectile.update()
            projectile.draw(self.window)
            
            if projectile.is_hit():
                projectile.target.health -= projectile.damage
                self.projectiles.remove(projectile)

        for coin in self.coins[:]:
            coin.draw_coin(self.window)

            if (self.player.x < coin.x + coin.image.get_width() and
            self.player.x + self.player.image.get_width() > coin.x and
            self.player.y < coin.y + coin.image.get_height() and
            self.player.y + self.player.image.get_height() > coin.y):
                self.coins.remove(coin)
                self.ui.coins += 1
                self.player.exp += 100

        if self.player.exp >= self.player.exp_to_next:
            self.player.level += 1
            self.player.exp -= self.player.exp_to_next
            self.player.exp_to_next += 50
            self.state = "upgrade"

        if self.enemies_spawned_in_wave < self.enemies_to_spawn_in_wave:
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_delay:
                self.spawn_enemy()
                self.spawn_timer = 0
                self.spawn_delay = random.randint(60, 180)
        if self.killed_in_wave >= self.enemies_to_spawn_in_wave:
            if self.boss_type == "final" and not self.spawned_final_bosses:
                if len(self.enemies) == 0:
                    self.state = "victory"
            else:
                self.wave_count += 1
                self.ui.wave += 1
                self.init_wave()
            pygame.display.flip()
            return
        pygame.display.flip()
    def handle_upgrade(self):
        upgrade = UpgradeMenu()
        upgrade.generate_upgrades()

        selected = 0 
        waiting = True

        while waiting:
            upgrade.draw(self.window, self.font, selected)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_w:
                        selected = (selected - 1) % 3
                    elif event.key == pygame.K_s:
                        selected = (selected + 1) % 3
                    elif event.key == pygame.K_RETURN:

                        self.apply_upgrade(upgrade.upgrades[selected])
                        waiting = False
                        break
            
            pygame.display.flip()
            clock.tick(FPS)

        self.player.moving_up = False
        self.player.moving_down = False
        self.player.moving_left = False
        self.player.moving_right = False
        self.state = "game"

    def apply_upgrade(self, upgrade):
        if upgrade["type"] == "damage":
            self.player.attack_damage += upgrade["value"]
        elif upgrade["type"] == "attack_speed":
            self.player.attack_speed = max(10, self.player.attack_speed - upgrade["value"])
        elif upgrade["type"] == "health":
            self.player.max_health += upgrade["value"]
            self.player.health = self.player.max_health
        elif upgrade["type"] == "radius":
            self.player.attack_radius += upgrade["value"]
        elif upgrade["type"] == "projectile":
            self.player.projectile_count += upgrade["value"]

    def spawn_enemy(self):
        if self.boss_active and not hasattr(self, 'boss_spawned'):
            self.boss_spawned = True
            if self.boss_type == "blue":
                self.spawn_boss("blue")
                self.enemies_spawned_in_wave += 1
            elif self.boss_type == "orange":
                self.spawn_boss("orange")
                self.enemies_spawned_in_wave += 1
            elif self.boss_type == "double":
                self.spawn_boss("blue")
                self.spawn_boss("orange")
                self.enemies_spawned_in_wave += 2
            elif self.boss_type == "final":
                self.spawn_boss("final")
                self.enemies_spawned_in_wave += 1
            return
        
        if self.enemies_spawned_in_wave < self.enemies_to_spawn_in_wave:
            x = 0
            y = 0
            side = random.choice(["top", "bottom", "left", "right"])
            if side == "top":
                x = random.randint(0, SCREEN_WIDTH - self.images["monster"].get_width())
                y = random.randint(-50, -10)
            elif side == "bottom":
                x = random.randint(0, SCREEN_WIDTH - self.images["monster"].get_width())
                y = random.randint(SCREEN_HEIGHT + 10, SCREEN_HEIGHT + 50)
            elif side == "left":
                x = random.randint(-50, -10)
                y = random.randint(0, SCREEN_HEIGHT - self.images["monster"].get_height())
            else:
                x = random.randint(SCREEN_WIDTH + 10, SCREEN_WIDTH + 50)
                y = random.randint(0, SCREEN_HEIGHT - self.images["monster"].get_height())
            
            new_enemy = Enemy(x, y, self.images, self.wave_count)
            self.enemies.append(new_enemy)
            self.enemies_spawned_in_wave += 1
    def spawn_boss(self, boss_type):
        x = 0
        y = 0
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            x = random.randint(0, SCREEN_WIDTH - self.images["monster"].get_width())
            y = random.randint(-100, -50)
        elif side == "bottom":
            x = random.randint(0, SCREEN_WIDTH - self.images["monster"].get_width())
            y = random.randint(SCREEN_HEIGHT + 50, SCREEN_HEIGHT + 100)
        elif side == "left":
            x = random.randint(-100, -50)
            y = random.randint(0, SCREEN_HEIGHT - self.images["monster"].get_height())
        else:
            x = random.randint(SCREEN_WIDTH + 50, SCREEN_WIDTH + 100)
            y = random.randint(0, SCREEN_HEIGHT - self.images["monster"].get_height())
        
        boss = Boss(x, y, self.images, boss_type, self.wave_count)
        boss.apply_tint()
        self.enemies.append(boss)

    def init_wave(self):
        self.enemies_to_spawn_in_wave = 5 * self.wave_count
        self.enemies_spawned_in_wave = 0
        self.killed_in_wave = 0
        self.spawn_delay = random.randint(60, 180)
        self.spawn_timer = 0
        self.boss_active = False
        self.boss_spawned = False

        if self.wave_count == 5:
            self.boss_type = "blue"
            self.boss_active = True
            self.spawn_boss("blue")
            self.enemies_spawned_in_wave += 1
        elif self.wave_count == 10:
            self.boss_type = "orange"
            self.boss_active = True
            self.spawn_boss("orange")
            self.enemies_spawned_in_wave += 1
        elif self.wave_count == 15:
            self.boss_type = "double"
            self.boss_active = True
            self.spawn_boss("blue")
            self.spawn_boss("orange")
            self.enemies_spawned_in_wave += 1
        elif self.wave_count == 20:
            self.boss_type = "final"
            self.boss_active = True
            self.spawn_boss("final")
            self.enemies_spawned_in_wave += 1
    def handle_game_over(self):
        self.window.fill((0, 0, 0))
        text = self.font.render("GAME OVER! Press Enter to restart", True, (255, 0, 0))
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.window.blit(text, text_rect)
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                self.reset_game()
                self.state = "game"

    def handle_victory(self):
        self.window.fill((0, 0, 0))
        text = self.font.render("VICTORY! Press Enter to play again", True, (0, 255, 0))
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.window.blit(text, text_rect)
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                self.reset_game()
                self.state = "menu"

    def reset_game(self):
        self.enemies = []
        self.projectiles = []
        self.coins = []
        self.wave_count = 1
        self.killed_in_wave = 0
        self.spawn_timer = 0
        self.enemies_spawned_in_wave = 0
        self.player = Player(SCREEN_WIDTH//2, SCREEN_HEIGHT//2, self.images)
        self.ui = UI(self.player)
        self.init_wave()
class Player:
    def __init__(self, x, y, images):
        self.x = x
        self.y = y
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.exp = 0
        self.exp_to_next = 100
        self.level = 1
        self.attack_radius = 300
        self.attack_damage = 5
        self.attack_cooldown = 0
        self.attack_speed = 160
        self.invincible_timer = 0
        self.image = images["robot"]
        self.moving_up = False
        self.moving_down = False
        self.moving_left = False
        self.moving_right = False
        self.projectile_count = 1
        self.attack_timer = 160
    def take_damage(self, damage):
        if self.invincible_timer > 0:
            return False
        self.health -= damage
        self.invincible_timer = 30
        if self.health <= 0:
            return True
        return False
    def gain_exp(self):
        pass
    def attack(self):
        pass
    def update(self):
        if self.invincible_timer > 0:
            self.invincible_timer -= 1  
        if self.moving_up and self.y>=0:
            self.y -= self.speed
        if self.moving_down and self.y+self.image.get_height()<=SCREEN_HEIGHT:
            self.y += self.speed
        if self.moving_left and self.x>=0:
            self.x -= self.speed
        if self.moving_right and self.x+self.image.get_width()<=SCREEN_WIDTH:
            self.x += self.speed

        self.attack_timer += 1

class Enemy:
    def __init__(self, x, y, images, wave_count):
        base_health = random.randint(15, 25)
        base_damage = random.randint(3, 6)
        scale = 1 + (wave_count - 1) * 0.15
        self.health = int(base_health * scale)
        self.damage = int(base_damage * scale) + (wave_count // 2)
        self.speed = random.randint(1, 4)
        self.x = x
        self.y = y
        self.image_left = images["monster"]
        self.image_right = pygame.transform.flip(images["monster"], True, False)
        self.image = self.image_right 
        self.max_health = self.health

    def move_towards(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y

        distance = math.sqrt(dx*dx + dy*dy)

        if distance == 0:
            return 0
        
        dx = dx / distance
        dy = dy / distance
        
        self.x += dx * self.speed
        self.y += dy * self.speed

        if target_x < self.x:
            self.image = self.image_left
        else:
            self.image = self.image_right
        
        return distance
    def draw_health_bar(self, window):
        bar_width = 30
        bar_height = 5
        x = self.x + (self.image.get_width() - bar_width) // 2
        y = self.y - 10
        
        health_percent = self.health / self.max_health 
        fill_width = bar_width * health_percent
        
        pygame.draw.rect(window, (255, 0, 0), (x, y, bar_width, bar_height))
        pygame.draw.rect(window, (0, 255, 0), (x, y, fill_width, bar_height))

class Projectile:
    def __init__(self, x, y, enemies, damage, angle_offset=0):
        self.x = x
        self.y = y
        self.target = None
        self.damage = damage
        self.enemies = enemies
        self.speed = 10
        self.angle_offset = angle_offset
        self.find_nearest_target()  # ищем цель сразу при создании
    
    def find_nearest_target(self):
        """Находит ближайшего врага из списка"""
        nearest = None
        min_distance = float('inf')
        for enemy in self.enemies:
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            distance = math.sqrt(dx*dx + dy*dy)
            if distance < min_distance:
                min_distance = distance
                nearest = enemy
        self.target = nearest
        return nearest
    
    def draw(self, window):
        pygame.draw.circle(window, (255, 128, 0), (self.x, self.y), 10)
        pygame.draw.circle(window, (255, 255, 0), (self.x, self.y), 6)
    
    def update(self):
        if self.target is None or self.target.health <= 0:
            has_enemies = any(enemy.health > 0 for enemy in self.enemies)
            if not has_enemies:
                self.target = None
                return
            self.find_nearest_target()
            if self.target is None:
                return
        
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 0:
            dx = dx / distance
            dy = dy / distance
            
            if self.angle_offset != 0:
                cos_a = math.cos(self.angle_offset)
                sin_a = math.sin(self.angle_offset)
                original_dx = dx
                dx = dx * cos_a - dy * sin_a
                dy = original_dx * sin_a + dy * cos_a
            
            self.x += dx * self.speed
            self.y += dy * self.speed

    def is_hit(self):
        if self.target is None:
            return False
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.sqrt(dx*dx + dy*dy)
        return distance < 10
    
class Coin:
    def __init__(self, x, y, images):
        self.x = x
        self.y = y
        self.image = images["coin"]
    def draw_coin(self, window):
        window.blit(self.image, (self.x, self.y))

class UI:
    def __init__(self, Player):
        self.player = Player
        self.coins = 0
        self.wave = 1

        self.font = pygame.font.SysFont("Arial", 24)
    def draw(self, window):
        self.draw_health_bar(window)
        self.draw_exp_bar(window)
        self.draw_coins(window)
        self.draw_wave(window)
        self.draw_level(window)
    def draw_health_bar(self, window):
        bar_width = SCREEN_WIDTH - 40
        bar_height = 20
        x = 20
        y = SCREEN_HEIGHT - 40
        
        pygame.draw.rect(window, (100, 0, 0), (x, y, bar_width, bar_height))
        
        health_percent = self.player.health / self.player.max_health
        fill_width = bar_width * health_percent
        pygame.draw.rect(window, (255, 0, 0), (x, y, fill_width, bar_height))
    def draw_exp_bar(self, window):
        bar_width = SCREEN_WIDTH
        bar_height = 10
        
        pygame.draw.rect(window, (0, 0, 100), (0, 0, bar_width, bar_height))

        exp_percent = self.player.exp / self.player.exp_to_next
        fill_width = bar_width * exp_percent

        pygame.draw.rect(window, (102, 178, 255), (0, 0, fill_width, bar_height))
    def draw_coins(self, window):
        text = self.font.render(f"Coins: {self.coins}", True, (0, 0, 0))
        window.blit(text, (15, 15))
    def draw_wave(self, window):
        text = self.font.render(f"Wave: {self.wave}", True, (0,0,0))
        window.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 15))
    def draw_level(self,window):
        text = self.font.render(f"Level: {self.player.level}", True, (0, 0, 0))
        text_rect = text.get_rect(topright=(SCREEN_WIDTH - 15, 15))
        window.blit(text, text_rect)

class UpgradeMenu:
    def __init__(self):
        pass
    
    def draw(self, window, font, selected):
        pygame.draw.rect(window, (60, 60, 60), (300, 100, 400, 600))
    
        title = font.render("Choose Upgrade:", True, (255, 255, 255))
        title_rect = title.get_rect(midtop=(500, 120))
        window.blit(title, title_rect)
        
        y_positions = [220, 360, 500]
        colors = {
            "common": (245, 245, 220), 
            "rare": (0, 0, 255), 
            "legendary": (255, 215, 0)
        }
        
        for i, upgrade in enumerate(self.upgrades):
            y = y_positions[i]
            color = colors[upgrade["rarity"]]
            pygame.draw.rect(window, color, (300, y, 400, 100))

            rarity_text = upgrade["rarity"].capitalize() + " Upgrade!"
            rarity_surface = font.render(rarity_text, True, (0, 0, 0))
            rarity_rect = rarity_surface.get_rect(midtop=(500, y + 5))
            window.blit(rarity_surface, rarity_rect)

            text = font.render(upgrade["description"], True, (0, 0, 0))
            text_rect = text.get_rect(midtop=(500, y + 35))
            window.blit(text, text_rect)

        pygame.draw.rect(window, (255, 255, 255), (295, y_positions[selected] - 5, 410, 110), 3)
        pygame.display.flip()
    
    def generate_upgrades(self):
        self.upgrades = []
        
        all_upgrade_types = ["damage", "attack_speed", "health", "radius"]
        
        for i in range(3):
            rarity = random.choices(
                ["common", "rare", "legendary"],
                weights=[70, 25, 5]
            )[0]
            
            if rarity == "legendary":
                if random.random() < 0.2:
                    upgrade = {
                        "type": "projectile",
                        "rarity": "legendary",
                        "value": 1,
                        "description": "+1 projectile count"
                    }
                    self.upgrades.append(upgrade)
                    continue
            
            chosen_type = random.choice(all_upgrade_types)
            
            if chosen_type == "damage":
                values = {"common": 5, "rare": 10, "legendary": 15}
                value = values[rarity]
                description = f"+{value} damage"
            elif chosen_type == "attack_speed":
                values = {"common": 10, "rare": 15, "legendary": 20}
                value = values[rarity]
                description = f"+{value}% attack speed"
            elif chosen_type == "health":
                values = {"common": 10, "rare": 15, "legendary": 25}
                value = values[rarity]
                description = f"+{value} health"
            elif chosen_type == "radius":
                values = {"common": 30, "rare": 50, "legendary": 80}
                value = values[rarity]
                description = f"+{value} attack radius"
            
            upgrade = {
                "type": chosen_type,
                "rarity": rarity,
                "value": value,
                "description": description
            }
            self.upgrades.append(upgrade)

class Boss(Enemy):
    def __init__(self, x, y, images, boss_type, wave_count):
        super().__init__(x, y, images, wave_count)
        
        self.boss_type = boss_type
        
        if boss_type == "blue":
            self.health = 150
            self.max_health = 150
            self.damage = 20
            self.speed = 1
            self.color = (0, 0, 255)
            self.reward = 10
            self.image = pygame.transform.scale(images["monster"], (64, 64))
            self.image_left = pygame.transform.scale(images["monster"], (64, 64))
            self.image_right = pygame.transform.flip(self.image_left, True, False)
            
        elif boss_type == "orange":
            self.health = 80
            self.max_health = 80
            self.damage = 10
            self.speed = 4
            self.color = (255, 165, 0)
            self.reward = 10
            self.image = pygame.transform.scale(images["monster"], (24, 24))
            self.image_left = pygame.transform.scale(images["monster"], (24, 24))
            self.image_right = pygame.transform.flip(self.image_left, True, False)
            
        elif boss_type == "final":
            self.health = 300
            self.max_health = 300
            self.damage = 8
            self.speed = 3
            self.color = (128, 0, 128)  # фиолетовый
            self.reward = 0
            self.image = pygame.transform.scale(images["monster"], (80, 80))
            self.image_left = pygame.transform.scale(images["monster"], (80, 80))
            self.image_right = pygame.transform.flip(self.image_left, True, False)
    
    def apply_tint(self):
        tint = pygame.Surface(self.image.get_size())
        tint.fill(self.color)
        tint.set_alpha(150)
        self.image.blit(tint, (0, 0))
        self.image_left.blit(tint, (0, 0))
        self.image_right.blit(tint, (0, 0))
    
    def draw_health_bar(self, window):
        bar_width = 200
        bar_height = 15
        x = self.x + (self.image.get_width() - bar_width) // 2
        y = self.y - 20
        
        health_percent = self.health / self.max_health
        fill_width = bar_width * health_percent
        
        pygame.draw.rect(window, (255, 0, 0), (x, y, bar_width, bar_height))
        pygame.draw.rect(window, (0, 255, 0), (x, y, fill_width, bar_height))

if __name__ == "__main__":
    game = Game()