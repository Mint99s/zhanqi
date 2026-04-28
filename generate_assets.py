# -*- coding: utf-8 -*-
"""素材生成器 - 生成游戏所需的所有PNG图片"""

import pygame
import os
from config import GRID_SIZE

# 初始化pygame
pygame.init()

# 创建素材目录
ASSETS_DIR = "assets"
CHARACTERS_DIR = os.path.join(ASSETS_DIR, "characters")
ENEMIES_DIR = os.path.join(ASSETS_DIR, "enemies")
TERRAIN_DIR = os.path.join(ASSETS_DIR, "terrain")
EFFECTS_DIR = os.path.join(ASSETS_DIR, "effects")
UI_DIR = os.path.join(ASSETS_DIR, "ui")

for directory in [CHARACTERS_DIR, ENEMIES_DIR, TERRAIN_DIR, EFFECTS_DIR, UI_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

def draw_character(surface, color, outline_color, character_type):
    """绘制角色"""
    rect = surface.get_rect()
    center_x, center_y = rect.center
    
    if character_type == "warrior":
        # 战士 - 持剑形象
        pygame.draw.circle(surface, color, (center_x, center_y - 5), 12)
        pygame.draw.rect(surface, color, (center_x - 8, center_y + 5, 16, 18))
        pygame.draw.rect(surface, outline_color, (center_x - 10, center_y + 3, 20, 24), 2)
        # 剑
        pygame.draw.rect(surface, (192, 192, 192), (center_x + 12, center_y - 10, 4, 25))
        pygame.draw.rect(surface, outline_color, (center_x + 11, center_y - 11, 6, 27), 1)
        
    elif character_type == "archer":
        # 弓箭手 - 持弓形象
        pygame.draw.circle(surface, color, (center_x, center_y - 5), 12)
        pygame.draw.rect(surface, color, (center_x - 8, center_y + 5, 16, 18))
        pygame.draw.rect(surface, outline_color, (center_x - 10, center_y + 3, 20, 24), 2)
        # 弓
        pygame.draw.arc(surface, outline_color, (center_x - 18, center_y - 10, 15, 30), 0.5, 2.6, 2)
        pygame.draw.line(surface, outline_color, (center_x - 10, center_y - 8), (center_x - 10, center_y + 12), 1)
        
    elif character_type == "mage":
        # 法师 - 持杖形象
        pygame.draw.circle(surface, color, (center_x, center_y - 5), 12)
        pygame.draw.rect(surface, color, (center_x - 8, center_y + 5, 16, 18))
        pygame.draw.rect(surface, outline_color, (center_x - 10, center_y + 3, 20, 24), 2)
        # 法杖
        pygame.draw.rect(surface, (139, 69, 19), (center_x + 10, center_y - 15, 3, 30))
        pygame.draw.circle(surface, (100, 200, 255), (center_x + 12, center_y - 18), 5)

def draw_enemy(surface, color, outline_color, enemy_type):
    """绘制敌人"""
    rect = surface.get_rect()
    center_x, center_y = rect.center
    
    if enemy_type == "slime":
        # 史莱姆 - 水滴形
        pygame.draw.ellipse(surface, color, (center_x - 15, center_y - 5, 30, 25))
        pygame.draw.ellipse(surface, outline_color, (center_x - 15, center_y - 5, 30, 25), 2)
        pygame.draw.circle(surface, (255, 255, 255), (center_x - 6, center_y), 4)
        pygame.draw.circle(surface, (255, 255, 255), (center_x + 6, center_y), 4)
        pygame.draw.circle(surface, (0, 0, 0), (center_x - 6, center_y), 2)
        pygame.draw.circle(surface, (0, 0, 0), (center_x + 6, center_y), 2)
        
    elif enemy_type == "goblin":
        # 哥布林 - 小恶魔形象
        pygame.draw.circle(surface, color, (center_x, center_y - 3), 14)
        pygame.draw.rect(surface, color, (center_x - 10, center_y + 8, 20, 15))
        pygame.draw.rect(surface, outline_color, (center_x - 12, center_y + 6, 24, 19), 2)
        # 耳朵
        pygame.draw.polygon(surface, color, [(center_x - 14, center_y - 8), (center_x - 18, center_y - 20), (center_x - 10, center_y - 12)])
        pygame.draw.polygon(surface, color, [(center_x + 14, center_y - 8), (center_x + 18, center_y - 20), (center_x + 10, center_y - 12)])
        # 眼睛
        pygame.draw.circle(surface, (255, 0, 0), (center_x - 5, center_y - 5), 3)
        pygame.draw.circle(surface, (255, 0, 0), (center_x + 5, center_y - 5), 3)
        
    elif enemy_type == "boss":
        # BOSS - 大型恶魔
        pygame.draw.circle(surface, color, (center_x, center_y - 5), 18)
        pygame.draw.rect(surface, color, (center_x - 15, center_y + 10, 30, 20))
        pygame.draw.rect(surface, outline_color, (center_x - 17, center_y + 8, 34, 24), 2)
        # 角
        pygame.draw.polygon(surface, outline_color, [(center_x - 10, center_y - 15), (center_x - 15, center_y - 30), (center_x - 5, center_y - 18)])
        pygame.draw.polygon(surface, outline_color, [(center_x + 10, center_y - 15), (center_x + 15, center_y - 30), (center_x + 5, center_y - 18)])
        # 眼睛
        pygame.draw.circle(surface, (255, 0, 0), (center_x - 7, center_y - 8), 4)
        pygame.draw.circle(surface, (255, 0, 0), (center_x + 7, center_y - 8), 4)
        # 嘴
        pygame.draw.arc(surface, outline_color, (center_x - 10, center_y + 2, 20, 10), 3.2, 6.2, 2)

def draw_terrain(surface, terrain_type):
    """绘制地形"""
    rect = surface.get_rect()
    
    if terrain_type == "grass":
        # 草地
        surface.fill((34, 139, 34))
        # 草叶效果
        for i in range(5):
            x = 8 + i * 8
            pygame.draw.line(surface, (50, 160, 50), (x, 40), (x, 35), 2)
            pygame.draw.line(surface, (50, 160, 50), (x + 4, 42), (x + 4, 37), 2)
            
    elif terrain_type == "water":
        # 水域
        surface.fill((30, 144, 255))
        # 波纹
        for i in range(3):
            y = 12 + i * 12
            pygame.draw.arc(surface, (100, 180, 255), (5, y, 38, 8), 0, 3.14, 1)
            
    elif terrain_type == "mountain":
        # 山地
        surface.fill((139, 137, 137))
        # 山峰
        pygame.draw.polygon(surface, (100, 100, 100), [(24, 5), (5, 40), (43, 40)])
        pygame.draw.polygon(surface, (160, 160, 160), [(24, 10), (15, 25), (33, 25)])
        pygame.draw.polygon(surface, (255, 255, 255), [(24, 10), (20, 18), (28, 18)])
        
    elif terrain_type == "forest":
        # 森林
        surface.fill((34, 139, 34))
        # 树
        pygame.draw.rect(surface, (139, 69, 19), (20, 30, 8, 15))
        pygame.draw.polygon(surface, (0, 100, 0), [(24, 5), (10, 32), (38, 32)])
        pygame.draw.polygon(surface, (0, 120, 0), [(24, 12), (14, 28), (34, 28)])
        
    elif terrain_type == "road":
        # 道路
        surface.fill((210, 180, 140))
        pygame.draw.line(surface, (180, 150, 110), (0, 24), (48, 24), 4)
        pygame.draw.line(surface, (190, 160, 120), (0, 16), (48, 16), 2)
        pygame.draw.line(surface, (190, 160, 120), (0, 32), (48, 32), 2)

def draw_effect(surface, effect_type):
    """绘制技能特效"""
    rect = surface.get_rect()
    center_x, center_y = rect.center
    
    if effect_type == "attack":
        # 攻击特效 - 剑形
        surface.fill((0, 0, 0))
        surface.set_colorkey((0, 0, 0))
        pygame.draw.polygon(surface, (255, 200, 0), [(center_x, center_y - 20), (center_x - 8, center_y), (center_x, center_y + 5), (center_x + 8, center_y)])
        pygame.draw.polygon(surface, (255, 255, 255), [(center_x, center_y - 15), (center_x - 4, center_y - 2), (center_x, center_y + 2), (center_x + 4, center_y - 2)])
        
    elif effect_type == "magic":
        # 魔法特效 - 星形
        surface.fill((0, 0, 0))
        surface.set_colorkey((0, 0, 0))
        pygame.draw.polygon(surface, (100, 200, 255), [(center_x, center_y - 20), (center_x + 5, center_y - 5), (center_x + 20, center_y), (center_x + 5, center_y + 5), (center_x, center_y + 20), (center_x - 5, center_y + 5), (center_x - 20, center_y), (center_x - 5, center_y - 5)])
        pygame.draw.circle(surface, (255, 255, 255), (center_x, center_y), 8)
        
    elif effect_type == "heal":
        # 治疗特效 - 十字
        surface.fill((0, 0, 0))
        surface.set_colorkey((0, 0, 0))
        pygame.draw.rect(surface, (50, 255, 50), (center_x - 5, center_y - 20, 10, 40))
        pygame.draw.rect(surface, (50, 255, 50), (center_x - 20, center_y - 5, 40, 10))
        pygame.draw.rect(surface, (150, 255, 150), (center_x - 3, center_y - 15, 6, 30))
        pygame.draw.rect(surface, (150, 255, 150), (center_x - 15, center_y - 3, 30, 6))

def draw_ui(surface, ui_type):
    """绘制UI元素"""
    surface.fill((0, 0, 0))
    surface.set_colorkey((0, 0, 0))
    rect = surface.get_rect()
    center_x, center_y = rect.center
    
    if ui_type == "hp_bar_bg":
        # 血条背景
        pygame.draw.rect(surface, (60, 60, 60), (0, 0, 48, 8))
        pygame.draw.rect(surface, (40, 40, 40), (1, 1, 46, 6))
        
    elif ui_type == "hp_bar_green":
        # 绿色血条
        pygame.draw.rect(surface, (0, 200, 0), (0, 0, 48, 8))
        pygame.draw.rect(surface, (0, 255, 0), (1, 1, 46, 3))
        
    elif ui_type == "hp_bar_red":
        # 红色血条
        pygame.draw.rect(surface, (200, 0, 0), (0, 0, 48, 8))
        pygame.draw.rect(surface, (255, 0, 0), (1, 1, 46, 3))
        
    elif ui_type == "selected":
        # 选中框
        pygame.draw.rect(surface, (255, 215, 0), (0, 0, 48, 48), 3)
        pygame.draw.rect(surface, (255, 255, 0), (3, 3, 42, 42), 1)
        
    elif ui_type == "move_range":
        # 移动范围
        surface.fill((0, 100, 255))
        surface.set_alpha(100)
        
    elif ui_type == "attack_range":
        # 攻击范围
        surface.fill((255, 50, 50))
        surface.set_alpha(100)

def generate_assets():
    """生成所有素材"""
    print("开始生成游戏素材...")
    
    # 角色素材
    characters = {
        "warrior": ((50, 150, 255), (30, 100, 200)),
        "archer": ((50, 200, 50), (30, 150, 30)),
        "mage": ((200, 100, 200), (150, 50, 150))
    }
    
    for name, (color, outline) in characters.items():
        surface = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        draw_character(surface, color, outline, name)
        pygame.image.save(surface, os.path.join(CHARACTERS_DIR, f"{name}.png"))
        print(f"已生成: {name}.png")
    
    # 敌人素材
    enemies = {
        "slime": ((0, 255, 200), (0, 200, 150)),
        "goblin": ((100, 200, 0), (50, 150, 0)),
        "boss": ((200, 0, 0), (150, 0, 0))
    }
    
    for name, (color, outline) in enemies.items():
        surface = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        draw_enemy(surface, color, outline, name)
        pygame.image.save(surface, os.path.join(ENEMIES_DIR, f"{name}.png"))
        print(f"已生成: {name}.png")
    
    # 地形素材
    terrains = ["grass", "water", "mountain", "forest", "road"]
    
    for terrain in terrains:
        surface = pygame.Surface((GRID_SIZE, GRID_SIZE))
        draw_terrain(surface, terrain)
        pygame.image.save(surface, os.path.join(TERRAIN_DIR, f"{terrain}.png"))
        print(f"已生成: {terrain}.png")
    
    # 特效素材
    effects = ["attack", "magic", "heal"]
    
    for effect in effects:
        surface = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        draw_effect(surface, effect)
        pygame.image.save(surface, os.path.join(EFFECTS_DIR, f"{effect}.png"))
        print(f"已生成: {effect}.png")
    
    # UI素材
    ui_elements = ["hp_bar_bg", "hp_bar_green", "hp_bar_red", "selected", "move_range", "attack_range"]
    
    for ui in ui_elements:
        surface = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        draw_ui(surface, ui)
        pygame.image.save(surface, os.path.join(UI_DIR, f"{ui}.png"))
        print(f"已生成: {ui}.png")
    
    print("\n所有素材生成完成！")
    print(f"素材目录: {os.path.abspath(ASSETS_DIR)}")

if __name__ == "__main__":
    generate_assets()
