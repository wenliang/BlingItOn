import bitmaptools
import math
import random

# 颜色定义 (RGB565格式) - 灯笼配色
BG_DARK_BLUE = 0x0800      # 深蓝背景色 (更暗的夜空)
LANTERN_RED = 0xF800       # 灯笼红色 (主体)
LANTERN_BRIGHT_RED = 0xF820  # 高光红
LANTERN_DARK_RED = 0xC000  # 阴影红
GOLD_BRIGHT = 0xFFE0       # 金色装饰 (亮)
GOLD_MID = 0xFE60          # 金色中间
GOLD_DARK = 0xBC40         # 金色暗
TASSEL_YELLOW = 0xFFE0     # 流苏黄色

# 烟花颜色
FIREWORK_COLORS = [
    0xFFE0,  # 黄色
    0xF800,  # 红色
    0xFFE0,  # 亮金
    0xF81F,  # 粉色/紫色
    0xFFFF,  # 白色
]

class LanternVis:
    visWidth = 64
    visHeight = 64
    visWidthHalf = 32
    visHeightHalf = 32
    
    current_rotation = 0.0  # 当前旋转角度（弧度）
    target_rotation = 0.0   # 目标旋转角度（弧度）
    fireworks = []  # 烟花列表 [{x, y, age, lifetime, color, particles}]
    next_firework_time = 0  # 下一个烟花生成时间
    breath_time = 0  # 呼吸效果时间累计
    
    def __init__(self, WIDTH, HEIGHT):
        self.visWidth = WIDTH
        self.visHeight = HEIGHT
        self.visWidthHalf = WIDTH // 2
        self.visHeightHalf = HEIGHT // 2
        self.fireworks = []
        self.next_firework_time = 0
        print(f"LanternVis initialized - Width {WIDTH}, Height {HEIGHT}")
    
    def reset(self):
        """重置可视化状态"""
        self.current_rotation = 0
        self.target_rotation = 0
        print("LanternVis reset")
    
    def adjust_brightness(self, color, factor):
        """
        调整RGB565颜色的亮度
        factor: 0.0-1.0, 1.0为原始亮度
        """
        # 提取RGB分量
        r = (color >> 11) & 0x1F
        g = (color >> 5) & 0x3F
        b = color & 0x1F
        
        # 调整亮度
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
        
        # 重新组合
        return (r << 11) | (g << 5) | b
    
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
    
    def create_firework(self):
        """创建一个新烟花"""
        firework = {
            'x': random.randint(5, self.visWidth - 5),
            'y': random.randint(5, self.visHeight - 5),
            'age': 0,
            'lifetime': random.uniform(0.3, 0.6),  # 0.3-0.6秒生命周期
            'color': random.choice(FIREWORK_COLORS),
            'particles': []  # 粒子列表
        }
        
        # 生成粒子（向外发散）
        num_particles = random.randint(8, 12)
        for i in range(num_particles):
            angle = (i / num_particles) * 2 * math.pi
            speed = random.uniform(15, 25)  # 像素/秒
            firework['particles'].append({
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'x': 0,  # 相对中心的偏移
                'y': 0
            })
        
        return firework
    
    def update_fireworks(self, delta):
        """更新烟花状态"""
        # 更新现有烟花
        for firework in self.fireworks[:]:
            firework['age'] += delta
            
            # 更新粒子位置
            for particle in firework['particles']:
                particle['x'] += particle['vx'] * delta
                particle['y'] += particle['vy'] * delta
            
            # 删除过期烟花
            if firework['age'] > firework['lifetime']:
                self.fireworks.remove(firework)
        
        # 生成新烟花（保持0-3个同时存在）
        self.next_firework_time -= delta
        if self.next_firework_time <= 0:
            # 随机决定是否生成，根据当前数量调整概率
            current_count = len(self.fireworks)
            if current_count < 3:  # 最多3个
                # 数量越少，生成概率越高
                chance = 1.0 if current_count == 0 else 0.7
                if random.random() < chance:
                    self.fireworks.append(self.create_firework())
            self.next_firework_time = random.uniform(0.3, 0.8)  # 更短的间隔
    
    def draw_fireworks(self, bitmap):
        """绘制所有烟花"""
        for firework in self.fireworks:
            progress = firework['age'] / firework['lifetime']
            
            # 渐隐效果（越接近结束越淡）
            if progress > 0.7:  # 最后30%时间开始淡出
                fade = (1.0 - progress) / 0.3
                if fade < 0.3:  # 太淡就不画了
                    continue
            
            cx = firework['x']
            cy = firework['y']
            color = firework['color']
            
            # 绘制每个粒子
            for particle in firework['particles']:
                px = int(cx + particle['x'])
                py = int(cy + particle['y'])
                
                # 边界检查
                if 0 <= px < self.visWidth and 0 <= py < self.visHeight:
                    bitmaptools.draw_circle(bitmap, px, py, 0, color)
    
    def draw_lantern(self, bitmap, angle, brightness=1.0):
        """
        绘制任意角度旋转的灯笼
        brightness: 呼吸效果亮度 (0.7-1.0)
        """
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        # 灯笼参数
        lantern_width = 34   # 灯笼最大宽度 (增大)
        lantern_height = 38  # 灯笼高度 (增大)
        top_cap_height = 3   # 顶部盖子高度
        tassel_length = 8    # 流苏长度
        
        # 预计算旋转矩阵
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        # === 1. 绘制底部黄色小圈圈 (上下颇倒) ===
        ring_y = lantern_height // 2 + 4  # 变为正值，移到底部
        ring_radius = 3
        # 绘制圆形轮廓
        for angle_step in range(0, 360, 30):
            angle_rad = angle_step * math.pi / 180
            rx_offset = int(ring_radius * math.cos(angle_rad))
            ry_offset = int(ring_radius * math.sin(angle_rad))
            
            rx = int(rx_offset * cos_a - (ring_y + ry_offset) * sin_a + cx)
            ry = int(rx_offset * sin_a + (ring_y + ry_offset) * cos_a + cy)
            
            if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_BRIGHT)
        
        # === 2. 绘制底部盖子 (上下颇倒) ===
        cap_start = lantern_height // 2  # 变为正值
        cap_end = lantern_height // 2 + top_cap_height
        for y in range(cap_start, cap_end):
            cap_width = 12
            half_w = cap_width // 2
            for x in range(-half_w, half_w + 1):
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_MID)
        
        # === 3. 绘制灯笼主体（椭圆形）===
        body_top = -lantern_height // 2  # 保持不变
        body_bottom = lantern_height // 2
        
        for y in range(body_top, body_bottom):
            # 计算椭圆形宽度（中间宽，两端窄）
            progress = (y - body_top) / (body_bottom - body_top)
            # 使用抛物线曲线创建更圆润的椭圆（顶部和底部不尖）
            # width_factor 在 progress=0.5 时为1，在两端为0
            width_factor = 1 - 4 * (progress - 0.5) ** 2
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
                    
                    # 应用呼吸效果亮度
                    color = self.adjust_brightness(color, brightness)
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
        
        # === 5. 绘制顶部流苏 (上下颇倒) ===
        tassel_start = -lantern_height // 2  # 变为负值，移到顶部
        tassel_end = tassel_start - tassel_length  # 向上延伸
        
        # 中间主流苏
        for y in range(tassel_end, tassel_start):
            progress = (y - tassel_start) / tassel_length
            # 流苏宽度逐渐变窄
            tassel_width = int(2 * (1 - progress * 0.7))
            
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
        
        # 左右侧流苏（分散开）
        for side in [-10, -6, 6, 10]:  # 增加间距和数量
            for y in range(tassel_end + 2, tassel_start):
                progress = (y - tassel_start) / (tassel_length - 2)
                tassel_width = int(1 * (1 - progress * 0.6))  # 稍微细一点
                
                for x in range(side - tassel_width, side + tassel_width + 1):
                    rx = int(x * cos_a - y * sin_a + cx)
                    ry = int(x * sin_a + y * cos_a + cy)
                    if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, GOLD_DARK)
    
    def update(self, delta, bitmap, accel):
        """每帧更新函数"""
        # 1. 填充背景色（深蓝夜空）
        bitmap.fill(BG_DARK_BLUE)
        
        # 2. 更新和绘制烟花（在灯笼之前）
        self.update_fireworks(delta)
        self.draw_fireworks(bitmap)
        
        # 3. 根据加速度计确定目标旋转角度
        self.target_rotation = self.get_gravity_angle(accel)
        
        # 4. 平滑过渡到目标角度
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
        
        # 5. 计算呼吸效果亮度
        self.breath_time += delta
        # 使用正弦波创建呼吸效果 (2秒一个周期)
        breath_cycle = 2.0  # 秒
        brightness = 0.75 + 0.25 * math.sin(self.breath_time * 2 * math.pi / breath_cycle)
        # brightness 范围: 0.75 - 1.0
        
        # 6. 绘制旋转后的灯笼（带呼吸效果）
        self.draw_lantern(bitmap, self.current_rotation, brightness)
