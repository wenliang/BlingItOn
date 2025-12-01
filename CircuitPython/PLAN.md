# Yuanbao 元宝显示方案开发计划

## 项目概述
创建一个新的显示方案，在64x64 LED矩阵上显示中国元宝图案，背景为微红色，元宝为黄色，并根据重力方向自动旋转元宝保持正向。

## 技术要点

### 硬件能力
- **显示器**: 64x64 RGB LED矩阵，使用RGB565颜色格式（16位色）
- **加速度计**: LIS3DH，可检测X/Y/Z三轴重力加速度（±8G范围）
- **刷新率**: 目标30-60 FPS
- **颜色深度**: 5位色深（RGB565）

### 现有可视化方案架构
每个可视化类需要实现：
```python
class XxxVis:
    def __init__(self, WIDTH, HEIGHT):
        # 初始化，保存屏幕尺寸
        
    def reset(self):
        # 重置/初始化可视化状态
        
    def update(self, delta, bitmap, accel):
        # 每帧更新
        # delta: 时间增量（秒）
        # bitmap: 64x64位图对象
        # accel: [x, y, z] 加速度数据
```

## 实现计划

### 阶段1: 创建基础YuanbaoVis类 ✓
- [ ] 创建 `YuanbaoVis.py` 文件
- [ ] 实现基础类结构（__init__, reset, update）
- [ ] 定义颜色常量：
  - 背景色：微红（RGB565: 0x8800 或类似）
  - 元宝色：金黄（RGB565: 0xFFC0 或类似）
  - 边缘/阴影色：深棕/黑色

### 阶段2: 绘制元宝图案 ✓
有两种实现方式：

**方案A：编程绘制**（推荐）
- [ ] 使用 `bitmaptools` 绘制元宝形状：
  - 主体：梯形或类似形状
  - 中间："元宝"或"招财进宝"文字（可选）
  - 高光和阴影效果
- [ ] 优点：灵活，可动态调整大小和颜色
- [ ] 缺点：需要手工设计坐标

**方案B：预制图像**
- [ ] 创建64x64 BMP元宝图像（使用图像编辑器）
- [ ] 使用 `adafruit_imageload` 加载
- [ ] 优点：可以很精细
- [ ] 缺点：旋转复杂，需要预渲染多个角度

### 阶段3: 实现重力感应旋转 ✓
- [ ] 从加速度计数据计算重力方向：
  ```python
  # 计算倾斜角度
  angle = math.atan2(accel[1], accel[0])
  ```
- [ ] 确定元宝应该旋转的角度（0°, 90°, 180°, 270°）
- [ ] 实现图案旋转逻辑：
  - **简单方案**：预定义4个方向的绘制函数
  - **复杂方案**：动态旋转坐标或位图

### 阶段4: 优化和调试 ✓
- [ ] 调整颜色使其视觉效果最佳
- [ ] 添加平滑的旋转过渡（避免抖动）
- [ ] 性能优化确保30+ FPS
- [ ] 测试各个方向的显示效果

### 阶段5: 集成到主程序 ✓
- [ ] 在 `code.py` 中导入 YuanbaoVis
  ```python
  import YuanbaoVis
  ```
- [ ] 在可视化选择部分添加：
  ```python
  #vis = BlinkenVis.BlinkenVis(WIDTH,HEIGHT)
  vis = YuanbaoVis.YuanbaoVis(WIDTH,HEIGHT)
  ```
- [ ] 测试按钮重置功能
- [ ] 测试摇晃检测兼容性

## 技术细节

### 颜色定义（RGB565格式）
```python
# 微红背景色选项
BG_LIGHT_RED_1 = 0x8800  # 暗红
BG_LIGHT_RED_2 = 0xA000  # 稍亮红
BG_LIGHT_RED_3 = 0x6000  # 更暗红

# 元宝金黄色选项
YUANBAO_GOLD_1 = 0xFFC0  # 亮金黄
YUANBAO_GOLD_2 = 0xFE60  # 橙黄
YUANBAO_GOLD_3 = 0xFFE0  # 浅黄

# 阴影/轮廓
SHADOW_BROWN = 0x4200   # 深棕
OUTLINE_BLACK = 0x0000  # 黑色
```

### 重力方向检测逻辑
```python
def get_gravity_angle(accel):
    """计算主重力方向，返回0/90/180/270度"""
    # accel 格式: [x, y, z]
    # 找出XY平面最大分量
    angle_rad = math.atan2(accel[1], accel[0])
    angle_deg = angle_rad * 180 / math.pi
    
    # 量化到4个方向
    # 添加滞后避免抖动
    if -45 < angle_deg <= 45:
        return 0
    elif 45 < angle_deg <= 135:
        return 90
    elif angle_deg > 135 or angle_deg <= -135:
        return 180
    else:
        return 270
```

### 元宝图案设计思路
```
   ____顶部曲线____
  /                \
 |    "招财进宝"    |  中部文字区
  \    ______    /   底部凹陷
   \__/      \__/    
```

可以用：
- `bitmaptools.fill_region()` - 填充矩形区域
- `bitmaptools.draw_line()` - 画轮廓线
- `bitmaptools.draw_circle()` - 圆角效果
- 位图字体 - 显示"福"或"元宝"文字

## 下一步行动
1. 先实现方案A（编程绘制）的基础版本
2. 测试重力感应是否工作正常
3. 根据实际效果调整设计和颜色
4. 如果编程绘制效果不理想，再考虑方案B

## 参考
- 现有可视化方案代码结构
- GridVis.py 中的加速度计使用示例
- hsv565.py 的颜色转换功能（如需彩虹效果）
