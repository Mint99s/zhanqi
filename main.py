# -*- coding: utf-8 -*-
"""战棋游戏主程序"""

import pygame
import sys
import os

# 初始化pygame
pygame.init()

# 设置编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GRID_SIZE,
    WHITE, BLACK, RED, BLUE, GREEN, YELLOW, GRAY,
    STATE_MENU, STATE_PLAYING, STATE_PLAYER_TURN, STATE_ENEMY_TURN,
    STATE_VICTORY, STATE_DEFEAT, LEVELS
)
from units import Unit, get_unit_skills
from game_map import GameMap
from battle import BattleSystem, EnemyAI, Animation, EffectManager
from ui_manager import UIManager


class TacticalRPG:
    """战棋游戏主类"""
    
    def __init__(self):
        # 设置窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("战棋游戏 - Tactical RPG")
        
        # 时钟
        self.clock = pygame.time.Clock()
        self.fps = 60
        
        # 游戏状态
        self.game_state = STATE_MENU
        self.current_level = 0
        self.unlocked_levels = 0
        self.turn_count = 1
        
        # 游戏组件
        self.game_map = GameMap()
        self.ui_manager = UIManager(self.screen)
        self.enemy_ai = EnemyAI(self.game_map)
        self.animation = Animation()
        self.effect_manager = EffectManager()
        
        # 单位列表
        self.player_units = []
        self.enemy_units = []
        self.all_units = []
        
        # 选中的单位
        self.selected_unit = None
        self.action_mode = None  # None, "move", "attack"
        
        # 战斗日志
        self.battle_log = []
        
        # 敌人回合处理
        self.enemy_action_timer = 0
        self.enemy_action_delay = 600  # 600ms per action
    
    def load_level(self, level_index):
        """加载关卡"""
        if level_index >= len(LEVELS):
            return False
        
        level_data = LEVELS[level_index]
        self.current_level = level_index
        
        # 重置地图
        self.game_map = GameMap()
        self.enemy_ai = EnemyAI(self.game_map)
        
        # 清空单位
        self.player_units = []
        self.enemy_units = []
        
        # 创建玩家单位
        for unit_data in level_data["player_units"]:
            unit = Unit(
                unit_type=unit_data["type"],
                x=unit_data["x"],
                y=unit_data["y"],
                is_player=True
            )
            self.player_units.append(unit)
        
        # 创建敌人单位
        for unit_data in level_data["enemy_units"]:
            unit = Unit(
                unit_type=unit_data["type"],
                x=unit_data["x"],
                y=unit_data["y"],
                is_player=False
            )
            self.enemy_units.append(unit)
        
        # 合并所有单位
        self.all_units = self.player_units + self.enemy_units
        
        # 重置回合
        self.turn_count = 1
        self.reset_player_turn()
        
        # 清空战斗日志
        self.battle_log = []
        self.add_log(f"关卡开始: {level_data['name']}", YELLOW)
        
        # 显示回合提示
        self.ui_manager.show_turn_indicator("玩家回合", 1000)
        
        return True
    
    def reset_player_turn(self):
        """重置玩家回合"""
        for unit in self.player_units:
            unit.reset_turn()
        
        self.selected_unit = None
        self.action_mode = None
        self.game_map.clear_highlights()
        self.game_state = STATE_PLAYER_TURN
    
    def reset_enemy_turn(self):
        """重置敌人回合"""
        for unit in self.enemy_units:
            unit.reset_turn()
        
        # 让AI规划动作
        self.enemy_ai.execute_turn(self.enemy_units, self.player_units, self.all_units)
        self.enemy_action_timer = pygame.time.get_ticks()
        
        self.ui_manager.show_turn_indicator("敌人回合", 1000)
        self.game_state = STATE_ENEMY_TURN
    
    def add_log(self, text, color=WHITE):
        """添加战斗日志"""
        self.battle_log.append({"text": text, "color": color})
    
    def select_unit(self, unit):
        """选择单位"""
        if not unit.is_alive:
            return
        
        self.selected_unit = unit
        self.game_map.clear_highlights()
        self.game_map.selected_cell = (unit.x, unit.y)
        
        # 计算移动和攻击范围
        all_units = self.player_units + self.enemy_units
        
        if unit.can_move():
            move_range = self.game_map.calculate_move_range(unit.x, unit.y, unit.move, all_units)
            self.action_mode = "move"
        
        # 即使不能移动，也显示攻击范围
        if unit.can_attack():
            attack_range = self.game_map.calculate_attack_range(
                unit.x, unit.y, unit.range, all_units, unit.is_player
            )
            
            # 如果已经计算了移动范围，也计算从移动范围的每个位置可以攻击的目标
            if unit.can_move():
                expanded_attack = set()
                for mx, my in self.game_map.move_range:
                    targets = self.game_map.get_all_attack_targets(
                        mx, my, unit.range, all_units, unit.is_player
                    )
                    for target in targets:
                        expanded_attack.add((target.x, target.y))
                
                # 合并攻击范围
                self.game_map.attack_range = self.game_map.attack_range.union(expanded_attack)
    
    def handle_click(self, pos):
        """处理鼠标点击"""
        # 先检查UI按钮
        action, data = self.ui_manager.handle_click(pos)
        
        if action:
            self.handle_ui_action(action, data)
            return
        
        # 根据游戏状态处理不同点击
        if self.game_state == STATE_PLAYER_TURN:
            self.handle_game_click(pos)
    
    def handle_ui_action(self, action, data):
        """处理UI动作"""
        if self.game_state == STATE_MENU:
            if action == "level":
                if data <= self.unlocked_levels:
                    self.load_level(data)
                    self.game_state = STATE_PLAYING
            elif action == "exit":
                pygame.quit()
                sys.exit()
        
        elif self.game_state == STATE_PLAYING:
            # 这是关卡选择界面
            if action == "select_level":
                if data <= self.unlocked_levels:
                    self.load_level(data)
                    self.game_state = STATE_PLAYING
            elif action == "back":
                self.game_state = STATE_MENU
        
        elif self.game_state == STATE_PLAYER_TURN:
            if action == "end_turn":
                # 结束玩家回合，开始敌人回合
                self.selected_unit = None
                self.game_map.clear_highlights()
                self.reset_enemy_turn()
        
        elif self.game_state == STATE_VICTORY:
            if action == "next_level":
                next_level = self.current_level + 1
                if next_level < len(LEVELS):
                    self.unlocked_levels = max(self.unlocked_levels, next_level)
                    self.load_level(next_level)
                    self.game_state = STATE_PLAYING
                else:
                    # 所有关卡完成
                    self.game_state = STATE_MENU
            elif action == "menu":
                self.game_state = STATE_MENU
        
        elif self.game_state == STATE_DEFEAT:
            if action == "retry":
                self.load_level(self.current_level)
                self.game_state = STATE_PLAYING
            elif action == "menu":
                self.game_state = STATE_MENU
    
    def handle_game_click(self, pos):
        """处理游戏内点击"""
        grid_pos = self.game_map.get_cell_at_pixel(pos[0], pos[1] - 60)  # 减去顶部信息栏
        
        if not grid_pos:
            return
        
        gx, gy = grid_pos
        all_units = self.player_units + self.enemy_units
        
        # 检查点击的是否是单位
        clicked_unit = None
        for unit in all_units:
            if unit.is_alive and unit.x == gx and unit.y == gy:
                clicked_unit = unit
                break
        
        if self.selected_unit:
            # 已经选中了一个单位
            
            if clicked_unit:
                # 点击了另一个单位
                if clicked_unit.is_player:
                    # 点击了友方单位，切换选中
                    if clicked_unit == self.selected_unit:
                        # 点击自己，取消选中
                        self.selected_unit = None
                        self.game_map.clear_highlights()
                    else:
                        # 点击其他友方
                        self.select_unit(clicked_unit)
                else:
                    # 点击了敌方单位，尝试攻击
                    if self.selected_unit.can_attack():
                        # 检查是否在攻击范围内
                        # 分两种情况：直接攻击，或者需要先移动再攻击
                        dist = BattleSystem.calculate_distance(
                            self.selected_unit.x, self.selected_unit.y,
                            clicked_unit.x, clicked_unit.y
                        )
                        
                        if dist <= self.selected_unit.range:
                            # 在攻击范围内，直接攻击
                            self.execute_attack(self.selected_unit, clicked_unit)
                        else:
                            # 检查是否可以通过移动到达攻击范围
                            if self.selected_unit.can_move():
                                # 寻找可以攻击到目标的移动位置
                                best_move = None
                                min_move_cost = float('inf')
                                
                                for mx, my in self.game_map.move_range:
                                    move_dist = BattleSystem.calculate_distance(mx, my, clicked_unit.x, clicked_unit.y)
                                    if move_dist <= self.selected_unit.range:
                                        # 可以攻击到
                                        cost = abs(mx - self.selected_unit.x) + abs(my - self.selected_unit.y)
                                        if cost < min_move_cost:
                                            min_move_cost = cost
                                            best_move = (mx, my)
                                
                                if best_move:
                                    # 先移动再攻击
                                    self.execute_move(self.selected_unit, best_move[0], best_move[1])
                                    self.execute_attack(self.selected_unit, clicked_unit)
                                else:
                                    self.ui_manager.show_message("无法攻击到目标")
                            else:
                                self.ui_manager.show_message("目标不在攻击范围内")
            
            else:
                # 点击了空地，尝试移动
                if self.selected_unit.can_move() and (gx, gy) in self.game_map.move_range:
                    self.execute_move(self.selected_unit, gx, gy)
        
        else:
            # 没有选中单位，尝试选择
            if clicked_unit and clicked_unit.is_player:
                self.select_unit(clicked_unit)
    
    def execute_move(self, unit, new_x, new_y):
        """执行移动"""
        old_x, old_y = unit.x, unit.y
        unit.x = new_x
        unit.y = new_y
        unit.has_moved = True
        
        # 添加日志
        self.add_log(f"{unit.name} 移动到 ({new_x}, {new_y})", GREEN)
        
        # 更新移动和攻击范围
        self.game_map.clear_highlights()
        all_units = self.player_units + self.enemy_units
        
        if unit.can_attack():
            self.game_map.calculate_attack_range(
                unit.x, unit.y, unit.range, all_units, unit.is_player
            )
        
        # 重新选中单位
        self.game_map.selected_cell = (unit.x, unit.y)
    
    def execute_attack(self, attacker, defender):
        """执行攻击"""
        # 计算伤害
        terrain_type = self.game_map.get_terrain(defender.x, defender.y)
        result = BattleSystem.execute_attack(attacker, defender, terrain_type)
        
        attacker.has_attacked = True
        
        # 添加特效
        self.effect_manager.add_effect(defender.x, defender.y, "attack")
        
        # 添加日志
        if result["defender_alive"]:
            self.add_log(f"{attacker.name} 攻击 {defender.name}，造成 {result['damage']} 点伤害", RED)
        else:
            self.add_log(f"{attacker.name} 击败了 {defender.name}！", YELLOW)
        
        # 清除选中
        self.selected_unit = None
        self.game_map.clear_highlights()
        
        # 检查胜负
        self.check_victory_defeat()
    
    def execute_enemy_action(self, action):
        """执行敌人动作"""
        action_type, enemy, target = action
        
        if action_type == "move":
            # 移动
            new_x, new_y = target
            enemy.x = new_x
            enemy.y = new_y
            enemy.has_moved = True
            self.add_log(f"{enemy.name} 移动到 ({new_x}, {new_y})", RED)
        
        elif action_type == "attack":
            # 攻击
            terrain_type = self.game_map.get_terrain(target.x, target.y)
            result = BattleSystem.execute_attack(enemy, target, terrain_type)
            enemy.has_attacked = True
            
            self.effect_manager.add_effect(target.x, target.y, "attack")
            
            if result["defender_alive"]:
                self.add_log(f"{enemy.name} 攻击 {target.name}，造成 {result['damage']} 点伤害", RED)
            else:
                self.add_log(f"{enemy.name} 击败了 {target.name}！", YELLOW)
            
            # 检查胜负
            self.check_victory_defeat()
    
    def check_victory_defeat(self):
        """检查胜负条件"""
        # 检查玩家是否胜利（所有敌人死亡）
        player_win = all(not unit.is_alive for unit in self.enemy_units)
        
        # 检查玩家是否失败（所有友方死亡）
        player_lose = all(not unit.is_alive for unit in self.player_units)
        
        if player_win:
            self.game_state = STATE_VICTORY
            self.unlocked_levels = max(self.unlocked_levels, self.current_level + 1)
            self.add_log("胜利！所有敌人已被消灭！", YELLOW)
        elif player_lose:
            self.game_state = STATE_DEFEAT
            self.add_log("战败...所有友方已阵亡", RED)
    
    def update(self):
        """更新游戏状态"""
        self.ui_manager.update()
        self.effect_manager.update()
        
        # 敌人回合处理
        if self.game_state == STATE_ENEMY_TURN:
            if self.enemy_ai.has_more_actions():
                current_time = pygame.time.get_ticks()
                if current_time - self.enemy_action_timer >= self.enemy_action_delay:
                    action = self.enemy_ai.get_next_action_from_queue()
                    if action:
                        self.execute_enemy_action(action)
                        self.enemy_action_timer = current_time
            else:
                # 敌人回合结束
                self.turn_count += 1
                self.reset_player_turn()
    
    def draw(self):
        """绘制游戏"""
        self.screen.fill(BLACK)
        
        if self.game_state == STATE_MENU:
            self.ui_manager.draw_main_menu()
        
        elif self.game_state == STATE_PLAYING:
            # 这是关卡选择界面
            self.ui_manager.draw_level_select(self.unlocked_levels)
        
        elif self.game_state in [STATE_PLAYER_TURN, STATE_ENEMY_TURN]:
            # 游戏画面偏移（顶部信息栏）
            offset_y = 60
            
            # 绘制地图（带偏移）
            temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - offset_y))
            temp_surface.fill(BLACK)
            
            # 绘制地图
            self.game_map.draw(temp_surface)
            
            # 绘制单位
            for unit in self.all_units:
                unit.draw(temp_surface)
            
            # 绘制选中高亮
            if self.selected_unit:
                pixel_x = self.selected_unit.x * GRID_SIZE
                pixel_y = self.selected_unit.y * GRID_SIZE
                pygame.draw.rect(temp_surface, YELLOW, 
                               (pixel_x, pixel_y, GRID_SIZE, GRID_SIZE), 3)
            
            # 绘制特效
            self.effect_manager.draw(temp_surface)
            
            # 将游戏画面绘制到主屏幕（带偏移）
            self.screen.blit(temp_surface, (0, offset_y))
            
            # 绘制UI
            self.ui_manager.draw_game_ui(
                self.game_state, self.current_level, 
                self.turn_count, self.player_units, self.enemy_units
            )
            
            # 绘制选中单位信息
            self.ui_manager.draw_unit_info(self.selected_unit)
            
            # 绘制战斗日志
            self.ui_manager.draw_battle_log(self.battle_log)
            
            # 绘制消息
            self.ui_manager.draw_message()
            
            # 绘制回合提示
            self.ui_manager.draw_turn_indicator()
        
        elif self.game_state == STATE_VICTORY:
            self.ui_manager.draw_victory_screen(self.current_level)
        
        elif self.game_state == STATE_DEFEAT:
            self.ui_manager.draw_defeat_screen()
        
        # 更新显示
        pygame.display.flip()
    
    def run(self):
        """游戏主循环"""
        running = True
        
        while running:
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # 左键
                        self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.game_state in [STATE_PLAYER_TURN, STATE_ENEMY_TURN]:
                            self.game_state = STATE_MENU
                        elif self.game_state == STATE_PLAYING:
                            self.game_state = STATE_MENU
            
            # 更新
            self.update()
            
            # 绘制
            self.draw()
            
            # 控制帧率
            self.clock.tick(self.fps)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = TacticalRPG()
    game.run()
