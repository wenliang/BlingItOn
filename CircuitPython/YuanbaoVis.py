import bitmaptools
import math

# 颜色定义 (RGB565格式)
BG_LIGHT_RED = 0x3000      # 微红背景色 (更暗的红)
YUANBAO_GOLD = 0xFE60      # 元宝金黄色 (主色)
YUANBAO_BRIGHT_GOLD = 0xFFE0  # 元宝高光色 (亮金)
YUANBAO_MID_GOLD = 0xDD40  # 元宝中间色
YUANBAO_DARK_GOLD = 0xBC40 # 元宝阴影色 (深金色)
YUANBAO_SHADOW = 0x8A20    # 元宝深阴影
OUTLINE_COLOR = 0x4200     # 轮廓色 (深棕)

class YuanbaoVis:
    visWidth = 64
    visHeight = 64
    visWidthHalf = 32
    visHeightHalf = 32
    
    current_rotation = 0  # 当前旋转角度 (0, 90, 180, 270)
    target_rotation = 0   # 目标旋转角度
    
    def __init__(self, WIDTH, HEIGHT):
        self.visWidth = WIDTH
        self.visHeight = HEIGHT
        self.visWidthHalf = WIDTH // 2
        self.visHeightHalf = HEIGHT // 2
        print(f"YuanbaoVis initialized - Width {WIDTH}, Height {HEIGHT}")
    
    def reset(self):
        """重置可视化状态"""
        self.current_rotation = 0
        self.target_rotation = 0
        print("YuanbaoVis reset")
    
    def get_gravity_angle(self, accel):
        """
        根据加速度计数据计算重力方向
        返回应该旋转的角度: 0, 90, 180, 270
        """
        # 计算XY平面的角度
        angle_rad = math.atan2(accel[1], accel[0])
        angle_deg = angle_rad * 180 / math.pi
        
        # 量化到4个方向，添加滞后避免抖动
        # 根据角度范围确定旋转
        if -45 < angle_deg <= 45:
            return 0
        elif 45 < angle_deg <= 135:
            return 90
        elif angle_deg > 135 or angle_deg <= -135:
            return 180
        else:
            return 270
    
    def draw_yuanbao_0(self, bitmap):
        """绘制0度方向的元宝（正向）"""
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        # 元宝主体轮廓坐标（梯形设计）
        top_width = 22
        bottom_width = 32
        height = 28
        
        top_y = cy - height // 2
        bottom_y = cy + height // 2
        
        # 绘制元宝主体（带渐变和立体感）
        for y in range(top_y, bottom_y):
            progress = (y - top_y) / height
            current_width = top_width + (bottom_width - top_width) * progress
            left_x = int(cx - current_width / 2)
            right_x = int(cx + current_width / 2)
            
            if left_x >= right_x:
                continue
            
            # 根据位置选择颜色（创建立体感）
            if progress < 0.15:  # 顶部高光
                color = YUANBAO_BRIGHT_GOLD
            elif progress < 0.35:  # 上部
                color = YUANBAO_GOLD
            elif progress < 0.6:  # 中部
                color = YUANBAO_MID_GOLD
            elif progress < 0.8:  # 下部
                color = YUANBAO_DARK_GOLD
            else:  # 底部阴影
                color = YUANBAO_SHADOW
            
            # 绘制主体
            bitmaptools.draw_line(bitmap, left_x, y, right_x, y, color)
            
            # 添加左右侧面阴影（增强立体感）
            shadow_width = max(2, int(current_width * 0.08))
            # 左侧阴影
            for i in range(shadow_width):
                shadow_x = left_x + i
                if shadow_x < right_x:
                    if progress > 0.3:  # 只在中下部添加阴影
                        bitmaptools.draw_circle(bitmap, shadow_x, y, 0, YUANBAO_SHADOW)
            # 右侧高光
            for i in range(shadow_width):
                highlight_x = right_x - i - 1
                if highlight_x > left_x and progress < 0.5:
                    bitmaptools.draw_circle(bitmap, highlight_x, y, 0, YUANBAO_BRIGHT_GOLD)
        
        # 绘制中间的凹陷（元宝特征）
        indent_y = cy + 5
        indent_width = 18
        indent_height = 10
        indent_depth = 6
        
        for y in range(indent_y, min(indent_y + indent_height, bottom_y)):
            progress = (y - indent_y) / indent_height
            # 凹陷形状：中间宽，两端窄
            curve = math.sin(progress * math.pi)
            current_indent = int(indent_width * curve)
            
            left_indent_x = cx - current_indent // 2
            right_indent_x = cx + current_indent // 2
            
            # 填充凹陷区域为深色
            if left_indent_x < right_indent_x:
                for x in range(left_indent_x, right_indent_x):
                    dist_from_center = abs(x - cx)
                    if dist_from_center < indent_depth:
                        bitmaptools.draw_circle(bitmap, x, y, 0, YUANBAO_SHADOW)
                    else:
                        bitmaptools.draw_circle(bitmap, x, y, 0, YUANBAO_DARK_GOLD)
        
        # 绘制轮廓线（更精细）
        for y in range(top_y, bottom_y):
            progress = (y - top_y) / height
            current_width = top_width + (bottom_width - top_width) * progress
            left_x = int(cx - current_width / 2)
            right_x = int(cx + current_width / 2)
            
            # 左右边缘
            bitmaptools.draw_circle(bitmap, left_x, y, 0, OUTLINE_COLOR)
            bitmaptools.draw_circle(bitmap, right_x, y, 0, OUTLINE_COLOR)
        
        # 顶部和底部线
        bitmaptools.draw_line(bitmap, cx - top_width // 2, top_y, cx + top_width // 2, top_y, OUTLINE_COLOR)
        bitmaptools.draw_line(bitmap, cx - bottom_width // 2, bottom_y, cx + bottom_width // 2, bottom_y, OUTLINE_COLOR)
        
        # 绘制福字
        self.draw_fu_character(bitmap, cx, cy - 4)
    
    def draw_fu_character(self, bitmap, cx, cy):
        """绘制简化的'福'字"""
        # 用红色绘制简单的福字图案
        CHAR_COLOR = 0xF800  # 红色
        
        # 简化的福字像素图案 (7x7)
        fu_pattern = [
            [1, 1, 1, 1, 1, 1, 1],
            [0, 0, 1, 0, 1, 0, 0],
            [1, 1, 1, 1, 1, 1, 1],
            [0, 1, 0, 1, 0, 1, 0],
            [1, 1, 1, 1, 1, 1, 1],
            [0, 1, 0, 0, 0, 1, 0],
            [0, 1, 0, 0, 0, 1, 0],
        ]
        
        start_x = cx - 3
        start_y = cy - 3
        
        for y in range(7):
            for x in range(7):
                if fu_pattern[y][x] == 1:
                    px = start_x + x
                    py = start_y + y
                    if 0 <= px < self.visWidth and 0 <= py < self.visHeight:
                        bitmaptools.draw_circle(bitmap, px, py, 0, CHAR_COLOR)
    
    def rotate_point(self, x, y, cx, cy, angle):
        """旋转点坐标"""
        if angle == 0:
            return x, y
        elif angle == 90:
            return cy + (y - cy), cx - (x - cx)
        elif angle == 180:
            return 2 * cx - x, 2 * cy - y
        elif angle == 270:
            return cy - (y - cy), cx + (x - cx)
        return x, y
    
    def draw_yuanbao_rotated(self, bitmap, rotation):
        """绘制旋转后的元宝"""
        # 为了简化，我们先绘制在临时位置，然后旋转坐标
        # 但在CircuitPython中，直接旋转绘制更高效
        
        if rotation == 0:
            self.draw_yuanbao_0(bitmap)
        elif rotation == 90:
            # 90度旋转：交换x和y，翻转x
            self.draw_yuanbao_90(bitmap)
        elif rotation == 180:
            # 180度旋转
            self.draw_yuanbao_180(bitmap)
        elif rotation == 270:
            # 270度旋转
            self.draw_yuanbao_270(bitmap)
    
    def draw_yuanbao_90(self, bitmap):
        """绘制90度旋转的元宝"""
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        top_width = 22
        bottom_width = 32
        height = 28
        
        left_x = cx - height // 2
        right_x = cx + height // 2
        
        # 90度旋转：横向绘制
        for x in range(left_x, right_x):
            progress = (x - left_x) / height
            current_width = top_width + (bottom_width - top_width) * progress
            top_y = int(cy - current_width / 2)
            bottom_y = int(cy + current_width / 2)
            
            if top_y >= bottom_y:
                continue
            
            # 渐变色
            if progress < 0.15:
                color = YUANBAO_BRIGHT_GOLD
            elif progress < 0.35:
                color = YUANBAO_GOLD
            elif progress < 0.6:
                color = YUANBAO_MID_GOLD
            elif progress < 0.8:
                color = YUANBAO_DARK_GOLD
            else:
                color = YUANBAO_SHADOW
            
            bitmaptools.draw_line(bitmap, x, top_y, x, bottom_y, color)
        
        # 绘制轮廓
        for x in range(left_x, right_x):
            progress = (x - left_x) / height
            current_width = top_width + (bottom_width - top_width) * progress
            top_y = int(cy - current_width / 2)
            bottom_y = int(cy + current_width / 2)
            bitmaptools.draw_circle(bitmap, x, top_y, 0, OUTLINE_COLOR)
            bitmaptools.draw_circle(bitmap, x, bottom_y, 0, OUTLINE_COLOR)
        
        self.draw_fu_character_rotated(bitmap, cx + 4, cy, 90)
    
    def draw_yuanbao_180(self, bitmap):
        """绘制180度旋转的元宝"""
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        top_width = 22
        bottom_width = 32
        height = 28
        
        top_y = cy - height // 2
        bottom_y = cy + height // 2
        
        # 180度旋转：颜色渐变反向
        for y in range(top_y, bottom_y):
            progress = (y - top_y) / height
            current_width = bottom_width - (bottom_width - top_width) * progress  # 反向宽度
            left_x = int(cx - current_width / 2)
            right_x = int(cx + current_width / 2)
            
            if left_x >= right_x:
                continue
            
            # 反向渐变色
            if progress < 0.2:
                color = YUANBAO_SHADOW
            elif progress < 0.4:
                color = YUANBAO_DARK_GOLD
            elif progress < 0.65:
                color = YUANBAO_MID_GOLD
            elif progress < 0.85:
                color = YUANBAO_GOLD
            else:
                color = YUANBAO_BRIGHT_GOLD
            
            bitmaptools.draw_line(bitmap, left_x, y, right_x, y, color)
        
        # 绘制轮廓
        for y in range(top_y, bottom_y):
            progress = (y - top_y) / height
            current_width = bottom_width - (bottom_width - top_width) * progress
            left_x = int(cx - current_width / 2)
            right_x = int(cx + current_width / 2)
            bitmaptools.draw_circle(bitmap, left_x, y, 0, OUTLINE_COLOR)
            bitmaptools.draw_circle(bitmap, right_x, y, 0, OUTLINE_COLOR)
        
        self.draw_fu_character_rotated(bitmap, cx, cy + 4, 180)
    
    def draw_yuanbao_270(self, bitmap):
        """绘制270度旋转的元宝"""
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        top_width = 22
        bottom_width = 32
        height = 28
        
        left_x = cx - height // 2
        right_x = cx + height // 2
        
        # 270度旋转：横向绘制，反向渐变
        for x in range(left_x, right_x):
            progress = 1 - (x - left_x) / height  # 反向进度
            current_width = top_width + (bottom_width - top_width) * progress
            top_y = int(cy - current_width / 2)
            bottom_y = int(cy + current_width / 2)
            
            if top_y >= bottom_y:
                continue
            
            # 反向渐变色
            if progress < 0.2:
                color = YUANBAO_SHADOW
            elif progress < 0.4:
                color = YUANBAO_DARK_GOLD
            elif progress < 0.65:
                color = YUANBAO_MID_GOLD
            elif progress < 0.85:
                color = YUANBAO_GOLD
            else:
                color = YUANBAO_BRIGHT_GOLD
            
            bitmaptools.draw_line(bitmap, x, top_y, x, bottom_y, color)
        
        # 绘制轮廓
        for x in range(left_x, right_x):
            progress = 1 - (x - left_x) / height
            current_width = top_width + (bottom_width - top_width) * progress
            top_y = int(cy - current_width / 2)
            bottom_y = int(cy + current_width / 2)
            bitmaptools.draw_circle(bitmap, x, top_y, 0, OUTLINE_COLOR)
            bitmaptools.draw_circle(bitmap, x, bottom_y, 0, OUTLINE_COLOR)
        
        self.draw_fu_character_rotated(bitmap, cx - 4, cy, 270)
    
    def draw_fu_character_rotated(self, bitmap, cx, cy, rotation):
        """绘制旋转后的福字"""
        CHAR_COLOR = 0xF800
        
        fu_pattern = [
            [1, 1, 1, 1, 1, 1, 1],
            [0, 0, 1, 0, 1, 0, 0],
            [1, 1, 1, 1, 1, 1, 1],
            [0, 1, 0, 1, 0, 1, 0],
            [1, 1, 1, 1, 1, 1, 1],
            [0, 1, 0, 0, 0, 1, 0],
            [0, 1, 0, 0, 0, 1, 0],
        ]
        
        for y in range(7):
            for x in range(7):
                if fu_pattern[y][x] == 1:
                    # 计算相对于中心的偏移
                    offset_x = x - 3
                    offset_y = y - 3
                    
                    # 根据旋转角度调整
                    if rotation == 0:
                        px = cx + offset_x
                        py = cy + offset_y
                    elif rotation == 90:
                        px = cx - offset_y
                        py = cy + offset_x
                    elif rotation == 180:
                        px = cx - offset_x
                        py = cy - offset_y
                    elif rotation == 270:
                        px = cx + offset_y
                        py = cy - offset_x
                    
                    if 0 <= px < self.visWidth and 0 <= py < self.visHeight:
                        bitmaptools.draw_circle(bitmap, px, py, 0, CHAR_COLOR)
    
    def update(self, delta, bitmap, accel):
        """每帧更新函数"""
        # 1. 填充背景色
        bitmap.fill(BG_LIGHT_RED)
        
        # 2. 根据加速度计确定目标旋转角度
        self.target_rotation = self.get_gravity_angle(accel)
        
        # 3. 平滑过渡到目标角度（简化版：直接跳转）
        # 可以后续添加平滑过渡动画
        self.current_rotation = self.target_rotation
        
        # 4. 绘制旋转后的元宝
        self.draw_yuanbao_rotated(bitmap, self.current_rotation)
