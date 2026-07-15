"""
技能五子棋 - 中国风精美版
使用 Python + Pygame 实现
支持双人对战、人机对战、技能棋子系统
"""

import pygame
import sys
import os
import random
import time

# ============================================================
# 常量定义
# ============================================================
# 窗口尺寸
WINDOW_WIDTH = 980
WINDOW_HEIGHT = 680
WINDOW_TITLE = "技能五子棋"

# 棋盘参数
BOARD_SIZE = 15          # 15x15 棋盘
CELL_SIZE = 36           # 每格像素大小
BOARD_PIXEL = CELL_SIZE * (BOARD_SIZE - 1)  # 棋盘实际像素宽度 (504)

# 棋盘在窗口中的定位
MARGIN_X = 55
MARGIN_Y = 55

# 棋盘边框厚度
BORDER_THICK = 24

# 右侧面板起始 X
PANEL_X = MARGIN_X + BORDER_THICK + BOARD_PIXEL + BORDER_THICK + 35

# 中国风配色
COLOR_BG = (35, 24, 16)                  # 整体背景：深檀木色
COLOR_BOARD = (222, 198, 150)            # 棋盘底色：浅木色
COLOR_LINE = (30, 20, 10)                # 棋盘线：浓墨
COLOR_RED = (180, 40, 40)                # 朱砂红
COLOR_RED_BRIGHT = (235, 55, 55)         # 亮朱砂红
COLOR_YELLOW = (225, 175, 40)            # 琉璃黄
COLOR_GOLD = (200, 155, 45)              # 金色
COLOR_GOLD_LIGHT = (235, 200, 75)        # 浅金色
COLOR_GOLD_PALE = (250, 230, 160)        # 淡金色
COLOR_BLACK = (22, 22, 22)               # 棋子黑：墨色
COLOR_WHITE = (245, 242, 235)            # 棋子白：玉白
COLOR_TEXT = (55, 35, 18)                # 文字：深棕
COLOR_TEXT_LIGHT = (255, 240, 210)       # 浅色文字
COLOR_PANEL = (148, 32, 32)              # 侧边面板：深红
COLOR_PANEL_DARK = (115, 22, 22)         # 面板暗面
COLOR_BORDER_DARK = (55, 32, 18)         # 边框暗色
COLOR_BORDER_LIGHT = (125, 80, 42)       # 边框亮色
COLOR_BORDER_MID = (82, 48, 25)          # 边框中间色
COLOR_CREAM = (255, 245, 225)            # 奶油色

# 技能卡片颜色
COLOR_CARD_BG = (30, 18, 10, 230)        # 技能卡片背景（半透明深色）
COLOR_CARD_BORDER = (220, 180, 60)       # 技能卡片边框
COLOR_SKILL_GLOW = (255, 215, 0)         # 技能发光金色

# 棋盘数据
EMPTY = 0
BLACK = 1
WHITE = 2

# 游戏模式
MODE_PVP = 0        # 双人对战
MODE_PVE = 1        # 人机对战
MODE_PVE_SELECT = 2  # 人机对战难度选择界面
MODE_PVE_SIDE_SELECT = 3  # 人机对战先后手选择界面

# AI 难度
AI_EASY = 0     # 幼儿模式：AI会适量放水
AI_NORMAL = 1   # 普通模式：AI正常计算
AI_HARD = 2     # 大师模式：AI算无遗策

AI_DIFFICULTY_NAMES = {
    AI_EASY: "幼儿模式",
    AI_NORMAL: "普通模式",
    AI_HARD: "大师模式",
}
AI_DIFFICULTY_ICONS = {
    AI_EASY: "🍼",
    AI_NORMAL: "⚔️",
    AI_HARD: "🧠",
}
AI_DIFFICULTY_DESC = {
    AI_EASY: "AI会适量放水",
    AI_NORMAL: "AI正常计算",
    AI_HARD: "AI算无遗策",
}

# 先后手选择
SIDE_BLACK = 1    # 玩家执黑（先手）
SIDE_WHITE = 2    # 玩家执白（后手）
SIDE_RANDOM = 0   # 随机分配

# 棋子半径
STONE_RADIUS = CELL_SIZE // 2 - 2

# 方向（用于胜负判断）
DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]

# 按钮颜色
BTN_RESTART = (180, 140, 50)       # 再来一局：金色
BTN_RESTART_HOVER = (210, 170, 60)
BTN_UNDO = (130, 55, 45)           # 反悔：暗红
BTN_UNDO_HOVER = (165, 70, 55)
BTN_MODE = (60, 90, 140)           # 模式切换：藏蓝
BTN_MODE_HOVER = (80, 115, 175)
BTN_QUIT = (70, 55, 45)            # 退出：深棕
BTN_QUIT_HOVER = (95, 72, 55)
BTN_TEXT = (255, 245, 225)         # 按钮文字色
BTN_TEXT_HOVER = (255, 255, 255)   # 按钮文字悬浮色

# ============================================================
# 技能系统常量
# ============================================================
SKILL_INTERVAL = 5  # 玩家每隔5回合可触发技能（仅在玩家回合计数）

# 三种技能类型
SKILL_BIG_STONE = 0       # 「这也是棋子？」- 2x2大棋子
SKILL_REMOVE = 1          # 「落子有悔」- 移除对方棋子
SKILL_EXTRA_STONES = 2    # 「天下劫plus」- 额外随机落子

SKILL_NAMES = {
    SKILL_BIG_STONE: "这也是棋子？",
    SKILL_REMOVE: "落子有悔",
    SKILL_EXTRA_STONES: "天下劫plus",
}

SKILL_ICONS = {
    SKILL_BIG_STONE: "⬛",
    SKILL_REMOVE: "🔄",
    SKILL_EXTRA_STONES: "⚡",
}

SKILL_DESCRIPTIONS = {
    SKILL_BIG_STONE: "落下一颗 2×2 的巨型棋子\n占据 4 个棋格，全部算作己方",
    SKILL_REMOVE: "先移除对方一颗棋子\n再选择一个空位落下己方棋子",
    SKILL_EXTRA_STONES: "落子后在棋盘上\n随机额外落下 1~3 颗己方棋子",
}

# 技能回合状态机
SKILL_PHASE_IDLE = 0           # 无技能
SKILL_PHASE_SHOW_CARD = 1      # 展示技能卡片
SKILL_PHASE_WAIT_ACTION = 2    # 等待玩家操作
SKILL_PHASE_REMOVE = 3         # 移除棋子动画中
SKILL_PHASE_EXTRA_ANIM = 4     # 额外落子动画中

# ============================================================
# 字体加载
# ============================================================
_FONT_CACHE = {}

# 候选中文字体路径（按优先级排列）
_FONT_PATHS = [
    "C:/Windows/Fonts/simhei.ttf",        # 黑体
    "C:/Windows/Fonts/msyh.ttc",          # 微软雅黑
    "C:/Windows/Fonts/msyhbd.ttc",        # 微软雅黑粗体
    "C:/Windows/Fonts/simsun.ttc",        # 宋体
    "C:/Windows/Fonts/simkai.ttf",        # 楷体
    "C:/Windows/Fonts/STKAITI.TTF",       # 华文楷体
    "C:/Windows/Fonts/STXINGKA.TTF",      # 华文行楷
    "C:/Windows/Fonts/STLITI.TTF",        # 华文隶书
    "C:/Windows/Fonts/Deng.ttf",          # 等线
    "C:/Windows/Fonts/Dengb.ttf",         # 等线粗体
]

_LOADED_FONT_PATH = None  # 记录成功加载的字体路径


def _init_font_path():
    """查找第一个可用的中文字体文件路径"""
    global _LOADED_FONT_PATH
    if _LOADED_FONT_PATH is not None:
        return _LOADED_FONT_PATH
    for path in _FONT_PATHS:
        if os.path.exists(path):
            try:
                pygame.font.Font(path, 12)  # 测试加载
                _LOADED_FONT_PATH = path
                return path
            except Exception:
                continue
    # 兜底
    _LOADED_FONT_PATH = None
    return None


def _get_font(size, bold=False):
    """获取指定大小的字体，支持缓存"""
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    path = _init_font_path()
    if path:
        font = pygame.font.Font(path, size)
        font.set_bold(bold)
    else:
        font = pygame.font.Font(None, size)
        font.set_bold(bold)

    _FONT_CACHE[key] = font
    return font


# ============================================================
# 棋盘数据
# ============================================================
def init_board():
    """初始化 15x15 棋盘，全部置为 EMPTY"""
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def switch_player(player):
    """切换玩家：黑 -> 白，白 -> 黑"""
    return WHITE if player == BLACK else BLACK


def player_name(player):
    """获取玩家名称"""
    return "黑棋" if player == BLACK else "白棋"


# ============================================================
# 坐标转换
# ============================================================
def _grid_x(col):
    return MARGIN_X + col * CELL_SIZE


def _grid_y(row):
    return MARGIN_Y + row * CELL_SIZE


# ============================================================
# 绘制函数
# ============================================================

# 背景纹理缓存（预生成，避免每帧重置随机种子）
_BG_TEXTURE_SURF = None


