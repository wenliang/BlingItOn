# 中国灯笼显示方案开发记录 🏮

## 项目概述
在64x64 RGB LED矩阵上显示中国红灯笼，带有重力感应旋转功能。
- **最初设计**：元宝（金色）
- **最终实现**：灯笼（红色+金色装饰）
- **核心功能**：任意角度平滑旋转，根据重力方向自动调整
- **视觉效果**：深蓝夜空背景，营造节日氛围

## 项目状态：✅ 已完成

**最终文件**：`LanternVis.py` (原名 `YuanbaoVis.py`)

---

## 开发历程

### 第1阶段：元宝基础实现 ✅
**目标**：创建元宝图案并实现90度步进旋转

**完成内容：**
- 创建 `YuanbaoVis.py` 基础类结构
- 实现梯形元宝设计（上窄下宽）
- 添加简化的福字图案
- 实现 0°/90°/180°/270° 四个方向的独立绘制函数
- 重力感应检测，量化到90度步进

**颜色方案：**
- 背景：微红 `0x3000`
- 主体：金黄 `0xFE60`
- 高光：亮金 `0xFFE0`
- 轮廓：深棕 `0x4200`

**问题：**
1. 元宝形状不够精细（看起来像梯形）
2. 90度步进不够平滑，缺乏惊艳效果
3. 重力方向偏移90度

---

### 第2阶段：任意角度旋转 ✅
**目标**：实现平滑的任意角度旋转

**技术方案：旋转矩阵**
```python
# 对每个像素坐标进行旋转变换
rx = x * cos(α) - y * sin(α) + cx
ry = x * sin(α) + y * cos(α) + cy
```

**完成内容：**
- 重写 `draw_yuanbao()` 为单一函数，接受任意角度参数
- 实现平滑过渡动画（每秒6弧度旋转速度）
- 修正重力方向偏移（加上π/2）
- 删除旧的90度步进代码（从500+行减少到230行）

**技术挑战：**
- **角度边界处理**：角度跨越 -π 到 π 边界时需要选择最短旋转路径
- **性能优化**：每个像素都需要旋转计算，预计算 `cos(α)` 和 `sin(α)` 提高性能

**代码优化：**
```python
# 平滑过渡逻辑
angle_diff = target_rotation - current_rotation

# 处理角度跨越边界（选择最短路径）
while angle_diff > math.pi:
    angle_diff -= 2 * math.pi
while angle_diff < -math.pi:
    angle_diff += 2 * math.pi

# 渐进式旋转
max_rotation = rotation_speed * delta
if abs(angle_diff) < max_rotation:
    current_rotation = target_rotation
else:
    current_rotation += max_rotation if angle_diff > 0 else -max_rotation
```

---

### 第3阶段：改为灯笼设计 ✅
**原因**：元宝形状像梯形，不够惊艳

**新设计：中国红灯笼**

**结构组成：**
1. **顶部黄色小圆环** - 挂钩装饰
2. **顶部金色盖子** - 3像素高
3. **椭圆形红色主体** - 使用抛物线曲线
4. **三条横向金色装饰条** - 顶部、中间、底部
5. **底部金色流苏** - 5根（1根主流苏 + 4根侧流苏）

**颜色方案：**
```python
BG_DARK_BLUE = 0x0800        # 深蓝背景色（夜空效果）
LANTERN_RED = 0xF800         # 灯笼红色（主体）
LANTERN_BRIGHT_RED = 0xF820  # 高光红
LANTERN_DARK_RED = 0xC000    # 阴影红
GOLD_BRIGHT = 0xFFE0         # 金色装饰（亮）
GOLD_MID = 0xFE60            # 金色中间
GOLD_DARK = 0xBC40           # 金色暗
```

**关键技术：椭圆形状算法**

最初使用正弦曲线：
```python
width_factor = math.sin(progress * math.pi)
```
- ❌ 问题：顶部和底部太尖

改为抛物线曲线：
```python
width_factor = 1 - 4 * (progress - 0.5) ** 2
```
- ✅ 效果：顶部和底部更圆润，更像真实灯笼

**立体感实现：**
- 左侧阴影（`x < -half_w * 0.7`）使用深红色
- 右侧高光（`x > half_w * 0.7`）使用亮红色
- 中间使用标准红色

---

### 第4阶段：细节优化 ✅

**完成的优化：**

1. **隐藏文字显示**
   - `text_area.text = ""` - 不再显示 "HACKADAY"

2. **增大灯笼尺寸**
   - 宽度：28 → 34 像素
   - 高度：32 → 38 像素

3. **上下颠倒**
   - 流苏移到顶部（向上延伸）
   - 圆环和盖子移到底部
   - 实现倒挂灯笼效果

4. **流苏分散**
   - 数量：2根 → 4根侧流苏
   - 位置：`[-5, 5]` → `[-10, -6, 6, 10]`
   - 间距加大，呈扇形分布

