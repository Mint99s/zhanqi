# -*- coding: utf-8 -*-
"""游戏配置文件"""

# 屏幕尺寸
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# 网格配置
GRID_SIZE = 48
GRID_COLS = 14
GRID_ROWS = 10

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
GREEN = (34, 139, 34)
YELLOW = (255, 215, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (200, 200, 200)
PURPLE = (147, 112, 219)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)

# 游戏状态
STATE_MENU = 0
STATE_PLAYING = 1
STATE_PLAYER_TURN = 2
STATE_ENEMY_TURN = 3
STATE_VICTORY = 4
STATE_DEFEAT = 5

# 地形类型
TERRAIN_GRASS = 0
TERRAIN_WATER = 1
TERRAIN_MOUNTAIN = 2
TERRAIN_FOREST = 3
TERRAIN_ROAD = 4

# 移动成本
MOVE_COST = {
    TERRAIN_GRASS: 1,
    TERRAIN_WATER: 99,
    TERRAIN_MOUNTAIN: 3,
    TERRAIN_FOREST: 2,
    TERRAIN_ROAD: 1
}

# 地形防御加成
TERRAIN_DEFENSE = {
    TERRAIN_GRASS: 0,
    TERRAIN_WATER: 0,
    TERRAIN_MOUNTAIN: 30,
    TERRAIN_FOREST: 20,
    TERRAIN_ROAD: 0
}

# 关卡配置
LEVELS = [
    {
        "name": "第一关：初战",
        "description": "击败所有敌人",
        "map_data": None,
        "player_units": [
            {"type": "warrior", "x": 2, "y": 4},
            {"type": "archer", "x": 2, "y": 5}
        ],
        "enemy_units": [
            {"type": "slime", "x": 10, "y": 4},
            {"type": "goblin", "x": 11, "y": 5}
        ]
    },
    {
        "name": "第二关：森林之战",
        "description": "消灭所有哥布林",
        "map_data": None,
        "player_units": [
            {"type": "warrior", "x": 1, "y": 3},
            {"type": "archer", "x": 1, "y": 5},
            {"type": "mage", "x": 2, "y": 4}
        ],
        "enemy_units": [
            {"type": "goblin", "x": 10, "y": 3},
            {"type": "goblin", "x": 11, "y": 5},
            {"type": "goblin", "x": 12, "y": 4}
        ]
    },
    {
        "name": "第三关：BOSS战",
        "description": "击败魔王",
        "map_data": None,
        "player_units": [
            {"type": "warrior", "x": 1, "y": 4},
            {"type": "archer", "x": 2, "y": 3},
            {"type": "mage", "x": 2, "y": 5}
        ],
        "enemy_units": [
            {"type": "goblin", "x": 8, "y": 3},
            {"type": "goblin", "x": 8, "y": 5},
            {"type": "boss", "x": 12, "y": 4}
        ]
    }
]
