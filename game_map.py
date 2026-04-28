# -*- coding: utf-8 -*-
"""地图类 - 网格地图和移动范围计算"""

import pygame
import os
from config import (
    GRID_SIZE, GRID_COLS, GRID_ROWS,
    TERRAIN_GRASS, TERRAIN_WATER, TERRAIN_MOUNTAIN, TERRAIN_FOREST, TERRAIN_ROAD,
    MOVE_COST
)


class GameMap:
    """游戏地图类"""
    
    def __init__(self):
        self.cols = GRID_COLS
        self.rows = GRID_ROWS
        self.grid_size = GRID_SIZE
        
        # 地形数据
        self.terrain_data = []
        self.generate_default_map()
        
        # 加载地形图像
        self.terrain_images = self.load_terrain_images()
        
        # 移动和攻击范围高亮
        self.move_range = set()
        self.attack_range = set()
        self.selected_cell = None
    
    def generate_default_map(self):
        """生成默认地图"""
        self.terrain_data = []
        for y in range(self.rows):
            row = []
            for x in range(self.cols):
                # 默认都是草地
                terrain = TERRAIN_GRASS
                
                # 添加一些地形变化
                if x >= 5 and x <= 7 and y >= 3 and y <= 6:
                    terrain = TERRAIN_FOREST
                elif x == 10 and y >= 2 and y <= 7:
                    terrain = TERRAIN_MOUNTAIN
                elif x >= 0 and x <= 3 and y == 5:
                    terrain = TERRAIN_WATER
                
                row.append(terrain)
            self.terrain_data.append(row)
    
    def set_map_data(self, map_data):
        """设置地图数据"""
        if map_data and len(map_data) == self.rows:
            self.terrain_data = map_data
    
    def load_terrain_images(self):
        """加载地形图像"""
        terrain_types = {
            TERRAIN_GRASS: "grass",
            TERRAIN_WATER: "water",
            TERRAIN_MOUNTAIN: "mountain",
            TERRAIN_FOREST: "forest",
            TERRAIN_ROAD: "road"
        }
        
        images = {}
        for terrain_id, terrain_name in terrain_types.items():
            image_path = os.path.join("assets", "terrain", f"{terrain_name}.png")
            if os.path.exists(image_path):
                images[terrain_id] = pygame.image.load(image_path).convert()
            else:
                # 创建默认颜色块
                default_colors = {
                    TERRAIN_GRASS: (34, 139, 34),
                    TERRAIN_WATER: (30, 144, 255),
                    TERRAIN_MOUNTAIN: (139, 137, 137),
                    TERRAIN_FOREST: (0, 100, 0),
                    TERRAIN_ROAD: (210, 180, 140)
                }
                surface = pygame.Surface((GRID_SIZE, GRID_SIZE))
                surface.fill(default_colors.get(terrain_id, (100, 100, 100)))
                images[terrain_id] = surface
        
        return images
    
    def get_terrain(self, x, y):
        """获取指定位置的地形"""
        if 0 <= x < self.cols and 0 <= y < self.rows:
            return self.terrain_data[y][x]
        return TERRAIN_GRASS
    
    def is_walkable(self, x, y):
        """检查位置是否可通行"""
        if 0 <= x < self.cols and 0 <= y < self.rows:
            terrain = self.terrain_data[y][x]
            return MOVE_COST[terrain] < 99
        return False
    
    def get_move_cost(self, x, y):
        """获取移动消耗"""
        if 0 <= x < self.cols and 0 <= y < self.rows:
            terrain = self.terrain_data[y][x]
            return MOVE_COST[terrain]
        return 99
    
    def calculate_move_range(self, start_x, start_y, move_points, units):
        """计算移动范围 - 使用BFS算法"""
        move_range = set()
        visited = {}
        
        # 初始位置
        queue = [(start_x, start_y, move_points)]
        visited[(start_x, start_y)] = move_points
        
        while queue:
            x, y, remaining = queue.pop(0)
            
            # 可以移动到的位置（不包括起始位置，除非是攻击范围）
            if (x, y) != (start_x, start_y):
                # 检查是否有其他单位占据
                occupied = False
                for unit in units:
                    if unit.is_alive and unit.x == x and unit.y == y:
                        occupied = True
                        break
                
                if not occupied:
                    move_range.add((x, y))
            
            # 如果还有移动点数，探索相邻格子
            if remaining > 0:
                directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
                
                for dx, dy in directions:
                    new_x = x + dx
                    new_y = y + dy
                    
                    # 检查边界和可通行性
                    if 0 <= new_x < self.cols and 0 <= new_y < self.rows:
                        cost = self.get_move_cost(new_x, new_y)
                        
                        if cost < 99:  # 可通行
                            new_remaining = remaining - cost
                            
                            # 如果这个位置还没被访问，或者可以用更少的移动点数到达
                            if (new_x, new_y) not in visited or new_remaining > visited[(new_x, new_y)]:
                                if new_remaining >= 0:
                                    visited[(new_x, new_y)] = new_remaining
                                    queue.append((new_x, new_y, new_remaining))
        
        self.move_range = move_range
        return move_range
    
    def calculate_attack_range(self, x, y, attack_range, units, is_player=True):
        """计算攻击范围"""
        attack_positions = set()
        
        # 检查以 (x, y) 为中心，范围内的所有位置
        for dy in range(-attack_range, attack_range + 1):
            for dx in range(-attack_range, attack_range + 1):
                # 曼哈顿距离
                if abs(dx) + abs(dy) <= attack_range and not (dx == 0 and dy == 0):
                    new_x = x + dx
                    new_y = y + dy
                    
                    if 0 <= new_x < self.cols and 0 <= new_y < self.rows:
                        # 检查是否有敌方单位
                        for unit in units:
                            if unit.is_alive and unit.x == new_x and unit.y == new_y:
                                if unit.is_player != is_player:
                                    attack_positions.add((new_x, new_y))
                                break
        
        self.attack_range = attack_positions
        return attack_positions
    
    def get_all_attack_targets(self, x, y, attack_range, units, is_player=True):
        """获取所有可攻击的目标"""
        targets = []
        
        for unit in units:
            if unit.is_alive and unit.is_player != is_player:
                distance = abs(unit.x - x) + abs(unit.y - y)
                if distance <= attack_range:
                    targets.append(unit)
        
        return targets
    
    def clear_highlights(self):
        """清除高亮显示"""
        self.move_range = set()
        self.attack_range = set()
        self.selected_cell = None
    
    def draw(self, surface):
        """绘制地图"""
        # 绘制地形
        for y in range(self.rows):
            for x in range(self.cols):
                terrain = self.terrain_data[y][x]
                if terrain in self.terrain_images:
                    pixel_x = x * GRID_SIZE
                    pixel_y = y * GRID_SIZE
                    surface.blit(self.terrain_images[terrain], (pixel_x, pixel_y))
                
                # 绘制网格线
                pygame.draw.rect(surface, (50, 50, 50), 
                               (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE), 1)
        
        # 绘制移动范围高亮
        for x, y in self.move_range:
            pixel_x = x * GRID_SIZE
            pixel_y = y * GRID_SIZE
            # 半透明蓝色
            highlight = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            highlight.fill((0, 100, 255, 100))
            surface.blit(highlight, (pixel_x, pixel_y))
            pygame.draw.rect(surface, (0, 150, 255), 
                           (pixel_x, pixel_y, GRID_SIZE, GRID_SIZE), 2)
        
        # 绘制攻击范围高亮
        for x, y in self.attack_range:
            pixel_x = x * GRID_SIZE
            pixel_y = y * GRID_SIZE
            # 半透明红色
            highlight = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            highlight.fill((255, 50, 50, 100))
            surface.blit(highlight, (pixel_x, pixel_y))
            pygame.draw.rect(surface, (255, 100, 100), 
                           (pixel_x, pixel_y, GRID_SIZE, GRID_SIZE), 2)
        
        # 绘制选中的单元格
        if self.selected_cell:
            x, y = self.selected_cell
            pixel_x = x * GRID_SIZE
            pixel_y = y * GRID_SIZE
            pygame.draw.rect(surface, (255, 215, 0), 
                           (pixel_x, pixel_y, GRID_SIZE, GRID_SIZE), 3)
    
    def get_cell_at_pixel(self, pixel_x, pixel_y):
        """根据像素坐标获取网格坐标"""
        grid_x = pixel_x // GRID_SIZE
        grid_y = pixel_y // GRID_SIZE
        
        if 0 <= grid_x < self.cols and 0 <= grid_y < self.rows:
            return (grid_x, grid_y)
        return None