def _draw_background(screen):
    """绘制背景（仿宣纸纹理）"""
    global _BG_TEXTURE_SURF
    screen.fill(COLOR_BG)

    # 预生成纹理表面（只生成一次，避免污染 random 全局状态）
    if _BG_TEXTURE_SURF is None:
        local_random = random.Random(42)  # 使用独立的随机数生成器
        surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        for _ in range(2000):
            x = local_random.randint(0, WINDOW_WIDTH - 1)
            y = local_random.randint(0, WINDOW_HEIGHT - 1)
            alpha = local_random.randint(2, 10)
            shade = local_random.randint(0, 15)
            color = (shade, shade, shade, alpha)
            surf.set_at((x, y), color)
        _BG_TEXTURE_SURF = surf

    screen.blit(_BG_TEXTURE_SURF, (0, 0))


def _draw_border(screen):
    """绘制深色木纹边框，带金色包角装饰"""
    board_left = MARGIN_X - BORDER_THICK
    board_top = MARGIN_Y - BORDER_THICK
    board_right = MARGIN_X + BOARD_PIXEL + BORDER_THICK
    board_bottom = MARGIN_Y + BOARD_PIXEL + BORDER_THICK
    bw = board_right - board_left
    bh = board_bottom - board_top

    # 边框主体
    border_rect = pygame.Rect(board_left, board_top, bw, bh)
    pygame.draw.rect(screen, COLOR_BORDER_DARK, border_rect, border_radius=4)

    # 内侧立体斜面（亮色线）
    inner_rect = pygame.Rect(board_left + 4, board_top + 4, bw - 8, bh - 8)
    pygame.draw.rect(screen, COLOR_BORDER_LIGHT, inner_rect, 3, border_radius=2)

    # 第二层斜面
    inner_rect2 = pygame.Rect(board_left + 9, board_top + 9, bw - 18, bh - 18)
    pygame.draw.rect(screen, COLOR_BORDER_MID, inner_rect2, 1, border_radius=1)

    # 外框亮线
    pygame.draw.rect(screen, COLOR_BORDER_MID, border_rect, 2, border_radius=4)

    # 四角金色包角
    corner_len = 32
    corner_thick = 4
    corners = [
        (board_left + 2, board_top + 2, 1, 1),          # 左上
        (board_right - 2, board_top + 2, -1, 1),         # 右上
        (board_left + 2, board_bottom - 2, 1, -1),       # 左下
        (board_right - 2, board_bottom - 2, -1, -1),     # 右下
    ]

    for cx, cy, dx, dy in corners:
        h_end = (cx + dx * corner_len, cy)
        v_end = (cx, cy + dy * corner_len)

        pygame.draw.line(screen, COLOR_GOLD, (cx, cy), h_end, corner_thick)
        pygame.draw.line(screen, COLOR_GOLD, (cx, cy), v_end, corner_thick)
        pygame.draw.line(screen, COLOR_GOLD_LIGHT, (cx, cy), h_end, 2)
        pygame.draw.line(screen, COLOR_GOLD_LIGHT, (cx, cy), v_end, 2)

        pygame.draw.circle(screen, COLOR_GOLD_LIGHT, (cx, cy), 5)
        pygame.draw.circle(screen, COLOR_GOLD_PALE, (cx, cy), 2)


