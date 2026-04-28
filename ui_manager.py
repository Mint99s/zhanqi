# -*- coding: utf-8 -*-
"""UI管理器 - 处理界面元素、菜单、信息面板等"""

import pygame
import os
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GRID_SIZE,
    WHITE, BLACK, RED, BLUE, GREEN, YELLOW, GRAY, DARK_GRAY,
    STATE_MENU, STATE_PLAYING, STATE_PLAYER_TURN, STATE_ENEMY_TURN,
    STATE_VICTORY, STATE_DEFEAT, LEVELS
)


class UIManager:
    """UI管理器"""
    
    def __init__(self, screen):
        self.screen = screen
        self.fonts = self.load_fonts()
        self.ui_images = self.load_ui_images()
        
        # UI状态
        self.selected_unit = None
        self.message_text = ""
        self.message_timer = 0
        self._showing_turn_indicator = False
        self.turn_indicator_text = ""
        self.turn_indicator_timer = 0
        
        # 按钮
        self.buttons = []
    
    def load_fonts(self):
        """加载字体"""
        fonts = {}
        
        # 尝试加载系统字体
        font_sizes = [16, 20, 24, 32, 48]
        
        for size in font_sizes:
            try:
                # 先尝试微软雅黑（Windows常用）
                fonts[size] = pygame.font.SysFont("microsoftyahei", size)
            except:
                try:
                    # 尝试SimHei（黑体）
                    fonts[size] = pygame.font.SysFont("simhei", size)
                except:
                    # 最后使用默认字体
                    fonts[size] = pygame.font.Font(None, size)
        
        return fonts
    
    def load_ui_images(self):
        """加载UI图像"""
        images = {}
        ui_path = os.path.join("assets", "ui")
        
        ui_files = ["hp_bar_bg", "hp_bar_green", "hp_bar_red", 
                    "selected", "move_range", "attack_range"]
        
        for filename in ui_files:
            filepath = os.path.join(ui_path, f"{filename}.png")
            if os.path.exists(filepath):
                images[filename] = pygame.image.load(filepath).convert_alpha()
        
        return images
    
    def show_message(self, text, duration=2000):
        """显示消息"""
        self.message_text = text
        self.message_timer = pygame.time.get_ticks() + duration
    
    def show_turn_indicator(self, text, duration=1500):
        """显示回合提示"""
        self.turn_indicator_text = text
        self._showing_turn_indicator = True
        self.turn_indicator_timer = pygame.time.get_ticks() + duration
    
    def update(self):
        """更新UI状态"""
        current_time = pygame.time.get_ticks()
        
        # 检查消息计时器
        if self.message_timer > 0 and current_time > self.message_timer:
            self.message_text = ""
            self.message_timer = 0
        
        # 检查回合提示计时器
        if self.turn_indicator_timer > 0 and current_time > self.turn_indicator_timer:
            self._showing_turn_indicator = False
            self.turn_indicator_timer = 0
    
    def draw_text(self, text, x, y, size=20, color=WHITE, center=False):
        """绘制文本"""
        if size not in self.fonts:
            size = 20
        
        text_surface = self.fonts[size].render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        
        self.screen.blit(text_surface, text_rect)
        return text_rect
    
    def draw_button(self, text, x, y, width, height, color, hover_color, callback=None):
        """绘制按钮"""
        mouse_pos = pygame.mouse.get_pos()
        button_rect = pygame.Rect(x, y, width, height)
        
        # 检查是否悬停
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, hover_color, button_rect)
        else:
            pygame.draw.rect(self.screen, color, button_rect)
        
        # 边框
        pygame.draw.rect(self.screen, WHITE, button_rect, 2)
        
        # 文本
        self.draw_text(text, x + width // 2, y + height // 2, 24, WHITE, center=True)
        
        return button_rect
    
    def draw_main_menu(self):
        """绘制主菜单"""
        # 背景
        self.screen.fill((30, 30, 60))
        
        # 标题
        self.draw_text("战棋游戏", SCREEN_WIDTH // 2, 120, 56, YELLOW, center=True)
        self.draw_text("Tactical RPG", SCREEN_WIDTH // 2, 190, 28, GRAY, center=True)
        
        # 装饰线
        pygame.draw.line(self.screen, YELLOW, 
                        (SCREEN_WIDTH // 2 - 150, 230), 
                        (SCREEN_WIDTH // 2 + 150, 230), 3)
        
        # 菜单按钮
        buttons = []
        
        # 开始游戏按钮
        start_rect = self.draw_button(
            "开始游戏",
            SCREEN_WIDTH // 2 - 150, 280,
            300, 60,
            (50, 100, 50), (80, 150, 80)
        )
        buttons.append(("start_game", None, start_rect))
        
        # 退出按钮
        exit_rect = self.draw_button(
            "退出游戏",
            SCREEN_WIDTH // 2 - 150, 370,
            300, 60,
            (120, 50, 50), (180, 80, 80)
        )
        buttons.append(("exit", None, exit_rect))
        
        # 版本信息
        self.draw_text("版本 1.0", SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40, 14, GRAY, center=True)
        
        self.buttons = buttons
    
    def draw_level_select(self, unlocked_levels):
        """绘制关卡选择"""
        self.screen.fill((30, 30, 60))
        
        self.draw_text("选择关卡", SCREEN_WIDTH // 2, 80, 36, YELLOW, center=True)
        
        buttons = []
        
        for i, level in enumerate(LEVELS):
            unlocked = i <= unlocked_levels
            
            if unlocked:
                color = (50, 80, 120)
                hover_color = (80, 120, 180)
                text_color = WHITE
            else:
                color = (60, 60, 60)
                hover_color = (60, 60, 60)
                text_color = GRAY
            
            btn_y = 160 + i * 90
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, btn_y, 400, 70)
            
            if btn_rect.collidepoint(pygame.mouse.get_pos()) and unlocked:
                pygame.draw.rect(self.screen, hover_color, btn_rect)
            else:
                pygame.draw.rect(self.screen, color, btn_rect)
            
            pygame.draw.rect(self.screen, WHITE, btn_rect, 2)
            
            # 关卡名称
            self.draw_text(level["name"], SCREEN_WIDTH // 2, btn_y + 20, 24, text_color, center=True)
            # 关卡描述
            self.draw_text(level["description"], SCREEN_WIDTH // 2, btn_y + 45, 16, GRAY, center=True)
            
            if not unlocked:
                self.draw_text("(未解锁)", SCREEN_WIDTH // 2, btn_y + 20, 24, (100, 100, 100), center=True)
            
            buttons.append(("select_level", i, btn_rect, unlocked))
        
        # 返回按钮
        back_rect = self.draw_button(
            "返回主菜单",
            SCREEN_WIDTH // 2 - 100, 500,
            200, 50,
            (80, 50, 50), (120, 80, 80)
        )
        buttons.append(("back", None, back_rect, True))
        
        self.buttons = buttons
    
    def draw_game_ui(self, game_state, current_level, turn_count, player_units, enemy_units):
        """绘制游戏界面UI"""
        # 顶部信息栏
        info_bar_height = 60
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, SCREEN_WIDTH, info_bar_height))
        
        # 关卡信息
        if current_level < len(LEVELS):
            level_name = LEVELS[current_level]["name"]
        else:
            level_name = f"关卡 {current_level + 1}"
        
        self.draw_text(level_name, 20, 10, 20, WHITE)
        
        # 回合信息
        turn_text = f"回合: {turn_count}"
        self.draw_text(turn_text, 20, 35, 16, GRAY)
        
        # 当前状态
        if game_state == STATE_PLAYER_TURN:
            state_text = "玩家回合"
            state_color = GREEN
        elif game_state == STATE_ENEMY_TURN:
            state_text = "敌人回合"
            state_color = RED
        else:
            state_text = "游戏中"
            state_color = WHITE
        
        self.draw_text(state_text, SCREEN_WIDTH // 2, 15, 28, state_color, center=True)
        
        # 剩余单位数量
        player_alive = sum(1 for u in player_units if u.is_alive)
        enemy_alive = sum(1 for u in enemy_units if u.is_alive)
        
        self.draw_text(f"友军: {player_alive}", SCREEN_WIDTH - 150, 10, 18, BLUE)
        self.draw_text(f"敌人: {enemy_alive}", SCREEN_WIDTH - 150, 35, 18, RED)
        
        # 结束回合按钮
        end_turn_rect = pygame.Rect(SCREEN_WIDTH - 120, SCREEN_HEIGHT - 80, 100, 50)
        if end_turn_rect.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(self.screen, (80, 120, 180), end_turn_rect)
        else:
            pygame.draw.rect(self.screen, (50, 80, 120), end_turn_rect)
        pygame.draw.rect(self.screen, WHITE, end_turn_rect, 2)
        self.draw_text("结束回合", end_turn_rect.centerx, end_turn_rect.centery, 18, WHITE, center=True)
        
        self.buttons = [("end_turn", None, end_turn_rect)]
    
    def draw_unit_info(self, unit):
        """绘制单位信息面板"""
        if not unit:
            return
        
        panel_width = 200
        panel_height = 180
        panel_x = 10
        panel_y = SCREEN_HEIGHT - panel_height - 10
        
        # 背景
        pygame.draw.rect(self.screen, DARK_GRAY, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, WHITE, (panel_x, panel_y, panel_width, panel_height), 2)
        
        # 单位名称
        name_color = BLUE if unit.is_player else RED
        self.draw_text(unit.name, panel_x + 10, panel_y + 10, 22, name_color)
        
        # 状态
        if not unit.can_move() and not unit.can_attack():
            self.draw_text("(已行动)", panel_x + 100, panel_y + 15, 14, GRAY)
        
        # 血量条
        hp_bar_width = panel_width - 40
        hp_bar_height = 20
        hp_bar_x = panel_x + 20
        hp_bar_y = panel_y + 45
        
        # 背景
        pygame.draw.rect(self.screen, (60, 60, 60), (hp_bar_x, hp_bar_y, hp_bar_width, hp_bar_height))
        
        # 血条
        hp_ratio = unit.hp / unit.max_hp
        fill_width = int(hp_bar_width * hp_ratio)
        
        if hp_ratio > 0.5:
            hp_color = (0, 200, 0)
        elif hp_ratio > 0.25:
            hp_color = (200, 200, 0)
        else:
            hp_color = (200, 0, 0)
        
        pygame.draw.rect(self.screen, hp_color, (hp_bar_x, hp_bar_y, fill_width, hp_bar_height))
        pygame.draw.rect(self.screen, WHITE, (hp_bar_x, hp_bar_y, hp_bar_width, hp_bar_height), 1)
        
        # 血量文字
        hp_text = f"HP: {unit.hp} / {unit.max_hp}"
        self.draw_text(hp_text, hp_bar_x + hp_bar_width // 2, hp_bar_y + 10, 14, WHITE, center=True)
        
        # 属性
        attr_y = panel_y + 80
        attributes = [
            (f"攻击: {unit.atk}", YELLOW),
            (f"防御: {unit.defense}", (100, 150, 255)),
            (f"移动: {unit.move}", GREEN),
            (f"射程: {unit.range}", (255, 150, 50))
        ]
        
        for i, (text, color) in enumerate(attributes):
            col = i % 2
            row = i // 2
            attr_x = panel_x + 20 + col * 90
            attr_row_y = attr_y + row * 30
            self.draw_text(text, attr_x, attr_row_y, 16, color)
        
        # 操作提示
        if unit.is_player:
            if unit.can_move() and unit.can_attack():
                hint = "点击地图移动 | 点击敌人攻击"
            elif unit.can_move():
                hint = "点击地图移动"
            elif unit.can_attack():
                hint = "点击敌人攻击"
            else:
                hint = "已完成本回合行动"
            
            self.draw_text(hint, panel_x + panel_width // 2, panel_y + 155, 12, GRAY, center=True)
    
    def draw_message(self):
        """绘制消息"""
        if self.message_text:
            msg_width = 300
            msg_height = 50
            msg_x = SCREEN_WIDTH // 2 - msg_width // 2
            msg_y = SCREEN_HEIGHT // 2 - msg_height // 2
            
            # 背景
            s = pygame.Surface((msg_width, msg_height), pygame.SRCALPHA)
            s.fill((0, 0, 0, 200))
            self.screen.blit(s, (msg_x, msg_y))
            pygame.draw.rect(self.screen, WHITE, (msg_x, msg_y, msg_width, msg_height), 2)
            
            # 文字
            self.draw_text(self.message_text, msg_x + msg_width // 2, msg_y + msg_height // 2, 20, WHITE, center=True)
    
    def draw_turn_indicator(self):
        """绘制回合提示"""
        if self._showing_turn_indicator:
            indicator_width = 400
            indicator_height = 80
            indicator_x = SCREEN_WIDTH // 2 - indicator_width // 2
            indicator_y = SCREEN_HEIGHT // 2 - indicator_height // 2 - 50
            
            # 背景
            s = pygame.Surface((indicator_width, indicator_height), pygame.SRCALPHA)
            s.fill((0, 0, 0, 220))
            self.screen.blit(s, (indicator_x, indicator_y))
            pygame.draw.rect(self.screen, YELLOW, (indicator_x, indicator_y, indicator_width, indicator_height), 3)
            
            # 文字
            self.draw_text(self.turn_indicator_text, 
                          indicator_x + indicator_width // 2, 
                          indicator_y + indicator_height // 2, 
                          36, YELLOW, center=True)
    
    def draw_victory_screen(self, level_index):
        """绘制胜利界面"""
        self.screen.fill((20, 60, 20))
        
        self.draw_text("胜利！", SCREEN_WIDTH // 2, 150, 64, GREEN, center=True)
        self.draw_text("关卡已完成", SCREEN_WIDTH // 2, 230, 28, WHITE, center=True)
        
        if level_index + 1 < len(LEVELS):
            self.draw_text("解锁下一关卡", SCREEN_WIDTH // 2, 280, 20, YELLOW, center=True)
        
        # 按钮
        buttons = []
        
        next_rect = self.draw_button(
            "下一关",
            SCREEN_WIDTH // 2 - 150, 380,
            300, 60,
            (50, 100, 50), (80, 150, 80)
        )
        buttons.append(("next_level", None, next_rect))
        
        menu_rect = self.draw_button(
            "返回主菜单",
            SCREEN_WIDTH // 2 - 150, 470,
            300, 60,
            (50, 80, 120), (80, 120, 180)
        )
        buttons.append(("menu", None, menu_rect))
        
        self.buttons = buttons
    
    def draw_defeat_screen(self):
        """绘制失败界面"""
        self.screen.fill((60, 20, 20))
        
        self.draw_text("战败...", SCREEN_WIDTH // 2, 150, 64, RED, center=True)
        self.draw_text("所有单位已阵亡", SCREEN_WIDTH // 2, 230, 28, WHITE, center=True)
        
        # 按钮
        buttons = []
        
        retry_rect = self.draw_button(
            "重新挑战",
            SCREEN_WIDTH // 2 - 150, 380,
            300, 60,
            (120, 50, 50), (180, 80, 80)
        )
        buttons.append(("retry", None, retry_rect))
        
        menu_rect = self.draw_button(
            "返回主菜单",
            SCREEN_WIDTH // 2 - 150, 470,
            300, 60,
            (50, 80, 120), (80, 120, 180)
        )
        buttons.append(("menu", None, menu_rect))
        
        self.buttons = buttons
    
    def draw_battle_log(self, logs, max_logs=5):
        """绘制战斗日志"""
        if not logs:
            return
        
        log_width = 300
        log_height = 30 * max_logs + 20
        log_x = SCREEN_WIDTH - log_width - 10
        log_y = 80
        
        # 背景
        s = pygame.Surface((log_width, log_height), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))
        self.screen.blit(s, (log_x, log_y))
        pygame.draw.rect(self.screen, GRAY, (log_x, log_y, log_width, log_height), 1)
        
        # 标题
        self.draw_text("战斗日志", log_x + 10, log_y + 5, 14, YELLOW)
        
        # 日志内容
        for i, log in enumerate(logs[-max_logs:]):
            log_text = log["text"]
            log_color = log.get("color", WHITE)
            self.draw_text(log_text, log_x + 10, log_y + 30 + i * 25, 14, log_color)
    
    def handle_click(self, pos):
        """处理点击事件"""
        for button_data in self.buttons:
            if len(button_data) >= 3:
                action = button_data[0]
                data = button_data[1]
                rect = button_data[2]
                
                if len(button_data) >= 4:
                    unlocked = button_data[3]
                    if not unlocked:
                        continue
                
                if rect.collidepoint(pos):
                    return action, data
        
        return None, None