5. **调细流苏**
   - 主流苏宽度：3 → 2 像素
   - 侧流苏宽度：2 → 1 像素

6. **降低背景亮度**
   - `0x1800` → `0x0800`
   - 更深的夜空效果

---

### 第5阶段：重命名 ✅
**原因**：从元宝变为灯笼，名称需要更新

**完成内容：**
- 文件重命名：`YuanbaoVis.py` → `LanternVis.py`
- 类名更新：`class YuanbaoVis` → `class LanternVis`
- 更新 `code.py` 中的所有引用
- 更新打印信息和注释

---

## 技术细节

### 旋转矩阵原理
```
原坐标: (x, y)
旋转中心: (cx, cy)
旋转角度: α (弧度)

步骤：
1. 平移到原点: dx = x - cx, dy = y - cy
2. 应用旋转矩阵:
   new_dx = dx * cos(α) - dy * sin(α)
   new_dy = dx * sin(α) + dy * cos(α)
3. 平移回中心:
   rx = new_dx + cx
   ry = new_dy + cy
```

### 重力方向计算
```python
def get_gravity_angle(self, accel):
    # 计算XY平面的角度
    angle_rad = math.atan2(accel[1], accel[0])
    
    # 修正方向（逆时针旋转90度）
    angle_rad += math.pi / 2
    
    # 标准化到 -π 到 π 范围
    while angle_rad > math.pi:
        angle_rad -= 2 * math.pi
    while angle_rad < -math.pi:
        angle_rad += 2 * math.pi
    
    return angle_rad
```

### 性能优化技巧
1. **预计算三角函数**
   ```python
   cos_a = math.cos(angle)
   sin_a = math.sin(angle)
   # 然后在循环中重复使用
   ```

2. **边界检查**
   ```python
   if 0 <= rx < self.visWidth and 0 <= ry < self.visHeight:
       bitmaptools.draw_circle(bitmap, rx, ry, 0, color)
   ```

3. **减少绘制频率**
   - 轮廓线每2像素绘制一次而非每像素
   - 流苏跳过部分像素

---

## 遇到的挑战

### 1. 形状设计挑战
**问题**：最初的正弦曲线导致灯笼顶部和底部太尖

**解决方案**：改用抛物线函数
```python
# 正弦曲线（0-1之间）
width = max_width * sin(progress * π)
# 问题：在progress=0和progress=1时斜率很陡

# 抛物线曲线
width = max_width * (1 - 4 * (progress - 0.5)²)
# 优点：在两端斜率平缓，更圆润
```

### 2. 旋转方向偏移
**问题**：重力检测的方向与预期差90度

**解决方案**：在角度计算中加上π/2修正
```python
angle_rad = math.atan2(accel[1], accel[0])
angle_rad += math.pi / 2  # 修正偏移
```

### 3. 角度跨越边界
**问题**：当角度从179°变到-179°时，会反向旋转359°

**解决方案**：计算角度差时标准化到±180°范围
```python
angle_diff = target - current
while angle_diff > π:
    angle_diff -= 2π
while angle_diff < -π:
    angle_diff += 2π
```

### 4. 流苏聚拢问题
**问题**：侧流苏间距太小，看起来聚在一起

**解决方案**：
- 增加流苏数量（2 → 4根）
- 加大间距（±5 → ±6, ±10）
- 减小流苏宽度（更纤细）

---

## 最终代码统计

**文件大小**：212行 Python代码
**主要函数**：
- `get_gravity_angle()` - 重力方向计算
- `draw_lantern()` - 灯笼绘制（支持任意角度）
- `update()` - 每帧更新逻辑

**代码优化历程**：
- 第1版（90度步进）：500+ 行
- 第2版（任意角度）：230 行
- 最终版（灯笼）：212 行

---

## 使用方法

在 `code.py` 中启用：
```python
import LanternVis

# 创建实例
vis = LanternVis.LanternVis(WIDTH, HEIGHT)
vis.reset()

# 主循环中调用
vis.update(delta, bitmap, accel)
```

---

## 效果总结

✅ **成功实现**：
- 平滑的任意角度旋转
- 逼真的灯笼外观（椭圆形 + 流苏）
- 重力感应自动调整方向
- 流畅的动画（30+ FPS）
- 春节氛围浓厚（红色+金色配色）

🎨 **视觉特点**：
- 深蓝夜空背景突出灯笼
- 立体感强（左暗右亮）
- 流苏动态分散
- 整体精致美观

🚀 **技术亮点**：
- 旋转矩阵实现任意角度绘制
- 抛物线曲线创建自然椭圆形
- 平滑插值避免旋转抖动
- 高效的像素级绘制

---

## 参考资料

- CircuitPython `bitmaptools` 文档
- RGB565 颜色格式
- 旋转矩阵数学原理
- LIS3DH 加速度计数据格式