def _draw_gold_pattern(surface, rect):
    """绘制棋盘底色区域的金色暗纹装饰"""
    x, y, w, h = rect

    corner_size = 32
    corners = [
        (x, y),
        (x + w - corner_size, y),
        (x, y + h - corner_size),
        (x + w - corner_size, y + h - corner_size),
    ]

    for cx, cy in corners:
        pts_outer = [(cx, cy + corner_size), (cx, cy), (cx + corner_size, cy)]
        pts_inner = [(cx + 8, cy + corner_size - 6), (cx + 8, cy + 8), (cx + corner_size - 6, cy + 8)]
        pygame.draw.lines(surface, COLOR_GOLD, False, pts_outer, 3)
        pygame.draw.lines(surface, COLOR_GOLD_LIGHT, False, pts_inner, 2)

    edge_centers = [
        (x + w // 2, y + 16),
        (x + w // 2, y + h - 16),
        (x + 16, y + h // 2),
        (x + w - 16, y + h // 2),
    ]
    for cp in edge_centers:
        diamond = [
            (cp[0], cp[1] - 9),
            (cp[0] + 11, cp[1]),
            (cp[0], cp[1] + 9),
            (cp[0] - 11, cp[1]),
        ]
        inner_diamond = [
            (cp[0], cp[1] - 4),
            (cp[0] + 5, cp[1]),
            (cp[0], cp[1] + 4),
            (cp[0] - 5, cp[1]),
        ]
        pygame.draw.polygon(surface, COLOR_GOLD, diamond, 2)
        pygame.draw.polygon(surface, COLOR_GOLD_LIGHT, inner_diamond, 1)


def draw_board(screen, board, skill_glow_positions=None, removed_pos=None,
               extra_anim_positions=None, big_stone_pos=None):
    """绘制完整棋盘（边框 + 底色 + 花纹 + 网格 + 星位 + 棋子）"""
    if skill_glow_positions is None:
        skill_glow_positions = set()
    if extra_anim_positions is None:
        extra_anim_positions = {}

    # 1. 深色木纹边框
    _draw_border(screen)

    # 2. 棋盘底色
    board_rect = pygame.Rect(MARGIN_X, MARGIN_Y, BOARD_PIXEL, BOARD_PIXEL)
    pygame.draw.rect(screen, COLOR_BOARD, board_rect)

    # 3. 金色花纹
    _draw_gold_pattern(screen, board_rect)

    # 4. 网格线（带阴影效果）
    shadow_color = (158, 132, 90)
    for i in range(BOARD_SIZE):
        pygame.draw.line(screen, shadow_color,
                         (_grid_x(0), _grid_y(i) + 1),
                         (_grid_x(BOARD_SIZE - 1), _grid_y(i) + 1), 1)
        pygame.draw.line(screen, shadow_color,
                         (_grid_x(i) + 1, _grid_y(0)),
                         (_grid_x(i) + 1, _grid_y(BOARD_SIZE - 1)), 1)

    for i in range(BOARD_SIZE):
        pygame.draw.line(screen, COLOR_LINE,
                         (_grid_x(0), _grid_y(i)),
                         (_grid_x(BOARD_SIZE - 1), _grid_y(i)), 1)
        pygame.draw.line(screen, COLOR_LINE,
                         (_grid_x(i), _grid_y(0)),
                         (_grid_x(i), _grid_y(BOARD_SIZE - 1)), 1)

    pygame.draw.rect(screen, COLOR_LINE, board_rect, 2)

    # 5. 星位
    star_points = [
        (3, 3), (3, 7), (3, 11),
        (7, 3), (7, 7), (7, 11),
        (11, 3), (11, 7), (11, 11),
    ]
    for col, row in star_points:
        cx, cy = _grid_x(col), _grid_y(row)
        pygame.draw.circle(screen, COLOR_GOLD, (cx, cy), 7, 1)
        pygame.draw.circle(screen, COLOR_LINE, (cx, cy), 4)

    # 6. 绘制被移除位置的闪烁高亮
    if removed_pos is not None:
        r, c = removed_pos
        cx, cy = _grid_x(c), _grid_y(r)
        flash_radius = STONE_RADIUS + 6
        # 外圈脉冲
        for i in range(3):
            r_i = flash_radius + i * 3
            alpha = max(0, 120 - i * 40)
            glow_surf = pygame.Surface((r_i * 2, r_i * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 80, 80, alpha), (r_i, r_i), r_i, 2)
            screen.blit(glow_surf, (cx - r_i, cy - r_i))

    # 7. 绘制技能发光标记
    for (r, c) in skill_glow_positions:
        cx, cy = _grid_x(c), _grid_y(r)
        # 外圈金色光晕
        glow_surf = pygame.Surface((STONE_RADIUS * 3, STONE_RADIUS * 3), pygame.SRCALPHA)
        for i in range(4):
            alpha = 40 - i * 8
            radius = STONE_RADIUS + 4 + i * 2
            pygame.draw.circle(glow_surf, (255, 215, 0, alpha), (STONE_RADIUS * 3 // 2, STONE_RADIUS * 3 // 2), radius)
        screen.blit(glow_surf, (cx - STONE_RADIUS * 3 // 2, cy - STONE_RADIUS * 3 // 2))

    # 8. 绘制大棋子（2x2占据的4格特殊标记）
    if big_stone_pos is not None:
        r, c, player = big_stone_pos
        # 四个角坐标
        positions = [(r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)]
        # 绘制大棋子边框
        top_left_x = _grid_x(c) - STONE_RADIUS
        top_left_y = _grid_y(r) - STONE_RADIUS
        big_w = CELL_SIZE + STONE_RADIUS * 2
        big_h = CELL_SIZE + STONE_RADIUS * 2
        big_rect = pygame.Rect(top_left_x, top_left_y, big_w, big_h)

        # 发光背景
        glow_surf = pygame.Surface((big_w + 16, big_h + 16), pygame.SRCALPHA)
        for i in range(5):
            alpha = 30 - i * 5
            pygame.draw.rect(glow_surf, (255, 215, 0, alpha),
                             (8 - i, 8 - i, big_w + i * 2, big_h + i * 2),
                             border_radius=8)
        screen.blit(glow_surf, (top_left_x - 8, top_left_y - 8))

        # 半透明大色块
        if player == BLACK:
            big_surf = pygame.Surface((big_w, big_h), pygame.SRCALPHA)
            pygame.draw.rect(big_surf, (22, 22, 22, 180), (0, 0, big_w, big_h), border_radius=6)
            screen.blit(big_surf, (top_left_x, top_left_y))
        else:
            big_surf = pygame.Surface((big_w, big_h), pygame.SRCALPHA)
            pygame.draw.rect(big_surf, (245, 242, 235, 180), (0, 0, big_w, big_h), border_radius=6)
            screen.blit(big_surf, (top_left_x, top_left_y))

    # 9. 绘制额外落子动画（逐个掉落中）
    for (r, c), alpha in extra_anim_positions.items():
        if board[r][c] == EMPTY:
            continue
        player = board[r][c]
        cx, cy = _grid_x(c), _grid_y(r)
        if player == BLACK:
            stone_surf = pygame.Surface((STONE_RADIUS * 2, STONE_RADIUS * 2), pygame.SRCALPHA)
            pygame.draw.circle(stone_surf, (22, 22, 22, int(255 * alpha)), (STONE_RADIUS, STONE_RADIUS), STONE_RADIUS)
            screen.blit(stone_surf, (cx - STONE_RADIUS, cy - STONE_RADIUS))
        else:
            stone_surf = pygame.Surface((STONE_RADIUS * 2, STONE_RADIUS * 2), pygame.SRCALPHA)
            pygame.draw.circle(stone_surf, (245, 242, 235, int(255 * alpha)), (STONE_RADIUS, STONE_RADIUS), STONE_RADIUS)
            screen.blit(stone_surf, (cx - STONE_RADIUS, cy - STONE_RADIUS))

    # 10. 绘制棋子
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            # 跳过动画中的棋子（已在上面绘制）
            if (row, col) in extra_anim_positions:
                continue
            # 跳过被移除位置的棋子
            if removed_pos is not None and (row, col) == removed_pos:
                continue

            if board[row][col] == BLACK:
                cx, cy = _grid_x(col), _grid_y(row)
                # 阴影
                pygame.draw.circle(screen, (12, 12, 12), (cx + 2, cy + 2), STONE_RADIUS)
                # 主体
                pygame.draw.circle(screen, COLOR_BLACK, (cx, cy), STONE_RADIUS)
                # 高光
                pygame.draw.circle(screen, (75, 75, 75), (cx - 4, cy - 4), 5)
            elif board[row][col] == WHITE:
                cx, cy = _grid_x(col), _grid_y(row)
                # 阴影
                pygame.draw.circle(screen, (155, 150, 140), (cx + 2, cy + 2), STONE_RADIUS)
                # 主体
                pygame.draw.circle(screen, COLOR_WHITE, (cx, cy), STONE_RADIUS)
                # 描边
                pygame.draw.circle(screen, (165, 160, 150), (cx, cy), STONE_RADIUS, 1)
                # 高光
                pygame.draw.circle(screen, (255, 255, 255), (cx - 4, cy - 4), 4)


# ============================================================
# 悬停预览
# ============================================================
def get_hover_pos(mouse_x, mouse_y):
    """获取鼠标悬停的棋盘交叉点"""
    col = round((mouse_x - MARGIN_X) / CELL_SIZE)
    row = round((mouse_y - MARGIN_Y) / CELL_SIZE)
    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
        return (row, col)
    return None


def draw_hover_preview(screen, board, mouse_x, mouse_y, current_player):
    """绘制半透明悬停棋子预览"""
    pos = get_hover_pos(mouse_x, mouse_y)
    if pos is None:
        return
    row, col = pos
    if board[row][col] != EMPTY:
        return

    cx, cy = _grid_x(col), _grid_y(row)
    if current_player == BLACK:
        preview = pygame.Surface((STONE_RADIUS * 2, STONE_RADIUS * 2), pygame.SRCALPHA)
        pygame.draw.circle(preview, (22, 22, 22, 110), (STONE_RADIUS, STONE_RADIUS), STONE_RADIUS)
        pygame.draw.circle(preview, (75, 75, 75, 110), (STONE_RADIUS - 4, STONE_RADIUS - 4), 5)
        screen.blit(preview, (cx - STONE_RADIUS, cy - STONE_RADIUS))
    else:
        preview = pygame.Surface((STONE_RADIUS * 2, STONE_RADIUS * 2), pygame.SRCALPHA)
        pygame.draw.circle(preview, (245, 242, 235, 130), (STONE_RADIUS, STONE_RADIUS), STONE_RADIUS)
        pygame.draw.circle(preview, (165, 160, 150, 130), (STONE_RADIUS, STONE_RADIUS), STONE_RADIUS, 1)
        pygame.draw.circle(preview, (255, 255, 255, 140), (STONE_RADIUS - 4, STONE_RADIUS - 4), 4)
        screen.blit(preview, (cx - STONE_RADIUS, cy - STONE_RADIUS))


def draw_big_stone_preview(screen, board, mouse_x, mouse_y, current_player):
    """绘制2x2大棋子的悬停预览"""
    pos = get_hover_pos(mouse_x, mouse_y)
    if pos is None:
        return
    r, c = pos
    # 检查4格是否都在棋盘内且为空
    cells = [(r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)]
    for rr, cc in cells:
        if not (0 <= rr < BOARD_SIZE and 0 <= cc < BOARD_SIZE):
            return
        if board[rr][cc] != EMPTY:
            return

    top_left_x = _grid_x(c) - STONE_RADIUS
    top_left_y = _grid_y(r) - STONE_RADIUS
    big_w = CELL_SIZE + STONE_RADIUS * 2
    big_h = CELL_SIZE + STONE_RADIUS * 2

    if current_player == BLACK:
        big_surf = pygame.Surface((big_w, big_h), pygame.SRCALPHA)
        pygame.draw.rect(big_surf, (22, 22, 22, 100), (0, 0, big_w, big_h), border_radius=6)
        screen.blit(big_surf, (top_left_x, top_left_y))
    else:
        big_surf = pygame.Surface((big_w, big_h), pygame.SRCALPHA)
        pygame.draw.rect(big_surf, (245, 242, 235, 110), (0, 0, big_w, big_h), border_radius=6)
        screen.blit(big_surf, (top_left_x, top_left_y))


# ============================================================
# 右侧信息面板
# ============================================================
def _draw_panel_background(screen, panel_rect):
    """绘制面板背景（带纹理和阴影）"""
    x, y, w, h = panel_rect

    shadow = pygame.Rect(x + 4, y + 4, w, h)
    pygame.draw.rect(screen, (20, 12, 8), shadow, border_radius=12)

    for i in range(h):
        ratio = i / h
        r = int(COLOR_PANEL[0] + (COLOR_PANEL_DARK[0] - COLOR_PANEL[0]) * ratio * 0.4)
        g = int(COLOR_PANEL[1] + (COLOR_PANEL_DARK[1] - COLOR_PANEL[1]) * ratio * 0.4)
        b = int(COLOR_PANEL[2] + (COLOR_PANEL_DARK[2] - COLOR_PANEL[2]) * ratio * 0.4)
        pygame.draw.line(screen, (r, g, b), (x, y + i), (x + w, y + i))

    pygame.draw.rect(screen, (90, 18, 18), panel_rect, 3, border_radius=12)
    pygame.draw.rect(screen, COLOR_GOLD, panel_rect, 1, border_radius=12)

    pygame.draw.line(screen, COLOR_GOLD, (x + 16, y + 3), (x + w - 16, y + 3), 2)
    pygame.draw.line(screen, COLOR_GOLD_LIGHT, (x + 16, y + 5), (x + w - 16, y + 5), 1)


def _draw_player_stone(screen, cx, cy, player, radius=24):
    """在面板中绘制当前玩家棋子（大号）"""
    if player == BLACK:
        pygame.draw.circle(screen, (10, 10, 10), (cx + 2, cy + 2), radius)
        pygame.draw.circle(screen, COLOR_BLACK, (cx, cy), radius)
        pygame.draw.circle(screen, (80, 80, 80), (cx - 6, cy - 6), 8)
    else:
        pygame.draw.circle(screen, (150, 145, 135), (cx + 2, cy + 2), radius)
        pygame.draw.circle(screen, COLOR_WHITE, (cx, cy), radius)
        pygame.draw.circle(screen, (160, 155, 145), (cx, cy), radius, 1)
        pygame.draw.circle(screen, (255, 255, 255), (cx - 6, cy - 6), 7)


def _draw_section_divider(screen, x, y, w):
    """绘制金色分隔线"""
    pygame.draw.line(screen, COLOR_GOLD, (x, y), (x + w // 2 - 8, y), 1)
    pygame.draw.line(screen, COLOR_GOLD, (x + w // 2 + 8, y), (x + w, y), 1)
    diamond = [
        (x + w // 2, y - 5),
        (x + w // 2 + 6, y),
        (x + w // 2, y + 5),
        (x + w // 2 - 6, y),
    ]
    pygame.draw.polygon(screen, COLOR_GOLD, diamond, 0)
    pygame.draw.polygon(screen, COLOR_GOLD_LIGHT, diamond, 1)


# ============================================================
# 按钮系统
# ============================================================
_BUTTON_DEFS = [
    ("restart",  "再来一局呗？",     BTN_RESTART,  BTN_RESTART_HOVER),
    ("undo",     "我要反悔！",       BTN_UNDO,     BTN_UNDO_HOVER),
    ("mode",     "切换模式",         BTN_MODE,     BTN_MODE_HOVER),
    ("quit",     "不玩了！退出游戏",  BTN_QUIT,     BTN_QUIT_HOVER),
]

_BUTTON_RECTS = {}


def _draw_button(screen, btn_id, text, rect, normal_color, hover_color, mouse_pos):
    """绘制一个圆角按钮（带悬浮效果）"""
    x, y, w, h = rect
    is_hover = rect.collidepoint(mouse_pos)

    bg_color = hover_color if is_hover else normal_color
    pygame.draw.rect(screen, bg_color, rect, border_radius=10)

    if is_hover:
        pygame.draw.rect(screen, COLOR_GOLD_LIGHT, rect, 3, border_radius=10)
        inner = pygame.Rect(x + 2, y + 2, w - 4, h - 4)
        pygame.draw.rect(screen, COLOR_GOLD_PALE, inner, 1, border_radius=8)
    else:
        pygame.draw.rect(screen, COLOR_GOLD, rect, 2, border_radius=10)

    font_btn = _get_font(16, bold=True)
    text_color = BTN_TEXT_HOVER if is_hover else BTN_TEXT
    text_surf = font_btn.render(text, True, text_color)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)


def _get_button_clicked(mouse_pos):
    """检查鼠标是否点击了某个按钮，返回按钮 id 或 None"""
    for btn_id, rect in _BUTTON_RECTS.items():
        if rect.collidepoint(mouse_pos):
            return btn_id
    return None


def draw_sidebar(screen, current_player, move_count, game_mode, winner=None,
                 skill_round=False, active_skill_type=None, ai_difficulty=None,
                 player_side=None):
    """绘制右侧精美信息面板"""
    panel_w = WINDOW_WIDTH - PANEL_X - 20
    panel_h = BOARD_PIXEL + BORDER_THICK * 2
    panel_y = MARGIN_Y - BORDER_THICK
    panel_rect = pygame.Rect(PANEL_X, panel_y, panel_w, panel_h)
    cx = PANEL_X + panel_w // 2

    _draw_panel_background(screen, panel_rect)

    # ---- 标题区 ----
    title_y = panel_y + 18
    font_title = _get_font(30, bold=True)
    title_surf = font_title.render("技能五子棋", True, COLOR_GOLD_PALE)
    title_rect = title_surf.get_rect(centerx=cx, y=title_y)
    screen.blit(title_surf, title_rect)

    line_y = title_y + 40
    _draw_section_divider(screen, PANEL_X + 20, line_y, panel_w - 40)

    # ---- 对战模式 ----
    mode_y = line_y + 18
    font_mode_label = _get_font(15)
    mode_label = font_mode_label.render("对战模式", True, COLOR_GOLD_LIGHT)
    mode_label_rect = mode_label.get_rect(centerx=cx, y=mode_y)
    screen.blit(mode_label, mode_label_rect)

    font_mode_value = _get_font(22, bold=True)
    if game_mode == MODE_PVP:
        mode_text = "双人对战"
    elif game_mode == MODE_PVE_SELECT:
        mode_text = "选择难度中..."
    elif game_mode == MODE_PVE_SIDE_SELECT:
        mode_text = "选择先后手中..."
    else:
        diff_name = AI_DIFFICULTY_NAMES.get(ai_difficulty, "普通模式")
        mode_text = f"人机对战 · {diff_name}"
    mode_value = font_mode_value.render(mode_text, True, COLOR_CREAM)
    mode_value_rect = mode_value.get_rect(centerx=cx, y=mode_y + 28)
    screen.blit(mode_value, mode_value_rect)

    # 先后手信息（仅人机对战时显示）
    side_info_y = mode_y + 52
    if game_mode == MODE_PVE:
        font_side = _get_font(13)
        if player_side == SIDE_BLACK:
            side_text = "你执黑先手  |  AI执白后手"
        else:
            side_text = "AI执黑先手  |  你执白后手"
        side_surf = font_side.render(side_text, True, (200, 185, 155))
        side_rect = side_surf.get_rect(centerx=cx, y=side_info_y)
        screen.blit(side_surf, side_rect)
        sep1_y = side_info_y + 20
    else:
        sep1_y = mode_y + 58

    _draw_section_divider(screen, PANEL_X + 20, sep1_y, panel_w - 40)

    # ---- 当前回合区 ----
    turn_y = sep1_y + 14
    font_turn_label = _get_font(15)
    if winner is not None:
        turn_label = font_turn_label.render("游戏结束", True, COLOR_GOLD)
    else:
        turn_label = font_turn_label.render("当前回合", True, COLOR_GOLD_LIGHT)
    turn_label_rect = turn_label.get_rect(centerx=cx, y=turn_y)
    screen.blit(turn_label, turn_label_rect)

    # 绘制大号棋子
    stone_y = turn_y + 50
    display_player = winner if winner is not None else current_player
    _draw_player_stone(screen, cx, stone_y, display_player, radius=25)

    # 回合文字
    turn_text_y = stone_y + 38
    font_turn_value = _get_font(19, bold=True)
    if winner is not None:
        turn_text = f"{player_name(winner)} 胜 利！"
        turn_color = COLOR_GOLD_PALE
    else:
        turn_text = f"{player_name(current_player)} 回合"
        turn_color = COLOR_CREAM
    turn_value = font_turn_value.render(turn_text, True, turn_color)
    turn_value_rect = turn_value.get_rect(centerx=cx, y=turn_text_y)
    screen.blit(turn_value, turn_value_rect)

    # ---- 手数显示 ----
    hand_y = turn_text_y + 32
    font_hand = _get_font(17)
    hand_text = f"第 {move_count} 手"
    hand_surf = font_hand.render(hand_text, True, COLOR_GOLD_LIGHT)
    hand_rect = hand_surf.get_rect(centerx=cx, y=hand_y)
    screen.blit(hand_surf, hand_rect)

    # ---- 技能状态提示 ----
    skill_y = hand_y + 24
    font_skill = _get_font(13, bold=True)
    if skill_round and active_skill_type is not None and winner is None:
        # 技能回合
        skill_text = f"✦ 技能触发！{SKILL_NAMES.get(active_skill_type, '')}"
        skill_surf = font_skill.render(skill_text, True, COLOR_SKILL_GLOW)
    else:
        # 显示下次技能回合
        current_round = move_count + 1  # 下一手
        next_skill = ((current_round + SKILL_INTERVAL - 1) // SKILL_INTERVAL) * SKILL_INTERVAL
        remaining = next_skill - move_count
        if remaining <= 3 and move_count > 0:
            skill_text = f"距技能触发还有 {remaining} 手"
            skill_surf = font_skill.render(skill_text, True, (180, 160, 100))
        else:
            skill_text = ""
            skill_surf = None
    if skill_surf is not None:
        skill_rect = skill_surf.get_rect(centerx=cx, y=skill_y)
        screen.blit(skill_surf, skill_rect)

    # ---- 分隔线 ----
    sep2_y = skill_y + 24
    _draw_section_divider(screen, PANEL_X + 20, sep2_y, panel_w - 40)

    # ---- 功能按钮区 ----
    btn_y = sep2_y + 12
    btn_w = panel_w - 36
    btn_h = 32
    btn_gap = 7
    btn_x = PANEL_X + 18

    _BUTTON_RECTS.clear()

    for i, (btn_id, btn_text, btn_normal, btn_hover) in enumerate(_BUTTON_DEFS):
        rect = pygame.Rect(btn_x, btn_y + i * (btn_h + btn_gap), btn_w, btn_h)
        _BUTTON_RECTS[btn_id] = rect
        mouse_pos = pygame.mouse.get_pos()
        _draw_button(screen, btn_id, btn_text, rect, btn_normal, btn_hover, mouse_pos)


# ============================================================
# 技能卡片弹窗
# ============================================================
def draw_skill_card(screen, skill_type, card_alpha=1.0):
    """绘制技能卡片提示弹窗（居中）"""
    if card_alpha <= 0:
        return

    card_w = 380
    card_h = 220
    card_x = (WINDOW_WIDTH - card_w) // 2
    card_y = (WINDOW_HEIGHT - card_h) // 2 - 30

    # 背景遮罩
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, int(120 * card_alpha)))
    screen.blit(overlay, (0, 0))

    # 卡片背景
    card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
    # 深色背景
    pygame.draw.rect(card_surf, (25, 15, 8, int(240 * card_alpha)),
                     (0, 0, card_w, card_h), border_radius=16)
    # 金色边框
    pygame.draw.rect(card_surf, (220, 180, 60, int(255 * card_alpha)),
                     (0, 0, card_w, card_h), 3, border_radius=16)
    # 内边框
    pygame.draw.rect(card_surf, (180, 140, 40, int(180 * card_alpha)),
                     (8, 8, card_w - 16, card_h - 16), 1, border_radius=12)
    screen.blit(card_surf, (card_x, card_y))

    # 标题
    font_title = _get_font(26, bold=True)
    title = font_title.render("技能触发！", True, COLOR_GOLD_LIGHT)
    title.set_alpha(int(255 * card_alpha))
    title_rect = title.get_rect(centerx=card_x + card_w // 2, y=card_y + 20)
    screen.blit(title, title_rect)

    # 图标
    font_icon = _get_font(40)
    icon = font_icon.render(SKILL_ICONS.get(skill_type, "?"), True, COLOR_GOLD_PALE)
    icon.set_alpha(int(255 * card_alpha))
    icon_rect = icon.get_rect(centerx=card_x + 70, centery=card_y + card_h // 2 + 5)
    screen.blit(icon, icon_rect)

    # 技能名称
    font_name = _get_font(24, bold=True)
    name = font_name.render(SKILL_NAMES.get(skill_type, ""), True, COLOR_CREAM)
    name.set_alpha(int(255 * card_alpha))
    name_rect = name.get_rect(centerx=card_x + card_w // 2 + 30, y=card_y + 70)
    screen.blit(name, name_rect)

    # 说明文字
    font_desc = _get_font(14)
    desc_lines = SKILL_DESCRIPTIONS.get(skill_type, "").split("\n")
    for i, line in enumerate(desc_lines):
        desc = font_desc.render(line, True, (220, 200, 160))
        desc.set_alpha(int(255 * card_alpha))
        desc_rect = desc.get_rect(centerx=card_x + card_w // 2 + 30, y=card_y + 110 + i * 22)
        screen.blit(desc, desc_rect)

    # 底部提示
    font_tip = _get_font(13)
    tip = font_tip.render("点击棋盘使用技能", True, COLOR_GOLD_LIGHT)
    tip.set_alpha(int(200 * card_alpha))
    tip_rect = tip.get_rect(centerx=card_x + card_w // 2, y=card_y + card_h - 30)
    screen.blit(tip, tip_rect)


# ============================================================
# 胜利横幅
# ============================================================
def draw_win_banner(screen, winner):
    """绘制华丽的全屏胜利横幅"""
    text = f"{player_name(winner)} 胜 利 ！"

    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)

    banner_h = 72
    for i in range(banner_h):
        alpha = 210 - int(210 * i / banner_h * 0.3)
        if winner == BLACK:
            color = (10, 10, 10, alpha)
        else:
            color = (230, 225, 215, alpha)
        pygame.draw.line(overlay, color, (0, i), (WINDOW_WIDTH, i))

    for i in range(banner_h, WINDOW_HEIGHT):
        alpha = 30
        color = (0, 0, 0, alpha)
        pygame.draw.line(overlay, color, (0, i), (WINDOW_WIDTH, i))

    screen.blit(overlay, (0, 0))

    pygame.draw.line(screen, COLOR_GOLD, (0, banner_h), (WINDOW_WIDTH, banner_h), 3)
    pygame.draw.line(screen, COLOR_GOLD_LIGHT, (0, banner_h + 2), (WINDOW_WIDTH, banner_h + 2), 1)

    font_win = _get_font(48, bold=True)

    if winner == BLACK:
        text_color = COLOR_GOLD_PALE
        outline_color = COLOR_BLACK
    else:
        text_color = COLOR_RED_BRIGHT
        outline_color = (180, 30, 30)

    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
        outline_surf = font_win.render(text, True, outline_color)
        outline_rect = outline_surf.get_rect(center=(WINDOW_WIDTH // 2 + dx, banner_h // 2 + dy))
        screen.blit(outline_surf, outline_rect)

    text_surf = font_win.render(text, True, text_color)
    text_rect = text_surf.get_rect(center=(WINDOW_WIDTH // 2, banner_h // 2))
    screen.blit(text_surf, text_rect)

    font_restart = _get_font(18)
    restart_surf = font_restart.render("按 R 键重新开始  |  ESC 退出", True, COLOR_GOLD)
    restart_rect = restart_surf.get_rect(center=(WINDOW_WIDTH // 2, banner_h + 20))
    screen.blit(restart_surf, restart_rect)


# ============================================================
# 游戏逻辑
# ============================================================
def check_win(board, row, col, player):
    """以 (row, col) 为中心判断 player 是否连成五子"""
    for dr, dc in DIRECTIONS:
        count = 1

        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r += dr
            c += dc

        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r -= dr
            c -= dc

        if count >= 5:
            return True
    return False


def check_win_multi(board, player, positions):
    """检查多个位置中是否有任何一个触发五连"""
    for row, col in positions:
        if check_win(board, row, col, player):
            return True
    return False


def handle_click(board, mouse_x, mouse_y, current_player):
    """处理鼠标点击落子，返回 (成功, 棋盘, 落子位置)"""
    col = round((mouse_x - MARGIN_X) / CELL_SIZE)
    row = round((mouse_y - MARGIN_Y) / CELL_SIZE)

    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
        if board[row][col] == EMPTY:
            board[row][col] = current_player
            return True, board, (row, col)

    return False, board, None


def undo_move(board, history):
    """反悔：撤销最近一步落子，返回 (成功, 棋盘, 历史, 落子玩家)"""
    if not history:
        return False, board, history, None
    row, col, player = history.pop()
    board[row][col] = EMPTY
    return True, board, history, player


# ============================================================
# 技能棋子逻辑
# ============================================================

def can_place_big_stone(board, row, col):
    """检查是否可以放置2x2大棋子（4格全部为空且不越界）"""
    cells = [(row, col), (row, col + 1), (row + 1, col), (row + 1, col + 1)]
    for r, c in cells:
        if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE):
            return False
        if board[r][c] != EMPTY:
            return False
    return True


def place_big_stone(board, row, col, player):
    """放置2x2大棋子，返回落下的4个位置列表"""
    cells = [(row, col), (row, col + 1), (row + 1, col), (row + 1, col + 1)]
    for r, c in cells:
        board[r][c] = player
    return cells


def get_opponent_pieces(board, current_player):
    """获取对方所有棋子的位置列表"""
    opponent = switch_player(current_player)
    pieces = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == opponent:
                pieces.append((r, c))
    return pieces


def get_empty_cells(board):
    """获取所有空位"""
    cells = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == EMPTY:
                cells.append((r, c))
    return cells


def place_extra_stones(board, player, count=4):
    """在随机空位额外落下 count 颗己方棋子，返回落子位置列表"""
    empty = get_empty_cells(board)
    if not empty:
        return []
    actual_count = min(count, len(empty))
    chosen = random.sample(empty, actual_count)
    for r, c in chosen:
        board[r][c] = player
    return chosen


# ============================================================
# AI 落子逻辑
# ============================================================
SCORE_WIN = 100000
SCORE_ALIVE4 = 10000
SCORE_RUSH4 = 5000
SCORE_ALIVE3 = 1000
SCORE_SLEEP3 = 500
SCORE_ALIVE2 = 100
SCORE_SLEEP2 = 50


def _count_line(board, row, col, dr, dc, player):
    """从 (row,col) 出发沿 (dr,dc) 方向统计连续棋子数。"""
    count = 0
    r, c = row, col
    while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
        count += 1
        r += dr
        c += dc
    open_end = (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == EMPTY)

    r, c = row - dr, col - dc
    open_start = (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == EMPTY)

    return count, open_start, open_end


def _evaluate_point(board, row, col, player):
    """评估在 (row,col) 落子后对 player 的进攻价值（分数）"""
    if board[row][col] != EMPTY:
        return 0

    board[row][col] = player
    total_score = 0

    for dr, dc in DIRECTIONS:
        cnt, _, _ = _count_line(board, row, col, dr, dc, player)
        cnt_rev, _, _ = _count_line(board, row, col, -dr, -dc, player)
        line_len = cnt + cnt_rev - 1

        r1, c1 = row + dr * cnt, col + dc * cnt
        r2, c2 = row - dr * cnt_rev, col - dc * cnt_rev
        open1 = 0 <= r1 < BOARD_SIZE and 0 <= c1 < BOARD_SIZE and board[r1][c1] == EMPTY
        open2 = 0 <= r2 < BOARD_SIZE and 0 <= c2 < BOARD_SIZE and board[r2][c2] == EMPTY
        open_ends = open1 + open2

        if line_len >= 5:
            total_score += SCORE_WIN
        elif line_len == 4:
            if open_ends == 2:
                total_score += SCORE_ALIVE4
            elif open_ends == 1:
                total_score += SCORE_RUSH4
        elif line_len == 3:
            if open_ends == 2:
                total_score += SCORE_ALIVE3
            elif open_ends == 1:
                total_score += SCORE_SLEEP3
        elif line_len == 2:
            if open_ends == 2:
                total_score += SCORE_ALIVE2
            elif open_ends == 1:
                total_score += SCORE_SLEEP2

    board[row][col] = EMPTY
    return total_score


def ai_move(board):
    """AI 落子：优先防守玩家（黑棋）的威胁，其次进攻。返回 (row, col) 或 None。"""
    best_score = -1
    best_moves = []

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] != EMPTY:
                continue

            defense = _evaluate_point(board, row, col, BLACK)
            offense = _evaluate_point(board, row, col, WHITE)
            total = int(defense * 1.1 + offense)

            if total > best_score:
                best_score = total
                best_moves = [(row, col)]
            elif total == best_score:
                best_moves.append((row, col))

    if not best_moves:
        return (BOARD_SIZE // 2, BOARD_SIZE // 2)

    center = BOARD_SIZE // 2
    best_moves.sort(key=lambda p: (p[0] - center) ** 2 + (p[1] - center) ** 2)
    candidates = best_moves[:min(3, len(best_moves))]
    return random.choice(candidates)


# ============================================================
# 难度选择界面
# ============================================================
def draw_difficulty_select(screen, mouse_pos):
    """绘制难度选择界面，返回各个难度卡片的矩形区域"""
    # 背景遮罩
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    # 标题
    font_title = _get_font(36, bold=True)
    title = font_title.render("选择 AI 难度", True, COLOR_GOLD_PALE)
    title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, y=WINDOW_HEIGHT // 2 - 190)
    screen.blit(title, title_rect)

    # 副标题
    font_sub = _get_font(16)
    sub = font_sub.render("人机对战 — 请选择 AI 的强度", True, COLOR_CREAM)
    sub_rect = sub.get_rect(centerx=WINDOW_WIDTH // 2, y=WINDOW_HEIGHT // 2 - 148)
    screen.blit(sub, sub_rect)

    # 三个难度卡片
    card_w = 240
    card_h = 200
    card_gap = 30
    total_w = card_w * 3 + card_gap * 2
    start_x = (WINDOW_WIDTH - total_w) // 2
    card_y = WINDOW_HEIGHT // 2 - 100

    difficulties = [AI_EASY, AI_NORMAL, AI_HARD]
    card_rects = {}

    for i, diff in enumerate(difficulties):
        cx = start_x + i * (card_w + card_gap)
        rect = pygame.Rect(cx, card_y, card_w, card_h)
        card_rects[diff] = rect

        is_hover = rect.collidepoint(mouse_pos)

        # 卡片背景
        if is_hover:
            bg_color = (50, 28, 18, 250)
            border_color = COLOR_GOLD_LIGHT
            border_width = 3
        else:
            bg_color = (30, 18, 10, 220)
            border_color = COLOR_GOLD
            border_width = 2

        card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, bg_color, (0, 0, card_w, card_h), border_radius=16)
        pygame.draw.rect(card_surf, border_color, (0, 0, card_w, card_h), border_width, border_radius=16)

        if is_hover:
            # 内发光
            pygame.draw.rect(card_surf, (255, 215, 0, 40), (4, 4, card_w - 8, card_h - 8), 1, border_radius=14)

        screen.blit(card_surf, (cx, card_y))

        # 图标
        font_icon = _get_font(48)
        icon_text = font_icon.render(AI_DIFFICULTY_ICONS[diff], True, COLOR_GOLD_PALE)
        icon_rect = icon_text.get_rect(centerx=cx + card_w // 2, y=card_y + 20)
        screen.blit(icon_text, icon_rect)

        # 名称
        name_color = COLOR_GOLD_LIGHT if is_hover else COLOR_CREAM
        font_name = _get_font(22, bold=True)
        name_text = font_name.render(AI_DIFFICULTY_NAMES[diff], True, name_color)
        name_rect = name_text.get_rect(centerx=cx + card_w // 2, y=card_y + 75)
        screen.blit(name_text, name_rect)

        # 描述
        font_desc = _get_font(14)
        desc_text = font_desc.render(AI_DIFFICULTY_DESC[diff], True, (200, 185, 155))
        desc_rect = desc_text.get_rect(centerx=cx + card_w // 2, y=card_y + 112)
        screen.blit(desc_text, desc_rect)

        # 底部分隔线
        line_y = card_y + 140
        pygame.draw.line(screen, COLOR_GOLD, (cx + 40, line_y), (cx + card_w - 40, line_y), 1)

        # 提示文字
        tip_text = font_desc.render("点击选择", True, (180, 160, 120))
        tip_rect = tip_text.get_rect(centerx=cx + card_w // 2, y=card_y + 160)
        screen.blit(tip_text, tip_rect)

    # 返回按钮
    font_back = _get_font(16)
    back_text = font_back.render("返回双人对战  |  ESC 退出", True, COLOR_GOLD)
    back_rect = back_text.get_rect(centerx=WINDOW_WIDTH // 2, y=WINDOW_HEIGHT // 2 + 130)
    screen.blit(back_text, back_rect)

    return card_rects


def draw_side_select(screen, mouse_pos):
    """绘制先后手选择界面，返回各选项的矩形区域"""
    # 背景遮罩
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    # 标题
    font_title = _get_font(36, bold=True)
    title = font_title.render("选择先后手", True, COLOR_GOLD_PALE)
    title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, y=WINDOW_HEIGHT // 2 - 190)
    screen.blit(title, title_rect)

    # 副标题
    font_sub = _get_font(16)
    sub = font_sub.render("黑棋先手，白棋后手 — 请选择你要执的棋子", True, COLOR_CREAM)
    sub_rect = sub.get_rect(centerx=WINDOW_WIDTH // 2, y=WINDOW_HEIGHT // 2 - 148)
    screen.blit(sub, sub_rect)

    # 三个选项卡片
    card_w = 240
    card_h = 200
    card_gap = 30
    total_w = card_w * 3 + card_gap * 2
    start_x = (WINDOW_WIDTH - total_w) // 2
    card_y = WINDOW_HEIGHT // 2 - 100

    sides = [
        (SIDE_BLACK, "执黑先手", "⚫", "你执黑棋，先手落子\nAI执白棋，后手应对"),
        (SIDE_WHITE, "执白后手", "⚪", "AI执黑棋，先手落子\n你执白棋，后手应对"),
        (SIDE_RANDOM, "随机分配", "🎲", "系统随机决定\n你和AI谁执黑谁执白"),
    ]
    card_rects = {}

    for i, (side, name, icon, desc) in enumerate(sides):
        cx = start_x + i * (card_w + card_gap)
        rect = pygame.Rect(cx, card_y, card_w, card_h)
        card_rects[side] = rect

        is_hover = rect.collidepoint(mouse_pos)

        # 卡片背景
        if is_hover:
            bg_color = (50, 28, 18, 250)
            border_color = COLOR_GOLD_LIGHT
            border_width = 3
        else:
            bg_color = (30, 18, 10, 220)
            border_color = COLOR_GOLD
            border_width = 2

        card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, bg_color, (0, 0, card_w, card_h), border_radius=16)
        pygame.draw.rect(card_surf, border_color, (0, 0, card_w, card_h), border_width, border_radius=16)

        if is_hover:
            pygame.draw.rect(card_surf, (255, 215, 0, 40), (4, 4, card_w - 8, card_h - 8), 1, border_radius=14)

        screen.blit(card_surf, (cx, card_y))

        # 图标
        font_icon = _get_font(48)
        icon_text = font_icon.render(icon, True, COLOR_GOLD_PALE)
        icon_rect = icon_text.get_rect(centerx=cx + card_w // 2, y=card_y + 20)
        screen.blit(icon_text, icon_rect)

        # 名称
        name_color = COLOR_GOLD_LIGHT if is_hover else COLOR_CREAM
        font_name = _get_font(22, bold=True)
        name_text = font_name.render(name, True, name_color)
        name_rect = name_text.get_rect(centerx=cx + card_w // 2, y=card_y + 75)
        screen.blit(name_text, name_rect)

        # 描述（支持换行）
        font_desc = _get_font(13)
        desc_lines = desc.split("\n")
        for j, line in enumerate(desc_lines):
            desc_text = font_desc.render(line, True, (200, 185, 155))
            desc_rect = desc_text.get_rect(centerx=cx + card_w // 2, y=card_y + 112 + j * 20)
            screen.blit(desc_text, desc_rect)

        # 底部分隔线
        line_y = card_y + 140
        pygame.draw.line(screen, COLOR_GOLD, (cx + 40, line_y), (cx + card_w - 40, line_y), 1)

        # 提示文字
        tip_text = font_desc.render("点击选择", True, (180, 160, 120))
        tip_rect = tip_text.get_rect(centerx=cx + card_w // 2, y=card_y + 160)
        screen.blit(tip_text, tip_rect)

    # 返回按钮
    font_back = _get_font(16)
    back_text = font_back.render("返回上一步  |  ESC 退出", True, COLOR_GOLD)
    back_rect = back_text.get_rect(centerx=WINDOW_WIDTH // 2, y=WINDOW_HEIGHT // 2 + 130)
    screen.blit(back_text, back_rect)

    return card_rects


# ============================================================
# 主函数
# ============================================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)

    _init_font_path()

    # ---- 游戏状态 ----
    board = init_board()
    current_player = BLACK
    move_count = 0
    move_history = []        # [(row, col, player, is_skill), ...]
    game_over = False
    winner = None
    game_mode = MODE_PVP
    ai_difficulty = AI_NORMAL  # AI 难度
    player_side = SIDE_BLACK  # 玩家执黑还是执白（默认黑）
    player_move_count = 0  # 玩家回合计数（用于技能触发）

    # ---- 技能系统状态 ----
    skill_phase = SKILL_PHASE_IDLE
    active_skill_type = None
    skill_card_start_time = 0
    skill_card_duration = 2.0  # 技能卡片显示秒数
    skill_removed_pos = None   # 「落子有悔」被移除的位置
    skill_extra_positions = []  # 「天下劫plus」额外落子位置
    skill_extra_anim_index = 0  # 动画中的额外落子索引
    skill_extra_anim_start = 0  # 动画开始时间
    skill_extra_anim_delay = 0.35  # 每个额外落子的间隔
    skill_big_stone_placed = False  # 大棋子是否已放置
    skill_glow_positions = set()  # 发光标记位置集合

    # 动画相关
    removed_pos_anim_start = 0
    removed_pos_anim_duration = 0.8

    clock = pygame.time.Clock()

    def reset_game():
        """重置游戏状态"""
        nonlocal board, current_player, move_count, move_history
        nonlocal game_over, winner, player_move_count
        nonlocal skill_phase, active_skill_type, skill_card_start_time
        nonlocal skill_removed_pos, skill_extra_positions
        nonlocal skill_extra_anim_index, skill_extra_anim_start
        nonlocal skill_big_stone_placed, skill_glow_positions
        nonlocal removed_pos_anim_start

        board = init_board()
        current_player = BLACK  # 黑棋永远先手
        move_count = 0
        move_history = []
        game_over = False
        winner = None
        player_move_count = 0
        skill_phase = SKILL_PHASE_IDLE
        active_skill_type = None
        skill_card_start_time = 0
        skill_removed_pos = None
        skill_extra_positions = []
        skill_extra_anim_index = 0
        skill_extra_anim_start = 0
        skill_big_stone_placed = False
        skill_glow_positions = set()
        removed_pos_anim_start = 0

    def get_player_color():
        """获取玩家的棋子颜色"""
        if player_side == SIDE_RANDOM:
            return BLACK  # 随机模式默认玩家执黑（在start_pve_game中已确定）
        return BLACK if player_side == SIDE_BLACK else WHITE

    def get_ai_color():
        """获取AI的棋子颜色"""
        return switch_player(get_player_color())

    def is_skill_round():
        """判断当前回合是否为玩家技能回合（仅玩家方可触发技能）"""
        # player_move_count 是玩家已落子数，下一手是 player_move_count + 1
        next_round = player_move_count + 1
        return next_round % SKILL_INTERVAL == 0 and next_round > 0

    def start_skill():
        """开始技能回合：随机选择技能并显示卡片"""
        nonlocal skill_phase, active_skill_type, skill_card_start_time
        nonlocal skill_removed_pos, skill_extra_positions
        nonlocal skill_extra_anim_index, skill_big_stone_placed
        nonlocal skill_glow_positions, removed_pos_anim_start

        active_skill_type = random.choice([SKILL_BIG_STONE, SKILL_REMOVE, SKILL_EXTRA_STONES])
        skill_phase = SKILL_PHASE_SHOW_CARD
        skill_card_start_time = time.time()
        skill_removed_pos = None
        skill_extra_positions = []
        skill_extra_anim_index = 0
        skill_big_stone_placed = False
        skill_glow_positions = set()
        removed_pos_anim_start = 0

    def process_normal_move(row, col):
        """处理普通落子（非技能回合）"""
        nonlocal move_count, current_player, game_over, winner
        nonlocal skill_glow_positions, skill_big_stone_placed
        nonlocal player_move_count

        board[row][col] = current_player
        move_count += 1
        if current_player == get_player_color():
            player_move_count += 1
        move_history.append((row, col, current_player, False))
        skill_glow_positions = set()
        skill_big_stone_placed = False

        if check_win(board, row, col, current_player):
            game_over = True
            winner = current_player
        else:
            current_player = switch_player(current_player)

    def process_skill_big_stone(row, col):
        """处理「这也是棋子？」大棋子落子"""
        nonlocal move_count, current_player, game_over, winner
        nonlocal skill_phase, skill_big_stone_placed
        nonlocal skill_glow_positions, active_skill_type
        nonlocal player_move_count

        if not can_place_big_stone(board, row, col):
            return False

        cells = place_big_stone(board, row, col, current_player)
        skill_big_stone_placed = True
        skill_glow_positions = set(cells)
        move_count += 1
        if current_player == get_player_color():
            player_move_count += 1
        move_history.append((row, col, current_player, True))  # 记录左上角位置

        if check_win_multi(board, current_player, cells):
            game_over = True
            winner = current_player
        else:
            current_player = switch_player(current_player)

        skill_phase = SKILL_PHASE_IDLE
        active_skill_type = None
        return True

    def process_skill_remove_phase1():
        """「落子有悔」第一阶段：移除对方棋子"""
        nonlocal skill_phase, skill_removed_pos, removed_pos_anim_start

        pieces = get_opponent_pieces(board, current_player)
        if pieces:
            r, c = random.choice(pieces)
            board[r][c] = EMPTY
            skill_removed_pos = (r, c)
            removed_pos_anim_start = time.time()
            skill_phase = SKILL_PHASE_REMOVE
        else:
            # 没有对方棋子，直接进入第二阶段
            skill_phase = SKILL_PHASE_WAIT_ACTION

    def process_skill_remove_phase2(row, col):
        """「落子有悔」第二阶段：正常落子"""
        nonlocal move_count, current_player, game_over, winner
        nonlocal skill_phase, skill_glow_positions, active_skill_type
        nonlocal player_move_count

        board[row][col] = current_player
        skill_glow_positions = {(row, col)}
        move_count += 1
        if current_player == get_player_color():
            player_move_count += 1
        move_history.append((row, col, current_player, True))

        if check_win(board, row, col, current_player):
            game_over = True
            winner = current_player
        else:
            current_player = switch_player(current_player)

        skill_phase = SKILL_PHASE_IDLE
        active_skill_type = None

    def process_skill_extra_stones(row, col):
        """「天下劫plus」：先落子，然后随机额外落子1-3颗"""
        nonlocal move_count, current_player, game_over, winner
        nonlocal skill_phase, skill_extra_positions
        nonlocal skill_extra_anim_index, skill_extra_anim_start
        nonlocal skill_glow_positions, active_skill_type
        nonlocal player_move_count

        # 先正常落子
        board[row][col] = current_player
        move_count += 1
        if current_player == get_player_color():
            player_move_count += 1
        move_history.append((row, col, current_player, True))
        skill_glow_positions = {(row, col)}

        if check_win(board, row, col, current_player):
            game_over = True
            winner = current_player
            skill_phase = SKILL_PHASE_IDLE
            return

        # 准备额外落子（随机1-3颗）
        empty = get_empty_cells(board)
        extra_count = min(random.randint(1, 3), len(empty))
        skill_extra_positions = random.sample(empty, extra_count)
        # 先不落在棋盘上，用动画逐帧展示
        skill_extra_anim_index = 0
        skill_extra_anim_start = time.time()
        skill_phase = SKILL_PHASE_EXTRA_ANIM

    def do_ai_turn():
        """AI 执行回合，根据难度调整策略"""
        nonlocal move_count, current_player, game_over, winner
        nonlocal skill_glow_positions

        time.sleep(0.3)

        ai_color = get_ai_color()
        player_color = get_player_color()

        if ai_difficulty == AI_EASY:
            # 幼儿模式：10%概率随机落子（放水）
            if random.random() < 0.10:
                empty = get_empty_cells(board)
                if empty:
                    row, col = random.choice(empty)
                    board[row][col] = ai_color
                    move_count += 1
                    move_history.append((row, col, ai_color, False))
                    skill_glow_positions = set()
                    if check_win(board, row, col, ai_color):
                        game_over = True
                        winner = ai_color
                    else:
                        current_player = player_color
                    return

        ai_pos = ai_move(board)
        if ai_pos is not None:
            row, col = ai_pos
            board[row][col] = ai_color
            move_count += 1
            move_history.append((row, col, ai_color, False))
            skill_glow_positions = set()

            if check_win(board, row, col, ai_color):
                game_over = True
                winner = ai_color
            else:
                current_player = player_color

    # ============================================================
    # 主循环
    # ============================================================
    running = True
    while running:
        now = time.time()
        mouse_x, mouse_y = pygame.mouse.get_pos()

        # ---- 技能动画自动推进 ----
        # 「落子有悔」移除动画结束后自动进入等待落子
        if skill_phase == SKILL_PHASE_REMOVE:
            if now - removed_pos_anim_start >= removed_pos_anim_duration:
                skill_phase = SKILL_PHASE_WAIT_ACTION

        # 技能卡片显示结束后进入等待操作
        if skill_phase == SKILL_PHASE_SHOW_CARD:
            if now - skill_card_start_time >= skill_card_duration:
                # 如果是「落子有悔」，自动执行移除
                if active_skill_type == SKILL_REMOVE:
                    process_skill_remove_phase1()
                else:
                    skill_phase = SKILL_PHASE_WAIT_ACTION

        # 「天下劫plus」额外落子动画
        if skill_phase == SKILL_PHASE_EXTRA_ANIM:
            if skill_extra_anim_index < len(skill_extra_positions):
                if now - skill_extra_anim_start >= skill_extra_anim_delay:
                    r, c = skill_extra_positions[skill_extra_anim_index]
                    board[r][c] = current_player  # 当前回合的玩家
                    skill_glow_positions.add((r, c))
                    skill_extra_anim_index += 1
                    skill_extra_anim_start = now

                    # 每落一个额外棋子就判断胜负
                    if check_win(board, r, c, current_player):
                        game_over = True
                        winner = current_player
                        skill_phase = SKILL_PHASE_IDLE
                        skill_extra_positions = []
            else:
                # 所有额外落子完成
                if not game_over:
                    current_player = switch_player(current_player)
                skill_phase = SKILL_PHASE_IDLE
                active_skill_type = None
                skill_extra_positions = []

        # ---- 事件处理 ----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_mode == MODE_PVE_SELECT:
                        game_mode = MODE_PVP
                    elif game_mode == MODE_PVE_SIDE_SELECT:
                        game_mode = MODE_PVE_SELECT  # 返回难度选择
                    else:
                        running = False
                elif event.key == pygame.K_r:
                    if game_mode not in (MODE_PVE_SELECT, MODE_PVE_SIDE_SELECT):
                        reset_game()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    # ---- 难度选择界面处理 ----
                    if game_mode == MODE_PVE_SELECT:
                        # 重新计算难度卡片位置
                        card_w = 240
                        card_gap = 30
                        total_w = card_w * 3 + card_gap * 2
                        start_x = (WINDOW_WIDTH - total_w) // 2
                        card_y = WINDOW_HEIGHT // 2 - 100
                        difficulties = [AI_EASY, AI_NORMAL, AI_HARD]
                        for i, diff in enumerate(difficulties):
                            cx = start_x + i * (card_w + card_gap)
                            rect = pygame.Rect(cx, card_y, card_w, 200)
                            if rect.collidepoint(mouse_x, mouse_y):
                                ai_difficulty = diff
                                game_mode = MODE_PVE_SIDE_SELECT  # 进入先后手选择
                                break
                        continue  # 不处理其他事件

                    # ---- 先后手选择界面处理 ----
                    if game_mode == MODE_PVE_SIDE_SELECT:
                        card_w = 240
                        card_gap = 30
                        total_w = card_w * 3 + card_gap * 2
                        start_x = (WINDOW_WIDTH - total_w) // 2
                        card_y = WINDOW_HEIGHT // 2 - 100
                        sides = [SIDE_BLACK, SIDE_WHITE, SIDE_RANDOM]
                        for i, side in enumerate(sides):
                            cx = start_x + i * (card_w + card_gap)
                            rect = pygame.Rect(cx, card_y, card_w, 200)
                            if rect.collidepoint(mouse_x, mouse_y):
                                if side == SIDE_RANDOM:
                                    player_side = random.choice([SIDE_BLACK, SIDE_WHITE])
                                else:
                                    player_side = side
                                game_mode = MODE_PVE
                                reset_game()
                                break
                        continue  # 不处理其他事件

                    btn_id = _get_button_clicked((mouse_x, mouse_y))

                    if btn_id == "restart":
                        reset_game()
                    elif btn_id == "mode":
                        if move_count == 0 or game_over:
                            if game_mode == MODE_PVP:
                                game_mode = MODE_PVE_SELECT  # 进入难度选择界面
                            else:
                                game_mode = MODE_PVP
                            reset_game()
                    elif btn_id == "quit":
                        running = False
                    elif btn_id == "undo" and not game_over:
                        # 反悔（仅在非技能进行中时）
                        if skill_phase == SKILL_PHASE_IDLE:
                            if game_mode == MODE_PVE and len(move_history) >= 2:
                                for _ in range(2):
                                    if move_history:
                                        r, c, p, is_skill = move_history.pop()
                                        if is_skill:
                                            # 技能棋子：大棋子需要清除4格
                                            if (r + 1 < BOARD_SIZE and c + 1 < BOARD_SIZE
                                                    and board[r][c] == p):
                                                # 清除2x2区域
                                                for dr in range(2):
                                                    for dc in range(2):
                                                        rr, cc = r + dr, c + dc
                                                        if 0 <= rr < BOARD_SIZE and 0 <= cc < BOARD_SIZE:
                                                            board[rr][cc] = EMPTY
                                            else:
                                                board[r][c] = EMPTY
                                        else:
                                            board[r][c] = EMPTY
                                move_count -= 2
                                player_move_count = max(0, player_move_count - 1)
                                current_player = get_player_color()
                                skill_big_stone_placed = False
                            elif game_mode == MODE_PVP:
                                if move_history:
                                    r, c, p, is_skill = move_history.pop()
                                    if is_skill:
                                        # 清除2x2大棋子区域
                                        if (r + 1 < BOARD_SIZE and c + 1 < BOARD_SIZE
                                                and board[r][c] == p):
                                            for dr in range(2):
                                                for dc in range(2):
                                                    rr, cc = r + dr, c + dc
                                                    if 0 <= rr < BOARD_SIZE and 0 <= cc < BOARD_SIZE:
                                                        board[rr][cc] = EMPTY
                                        else:
                                            board[r][c] = EMPTY
                                    else:
                                        board[r][c] = EMPTY
                                    move_count -= 1
                                    current_player = p
                                    if p == get_player_color():
                                        player_move_count = max(0, player_move_count - 1)
                                    skill_big_stone_placed = False
                            skill_glow_positions = set()

                    # ---- 棋盘点击（技能回合或普通回合） ----
                    if btn_id is not None:
                        continue  # 点击了按钮，不处理棋盘

                    if game_over:
                        continue

                    # 人机模式：只有玩家回合才响应鼠标点击
                    if game_mode == MODE_PVE and current_player == get_ai_color():
                        continue

                    # 正在播放动画中，不接受点击
                    if skill_phase in (SKILL_PHASE_REMOVE, SKILL_PHASE_EXTRA_ANIM):
                        continue

                    # ---- 技能回合处理 ----
                    if skill_phase == SKILL_PHASE_WAIT_ACTION and active_skill_type is not None:
                        col = round((mouse_x - MARGIN_X) / CELL_SIZE)
                        row = round((mouse_y - MARGIN_Y) / CELL_SIZE)

                        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
                            continue

                        if active_skill_type == SKILL_BIG_STONE:
                            if can_place_big_stone(board, row, col):
                                process_skill_big_stone(row, col)
                        elif active_skill_type == SKILL_REMOVE:
                            if board[row][col] == EMPTY:
                                process_skill_remove_phase2(row, col)
                        elif active_skill_type == SKILL_EXTRA_STONES:
                            if board[row][col] == EMPTY:
                                process_skill_extra_stones(row, col)
                        continue  # 技能回合处理完毕

                    # ---- 普通落子 ----
                    if skill_phase != SKILL_PHASE_IDLE:
                        continue

                    # 检查是否进入技能回合
                    if is_skill_round():
                        start_skill()
                        continue  # 先显示技能卡片，本次点击不落子

                    # 普通落子
                    col = round((mouse_x - MARGIN_X) / CELL_SIZE)
                    row = round((mouse_y - MARGIN_Y) / CELL_SIZE)

                    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
                        if board[row][col] == EMPTY:
                            process_normal_move(row, col)

        # ---- AI 落子（人机模式，AI回合，非技能进行中） ----
        # 注意：AI不会触发技能，只有玩家方有技能
        if (game_mode == MODE_PVE and current_player == get_ai_color()
                and not game_over and skill_phase == SKILL_PHASE_IDLE):
            do_ai_turn()

        # ---- 绘制画面 ----
        _draw_background(screen)

        # ---- 难度选择界面 ----
        if game_mode == MODE_PVE_SELECT:
            draw_difficulty_select(screen, (mouse_x, mouse_y))
            pygame.display.flip()
            clock.tick(60)
            continue

        # ---- 先后手选择界面 ----
        if game_mode == MODE_PVE_SIDE_SELECT:
            draw_side_select(screen, (mouse_x, mouse_y))
            pygame.display.flip()
            clock.tick(60)
            continue

        # 准备绘制参数
        draw_removed = skill_removed_pos if skill_phase == SKILL_PHASE_REMOVE else None

        # 额外落子动画中的棋子用 alpha 控制
        extra_anim = {}
        if skill_phase == SKILL_PHASE_EXTRA_ANIM:
            for i, (r, c) in enumerate(skill_extra_positions):
                if i < skill_extra_anim_index:
                    extra_anim[(r, c)] = 1.0  # 已落下的显示完整

        # 大棋子位置
        big_pos = None
        if skill_big_stone_placed and move_history:
            last_r, last_c, last_p, last_skill = move_history[-1]
            if last_skill and active_skill_type == SKILL_BIG_STONE:
                big_pos = (last_r, last_c, last_p)

        draw_board(screen, board,
                   skill_glow_positions=skill_glow_positions,
                   removed_pos=draw_removed,
                   extra_anim_positions=extra_anim,
                   big_stone_pos=big_pos)

        # 悬停预览（仅在等待操作时显示）
        if not game_over and skill_phase in (SKILL_PHASE_IDLE, SKILL_PHASE_WAIT_ACTION):
            can_show_preview = True
            if game_mode == MODE_PVE and current_player == get_ai_color():
                can_show_preview = False
            if skill_phase == SKILL_PHASE_WAIT_ACTION and active_skill_type == SKILL_BIG_STONE:
                draw_big_stone_preview(screen, board, mouse_x, mouse_y, current_player)
            elif can_show_preview:
                draw_hover_preview(screen, board, mouse_x, mouse_y, current_player)

        # 侧边面板
        is_skill = skill_phase != SKILL_PHASE_IDLE
        draw_sidebar(screen, current_player, move_count, game_mode, winner,
                     skill_round=is_skill, active_skill_type=active_skill_type,
                     ai_difficulty=ai_difficulty, player_side=player_side)

        # 技能卡片
        if skill_phase == SKILL_PHASE_SHOW_CARD and active_skill_type is not None:
            elapsed = now - skill_card_start_time
            # 淡入效果
            if elapsed < 0.3:
                card_alpha = elapsed / 0.3
            elif elapsed > skill_card_duration - 0.5:
                card_alpha = max(0, (skill_card_duration - elapsed) / 0.5)
            else:
                card_alpha = 1.0
            draw_skill_card(screen, active_skill_type, card_alpha)

        # 胜利横幅
        if winner is not None:
            draw_win_banner(screen, winner)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
