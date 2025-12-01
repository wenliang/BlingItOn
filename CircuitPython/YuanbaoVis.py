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
    
    def draw_yuanbao(self, bitmap, angle):
        """绘制任意角度旋转的元宝"""
        cx = self.visWidthHalf
        cy = self.visHeightHalf
        
        # 元宝参数
        top_width = 26
        bottom_width = 36
        height = 32
        
        # 预计算旋转矩阵
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        # 绘制元宝主体（梯形）
        top_y = -height // 2
        bottom_y = height // 2
        
        for y in range(top_y, bottom_y):
            progress = (y - top_y) / height
            current_width = top_width + (bottom_width - top_width) * progress
            
            # 选择颜色（渐变）
            if progress < 0.1:
                color = YUANBAO_BRIGHT_GOLD
            elif progress < 0.28:
                color = YUANBAO_GOLD
            elif progress < 0.55:
                color = YUANBAO_MID_GOLD
            elif progress < 0.75:
                color = YUANBAO_DARK_GOLD
            else:
                color = YUANBAO_SHADOW
            
            # 绘制水平线（然后旋转）
            half_w = int(current_width / 2)
            for x in range(-half_w, half_w + 1):
                # 旋转坐标
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                
                # 检查边界
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    # 添加侧面阴影效果（左侧暗，右侧亮）
                    if x < -half_w * 0.82 and progress > 0.25:
                        # 左边缘深阴影
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, YUANBAO_SHADOW)
                    elif x > half_w * 0.82 and progress < 0.45:
                        # 右边缘高光
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, YUANBAO_BRIGHT_GOLD)
                    else:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, color)
        
        # 绘制中间凹陷（元宝底部特征）
        indent_start_y = int(height * 0.2)
        indent_end_y = int(height * 0.5)
        indent_max_width = 22
        
        for y in range(indent_start_y, indent_end_y):
            progress = (y - indent_start_y) / (indent_end_y - indent_start_y)
            # 正弦曲线创建凹陷形状
            curve = math.sin(progress * math.pi)
            indent_width = int(indent_max_width * curve)
            
            half_indent = indent_width // 2
            for x in range(-half_indent, half_indent + 1):
                rx = int(x * cos_a - y * sin_a + cx)
                ry = int(x * sin_a + y * cos_a + cy)
                
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    # 凹陷中心最深
                    dist_from_center = abs(x) / max(half_indent, 1)
                    if dist_from_center < 0.4:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, YUANBAO_SHADOW)
                    elif dist_from_center < 0.7:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, YUANBAO_DARK_GOLD)
                    else:
                        bitmaptools.draw_circle(bitmap, rx, ry, 0, YUANBAO_MID_GOLD)
        
        # 绘制轮廓线
        # 左右边缘
        for y in range(top_y, bottom_y, 1):
            progress = (y - top_y) / height
            current_width = top_width + (bottom_width - top_width) * progress
            half_w = int(current_width / 2)
            
            # 左边缘
            rx_l = int(-half_w * cos_a - y * sin_a + cx)
            ry_l = int(-half_w * sin_a + y * cos_a + cy)
            if 0 <= rx_l < self.visWidth and 0 <= ry_l < self.visHeight:
                bitmaptools.draw_circle(bitmap, rx_l, ry_l, 0, OUTLINE_COLOR)
            
            # 右边缘
            rx_r = int(half_w * cos_a - y * sin_a + cx)
            ry_r = int(half_w * sin_a + y * cos_a + cy)
            if 0 <= rx_r < self.visWidth and 0 <= ry_r < self.visHeight:
                bitmaptools.draw_circle(bitmap, rx_r, ry_r, 0, OUTLINE_COLOR)
        
        # 顶部边缘
        for x in range(-top_width // 2, top_width // 2 + 1):
            rx_t = int(x * cos_a - top_y * sin_a + cx)
            ry_t = int(x * sin_a + top_y * cos_a + cy)
            if 0 <= rx_t < self.visWidth and 0 <= ry_t < self.visHeight:
                bitmaptools.draw_circle(bitmap, rx_t, ry_t, 0, OUTLINE_COLOR)
        
        # 底部边缘
        for x in range(-bottom_width // 2, bottom_width // 2 + 1):
            rx_b = int(x * cos_a - bottom_y * sin_a + cx)
            ry_b = int(x * sin_a + bottom_y * cos_a + cy)
            if 0 <= rx_b < self.visWidth and 0 <= ry_b < self.visHeight:
                bitmaptools.draw_circle(bitmap, rx_b, ry_b, 0, OUTLINE_COLOR)
        
        # 添加装饰性的纹理线条（横纹）
        texture_lines = [
            int(height * -0.35),
            int(height * -0.25),
            int(height * -0.15),
        ]
        
        for ty in texture_lines:
            progress = (ty - top_y) / height
            current_width = top_width + (bottom_width - top_width) * progress
            half_w = int(current_width / 2)
            
            # 绘制短横线装饰
            for x in range(-half_w + 4, half_w - 3, 3):
                rx = int(x * cos_a - ty * sin_a + cx)
                ry = int(x * sin_a + ty * cos_a + cy)
                if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
                    bitmaptools.draw_circle(bitmap, rx, ry, 0, YUANBAO_DARK_GOLD)
    
    def update(self, delta, bitmap, accel):
        """每帧更新函数"""
        # 1. 填充背景色
        bitmap.fill(BG_LIGHT_RED)
        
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
        
        # 4. 绘制旋转后的元宝
        self.draw_yuanbao(bitmap, self.current_rotation)
