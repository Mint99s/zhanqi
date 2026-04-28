# -*- coding: utf-8 -*-
"""单位类 - 角色和敌人的基类"""

import pygame
import os
from config import GRID_SIZE, TERRAIN_DEFENSE

class Unit:
    """单位基类"""
    
    def __init__(self, unit_type, x, y, is_player=True):
        self.unit_type = unit_type
        self.x = x
        self.y = y
        self.is_player = is_player
        self.has_moved = False
        self.has_attacked = False
        self.is_alive = True
        
        # 加载图像
        self.image = self.load_image()
        self.rect = self.image.get_rect() if self.image else None
        
        # 单位属性
        self.set_stats()
        
    def load_image(self):
        """加载单位图像"""
        if self.is_player:
            image_path = os.path.join("assets", "characters", f"{self.unit_type}.png")
        else:
            image_path = os.path.join("assets", "enemies", f"{self.unit_type}.png")
        
        if os.path.exists(image_path):
            return pygame.image.load(image_path).convert_alpha()
        return None
    
    def set_stats(self):
        """设置单位属性"""
        stats = {
            # 玩家单位
            "warrior": {"max_hp": 100, "hp": 100, "atk": 25, "defense": 15, "move": 3, "range": 1, "name": "战士"},
            "archer": {"max_hp": 70, "hp": 70, "atk": 30, "defense": 8, "move": 4, "range": 3, "name": "弓箭手"},
            "mage": {"max_hp": 60, "hp": 60, "atk": 35, "defense": 5, "move": 2, "range": 2, "name": "法师"},
            
            # 敌人单位
            "slime": {"max_hp": 40, "hp": 40, "atk": 10, "defense": 3, "move": 2, "range": 1, "name": "史莱姆"},
            "goblin": {"max_hp": 60, "hp": 60, "atk": 18, "defense": 8, "move": 3, "range": 1, "name": "哥布林"},
            "boss": {"max_hp": 200, "hp": 200, "atk": 40, "defense": 20, "move": 2, "range": 2, "name": "魔王"}
        }
        
        if self.unit_type in stats:
            for key, value in stats[self.unit_type].items():
                setattr(self, key, value)
    
    def get_pixel_position(self):
        """获取像素位置"""
        return (self.x * GRID_SIZE, self.y * GRID_SIZE)
    
    def draw(self, surface):
        """绘制单位"""
        if self.image and self.is_alive:
            pixel_pos = self.get_pixel_position()
            surface.blit(self.image, pixel_pos)
            
            # 绘制血条
            self.draw_health_bar(surface, pixel_pos)
            
            # 绘制状态指示
            if not self.is_player:
                self.draw_owner_indicator(surface, pixel_pos)
    
    def draw_health_bar(self, surface, pixel_pos):
        """绘制血条"""
        bar_width = GRID_SIZE - 4
        bar_height = 6
        bar_x = pixel_pos[0] + 2
        bar_y = pixel_pos[1] - 8
        
        # 背景
        pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
        
        # 血条
        hp_ratio = self.hp / self.max_hp
        fill_width = int(bar_width * hp_ratio)
        
        if hp_ratio > 0.5:
            color = (0, 200, 0)
        elif hp_ratio > 0.25:
            color = (200, 200, 0)
        else:
            color = (200, 0, 0)
        
        pygame.draw.rect(surface, color, (bar_x + 1, bar_y + 1, fill_width - 2, bar_height - 2))
    
    def draw_owner_indicator(self, surface, pixel_pos):
        """绘制所属者指示（小三角）"""
        # 在血条旁绘制红色小三角表示敌人
        tri_x = pixel_pos[0] + GRID_SIZE - 8
        tri_y = pixel_pos[1] - 6
        pygame.draw.polygon(surface, (255, 0, 0), [(tri_x, tri_y), (tri_x + 6, tri_y + 6), (tri_x, tri_y + 6)])
    
    def take_damage(self, damage):
        """受到伤害"""
        self.hp -= damage
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        return self.hp
    
    def heal(self, amount):
        """治疗"""
        self.hp = min(self.hp + amount, self.max_hp)
        return self.hp
    
    def reset_turn(self):
        """重置回合状态"""
        self.has_moved = False
        self.has_attacked = False
    
    def can_move(self):
        """检查是否可以移动"""
        return not self.has_moved and self.is_alive
    
    def can_attack(self):
        """检查是否可以攻击"""
        return not self.has_attacked and self.is_alive
    
    def get_defense_with_terrain(self, terrain_type):
        """获取带地形加成的防御力"""
        terrain_bonus = TERRAIN_DEFENSE.get(terrain_type, 0)
        return self.defense + terrain_bonus
    
    def __str__(self):
        return f"{self.name} ({self.hp}/{self.max_hp})"


class Skill:
    """技能类"""
    
    def __init__(self, name, damage, range_, cost, skill_type="attack"):
        self.name = name
        self.damage = damage
        self.range = range_
        self.cost = cost
        self.skill_type = skill_type  # "attack", "heal", "buff"
        self.cooldown = 0
        self.max_cooldown = 0
        
    def can_use(self):
        """检查技能是否可用"""
        return self.cooldown <= 0
    
    def use(self):
        """使用技能"""
        if self.can_use():
            self.cooldown = self.max_cooldown
            return True
        return False
    
    def reduce_cooldown(self):
        """减少冷却"""
        if self.cooldown > 0:
            self.cooldown -= 1


# 为单位添加预设技能
def get_unit_skills(unit_type):
    """获取单位预设技能"""
    skills = {
        "warrior": [
            Skill("普通攻击", 0, 1, 0, "attack"),
            Skill("重击", 15, 1, 0, "attack")
        ],
        "archer": [
            Skill("普通射击", 0, 3, 0, "attack"),
            Skill("穿透箭", 10, 4, 0, "attack")
        ],
        "mage": [
            Skill("火球术", 10, 2, 0, "attack"),
            Skill("冰冻术", 15, 2, 0, "attack")
        ],
        "slime": [
            Skill("撞击", 0, 1, 0, "attack")
        ],
        "goblin": [
            Skill("挥砍", 0, 1, 0, "attack"),
            Skill("偷袭", 8, 1, 0, "attack")
        ],
        "boss": [
            Skill("黑暗冲击", 20, 2, 0, "attack"),
            Skill("毁灭打击", 40, 1, 0, "attack")
        ]
    }
    return skills.get(unit_type, [Skill("攻击", 0, 1, 0, "attack")])
