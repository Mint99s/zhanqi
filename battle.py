# -*- coding: utf-8 -*-
"""战斗系统和AI类"""

import pygame
import os
import random
from config import GRID_SIZE


class BattleSystem:
    """战斗系统"""
    
    @staticmethod
    def calculate_damage(attacker, defender, terrain_type=0, skill_bonus=0):
        """计算伤害"""
        # 基础攻击
        base_atk = attacker.atk + skill_bonus
        
        # 防御（含地形加成）
        terrain_def = defender.get_defense_with_terrain(terrain_type)
        
        # 伤害公式：攻击 - 防御/2，最小为1
        damage = max(1, base_atk - (terrain_def // 2))
        
        # 随机浮动（-10% ~ +10%）
        variance = random.uniform(0.9, 1.1)
        damage = int(damage * variance)
        
        return damage
    
    @staticmethod
    def execute_attack(attacker, defender, terrain_type=0, skill_bonus=0):
        """执行攻击"""
        damage = BattleSystem.calculate_damage(attacker, defender, terrain_type, skill_bonus)
        defender.take_damage(damage)
        
        return {
            "damage": damage,
            "attacker": attacker,
            "defender": defender,
            "defender_alive": defender.is_alive
        }
    
    @staticmethod
    def check_hit(attacker, defender):
        """检查命中（简化版，总是命中）"""
        return True
    
    @staticmethod
    def calculate_distance(x1, y1, x2, y2):
        """计算曼哈顿距离"""
        return abs(x1 - x2) + abs(y1 - y2)


class EnemyAI:
    """敌人AI"""
    
    def __init__(self, game_map):
        self.game_map = game_map
        self.current_action = None
        self.action_queue = []
    
    def find_best_move(self, enemy, player_units, all_units):
        """找到最佳移动位置"""
        if not enemy.can_move():
            return None
        
        # 找到最近的玩家单位
        nearest_player = None
        min_distance = float('inf')
        
        for player in player_units:
            if player.is_alive:
                dist = BattleSystem.calculate_distance(enemy.x, enemy.y, player.x, player.y)
                if dist < min_distance:
                    min_distance = dist
                    nearest_player = player
        
        if not nearest_player:
            return None
        
        # 如果已经在攻击范围内，不需要移动
        if min_distance <= enemy.range:
            return None
        
        # 计算移动范围
        move_range = self.game_map.calculate_move_range(enemy.x, enemy.y, enemy.move, all_units)
        
        if not move_range:
            return None
        
        # 找到最接近目标的移动位置
        best_pos = None
        best_distance = float('inf')
        
        for x, y in move_range:
            dist = BattleSystem.calculate_distance(x, y, nearest_player.x, nearest_player.y)
            if dist < best_distance:
                best_distance = dist
                best_pos = (x, y)
        
        return best_pos
    
    def find_best_target(self, enemy, player_units):
        """找到最佳攻击目标"""
        if not enemy.can_attack():
            return None
        
        # 找到攻击范围内的所有玩家单位
        targets = []
        for player in player_units:
            if player.is_alive:
                dist = BattleSystem.calculate_distance(enemy.x, enemy.y, player.x, player.y)
                if dist <= enemy.range:
                    targets.append(player)
        
        if not targets:
            return None
        
        # 优先攻击血量最低的
        targets.sort(key=lambda u: u.hp)
        return targets[0]
    
    def get_next_action(self, enemy, player_units, all_units):
        """获取下一个动作"""
        actions = []
        
        # 先尝试移动
        move_pos = self.find_best_move(enemy, player_units, all_units)
        if move_pos:
            actions.append(("move", enemy, move_pos))
        
        # 再尝试攻击（移动后需要重新计算攻击目标）
        def check_attack_after_move():
            temp_x, temp_y = enemy.x, enemy.y
            if move_pos:
                enemy.x, enemy.y = move_pos
            
            target = self.find_best_target(enemy, player_units)
            
            if move_pos:
                enemy.x, enemy.y = temp_x, temp_y
            
            return target
        
        attack_target = check_attack_after_move()
        if attack_target:
            actions.append(("attack", enemy, attack_target))
        
        return actions
    
    def execute_turn(self, enemies, player_units, all_units):
        """执行敌人回合"""
        self.action_queue = []
        
        # 为每个敌人规划动作
        for enemy in enemies:
            if enemy.is_alive:
                enemy.reset_turn()
                actions = self.get_next_action(enemy, player_units, all_units)
                self.action_queue.extend(actions)
        
        return self.action_queue
    
    def has_more_actions(self):
        """检查是否还有待执行的动作"""
        return len(self.action_queue) > 0
    
    def get_next_action_from_queue(self):
        """从队列中获取下一个动作"""
        if self.action_queue:
            return self.action_queue.pop(0)
        return None


class Animation:
    """动画类"""
    
    def __init__(self):
        self.active = False
        self.animation_type = None
        self.start_time = 0
        self.duration = 0
        self.data = {}
    
    def start_attack_animation(self, attacker, defender, damage):
        """开始攻击动画"""
        self.active = True
        self.animation_type = "attack"
        self.start_time = pygame.time.get_ticks()
        self.duration = 500  # 500ms
        self.data = {
            "attacker": attacker,
            "defender": defender,
            "damage": damage
        }
    
    def start_move_animation(self, unit, start_pos, end_pos):
        """开始移动动画"""
        self.active = True
        self.animation_type = "move"
        self.start_time = pygame.time.get_ticks()
        self.duration = 300  # 300ms
        self.data = {
            "unit": unit,
            "start_x": start_pos[0],
            "start_y": start_pos[1],
            "end_x": end_pos[0],
            "end_y": end_pos[1]
        }
    
    def start_damage_number(self, x, y, damage, is_heal=False):
        """开始伤害数字动画"""
        self.active = True
        self.animation_type = "damage"
        self.start_time = pygame.time.get_ticks()
        self.duration = 800  # 800ms
        self.data = {
            "x": x,
            "y": y,
            "damage": damage,
            "is_heal": is_heal
        }
    
    def update(self):
        """更新动画状态"""
        if self.active:
            current_time = pygame.time.get_ticks()
            if current_time - self.start_time >= self.duration:
                self.active = False
                return True
        return False
    
    def get_progress(self):
        """获取动画进度（0.0 ~ 1.0）"""
        if not self.active:
            return 1.0
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        return min(1.0, elapsed / self.duration)


class EffectManager:
    """特效管理器"""
    
    def __init__(self):
        self.effects = []
        self.effect_images = self.load_effect_images()
    
    def load_effect_images(self):
        """加载特效图像"""
        effects = {}
        effect_names = ["attack", "magic", "heal"]
        
        for name in effect_names:
            path = os.path.join("assets", "effects", f"{name}.png")
            if os.path.exists(path):
                effects[name] = pygame.image.load(path).convert_alpha()
        
        return effects
    
    def add_effect(self, x, y, effect_type, duration=500):
        """添加特效"""
        self.effects.append({
            "x": x,
            "y": y,
            "type": effect_type,
            "start_time": pygame.time.get_ticks(),
            "duration": duration
        })
    
    def update(self):
        """更新特效"""
        current_time = pygame.time.get_ticks()
        self.effects = [
            effect for effect in self.effects
            if current_time - effect["start_time"] < effect["duration"]
        ]
    
    def draw(self, surface):
        """绘制特效"""
        current_time = pygame.time.get_ticks()
        
        for effect in self.effects:
            elapsed = current_time - effect["start_time"]
            progress = elapsed / effect["duration"]
            
            # 计算位置和透明度
            pixel_x = effect["x"] * GRID_SIZE
            pixel_y = effect["y"] * GRID_SIZE
            
            # 简单的缩放和淡出效果
            scale = 1.0 + 0.2 * progress
            alpha = 255 * (1 - progress)
            
            if effect["type"] in self.effect_images:
                img = self.effect_images[effect["type"]]
                # 缩放
                new_size = (int(img.get_width() * scale), int(img.get_height() * scale))
                scaled_img = pygame.transform.scale(img, new_size)
                scaled_img.set_alpha(int(alpha))
                
                # 居中绘制
                offset_x = (GRID_SIZE - scaled_img.get_width()) // 2
                offset_y = (GRID_SIZE - scaled_img.get_height()) // 2
                
                surface.blit(scaled_img, (pixel_x + offset_x, pixel_y + offset_y))
