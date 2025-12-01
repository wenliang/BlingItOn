import bitmaptools
import math

# 颜色定义 (RGB565格式) - 灯笼配色
BG_DARK_BLUE = 0x1800      # 深蓝背景色 (夜空感)
LANTERN_RED = 0xF800       # 灯笼红色 (主体)
LANTERN_BRIGHT_RED = 0xF820  # 高光红
LANTERN_DARK_RED = 0xC000  # 阴影红
GOLD_BRIGHT = 0xFFE0       # 金色装饰 (亮)
GOLD_MID = 0xFE60          # 金色中间
GOLD_DARK = 0xBC40         # 金色暗
TASSEL_YELLOW = 0xFFE0     # 流苏黄色

class YuanbaoVis:
    visWidth = 64
    visHeight = 64
    visWidthHalf = 32
    visHeightHalf = 32
    
    current_rotation = 0.0  # 当前旋转角度（弧度）
    target_rotation = 0.0   # 目标旋转角度（弧度）
    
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
        返回应该旋转的角度（任意角度，弧度制）
        """
        # 计算XY平面的角度
        angle_rad = math.atan2(accel[1], accel[0])
        
        # 逆时针旋转90度修正（加上π/2）
        angle_rad += math.pi / 2
        
        # 标准化到 -π 到 π 范围
        while angle_rad > math.pi:
            angle_rad -= 2 * math.pi
        while angle_rad < -math.pi:
            angle_rad += 2 * math.pi
        
        return angle_rad
    
    def draw_lantern(self, bitmap, angle):
        """绘制任意角度旋转的灯笼"""
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        # 灯笼参数
        lantern_width = 28   # 灯笼最大宽度
        lantern_height = 32  # 灯笼高度
        top_cap_height = 3   # 顶部盖子高度
        tassel_length = 8    # 流苏长度
        
        # 预计算旋转矩阵
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        # === 1. 绘制顶部挂环 ===
        hook_y = -lantern_height // 2 - 5
        for dy in range(3):
            y = hook_y + dy
            for x in range(-2, 3):
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_BRIGHT)
        
        # === 2. 绘制顶部盖子 ===
        cap_start = -lantern_height // 2 - top_cap_height
        cap_end = -lantern_height // 2
        for y in range(cap_start, cap_end):
            cap_width = 12
            half_w = cap_width // 2
            for x in range(-half_w, half_w + 1):
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_MID)
        
        # === 3. 绘制灯笼主体（椭圆形）===
        body_top = -lantern_height // 2
        body_bottom = lantern_height // 2
        
        for y in range(body_top, body_bottom):
            # 计算椭圆形宽度（中间宽，两端窄）
            progress = (y - body_top) / (body_bottom - body_top)
            # 使用正弦曲线创建椭圆
            width_factor = math.sin(progress * math.pi)
            current_width = int(lantern_width * width_factor)
            
            # 选择红色渐变（左暗右亮）
            half_w = current_width // 2
            for x in range(-half_w, half_w + 1):
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    # 根据X位置选择颜色（立体感）
                    x_ratio = abs(x) / max(half_w, 1)
                    if x < -half_w * 0.7:
                        color = LANTERN_DARK_RED
                    elif x > half_w * 0.7:
                        color = LANTERN_BRIGHT_RED
                    else:
                        color = LANTERN_RED
                    
                    bitmaptools.draw_circle(bitmap, rx, ry, 0, color)
        
        # === 4. 绘制金色装饰条 ===
        decoration_lines = [
            -lantern_height // 2 + 4,   # 顶部
            0,                           # 中间
            lantern_height // 2 - 4,    # 底部
        ]
        
        for dy in decoration_lines:
            progress = (dy - body_top) / (body_bottom - body_top)
            width_factor = math.sin(progress * math.pi)
            deco_width = int(lantern_width * width_factor)
            half_w = deco_width // 2
            
            # 绘制两条平行线
            for offset in [-1, 1]:
                y = dy + offset
                for x in range(-half_w, half_w + 1):
                    rx = int(x * cos_a - y * sin_a + cx)
                    ry = int(x * sin_a + y * cos_a + cy)
                    if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_BRIGHT)
        
        # === 5. 绘制底部流苏 ===
        tassel_start = lantern_height // 2
        tassel_end = tassel_start + tassel_length
        
        # 中间主流苏
        for y in range(tassel_start, tassel_end):
            progress = (y - tassel_start) / tassel_length
            # 流苏宽度逐渐变窄
            tassel_width = int(3 * (1 - progress * 0.7))
            
            for x in range(-tassel_width, tassel_width + 1):
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    # 渐变颜色
                    if progress < 0.5:
                        color = GOLD_BRIGHT
                    else:
                        color = GOLD_MID
                    bitmaptools.draw_circle(bitmap, rx, ry, 0, color)
        
        # 左右侧流苏
        for side in [-5, 5]:
            for y in range(tassel_start, tassel_end - 2):
                progress = (y - tassel_start) / (tassel_length - 2)
                tassel_width = int(2 * (1 - progress * 0.8))
                
                for x in range(side - tassel_width, side + tassel_width + 1):
                    rx = int(x * cos_a - y * sin_a + cx)
                    ry = int(x * sin_a + y * cos_a + cy)
                    if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_DARK)
    
    def update(self, delta, bitmap, accel):
        """每帧更新函数"""
        # 1. 填充背景色（深蓝夜空）
        bitmap.fill(BG_DARK_BLUE)
        
        # 2. 根据加速度计确定目标旋转角度
        self.target_rotation = self.get_gravity_angle(accel)
        
        # 3. 平滑过渡到目标角度
        rotation_speed = 6.0  # 每秒旋转速度（弧度）
        angle_diff = self.target_rotation - self.current_rotation
        
        # 处理角度跨越 -π 到 π 的边界（选择最短路径）
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        
        # 平滑过渡
        max_rotation = rotation_speed * delta
        if abs(angle_diff) < max_rotation:
            self.current_rotation = self.target_rotation
        else:
            if angle_diff > 0:
                self.current_rotation += max_rotation
            else:
                self.current_rotation -= max_rotation
        
        # 标准化角度
        while self.current_rotation > math.pi:
            self.current_rotation -= 2 * math.pi
        while self.current_rotation < -math.pi:
            self.current_rotation += 2 * math.pi
        
        # 4. 绘制旋转后的灯笼
        self.draw_lantern(bitmap, self.current_rotation)
