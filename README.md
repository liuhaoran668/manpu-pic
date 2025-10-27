# STL曲面轨迹生成工具

这个工具可以在STL文件定义的曲面上生成并显示带宽度的轨迹。

## 功能特点

1. **加载STL文件**：支持任意STL格式的3D曲面模型
2. **轨迹投影**：自动将轨迹投影到曲面上
3. **可调宽度**：轨迹宽度可自定义
4. **3D可视化**：实时显示曲面和轨迹的叠加效果
5. **多种导出格式**：
   - STL格式（纯几何）
   - OBJ格式（保留颜色信息）
   - 合并模型（曲面+轨迹）

## 安装

```bash
pip install -r requirements.txt
```

## 基本使用

```python
from trajectory_on_surface import TrajectoryOnSurface
import numpy as np

# 1. 加载STL文件
traj_gen = TrajectoryOnSurface("your_surface.stl")

# 2. 定义轨迹中心线（示例：直线）
start = np.array([0, 0, 0])
end = np.array([100, 100, 0])
centerline = np.linspace(start, end, 50)

# 3. 生成带宽度的轨迹
ribbon = traj_gen.generate_trajectory_ribbon(
    centerline_points=centerline,
    width=5.0,              # 轨迹宽度
    lift=0.5,               # 离表面高度
    project_to_surface=True # 投影到曲面
)

# 4. 可视化
traj_gen.visualize(ribbon, show_mesh=True, mesh_alpha=0.3)

# 5. 导出结果
traj_gen.export_results(ribbon, export_combined=True)
```

## 轨迹定义方式

### 1. 预定义轨迹类型

```python
# 螺旋线
centerline = traj_gen.create_sample_trajectory('spiral')

# 正弦波
centerline = traj_gen.create_sample_trajectory('sine')

# 圆形
centerline = traj_gen.create_sample_trajectory('circle')
```

### 2. 自定义轨迹点

```python
# 直接提供3D坐标点
centerline = np.array([
    [0, 0, 10],
    [10, 5, 12],
    [20, 10, 11],
    [30, 15, 13],
    # ...
])
```

### 3. 参数化曲线

```python
# 参数方程定义
t = np.linspace(0, 2*np.pi, 100)
x = 50 + 30 * np.cos(t)
y = 50 + 30 * np.sin(t)
z = 10 + 5 * np.sin(3*t)
centerline = np.column_stack([x, y, z])
```

## 参数说明

### `generate_trajectory_ribbon` 参数：

- **centerline_points**: 轨迹中心线的3D坐标点数组
- **width**: 轨迹的宽度（单位与STL文件相同）
- **lift**: 轨迹离表面的提升高度（用于更清晰的显示）
- **project_to_surface**: 是否将轨迹投影到曲面上

### 可视化参数：

- **show_mesh**: 是否显示原始曲面
- **mesh_alpha**: 曲面的透明度（0-1）

## 高级用法

查看 `example_usage.py` 获取更多示例：
- 交互式轨迹定义
- 从文件读取轨迹
- 复杂轨迹生成

## 输出文件

- `trajectory_ribbon.stl`: 轨迹的STL文件
- `trajectory_ribbon.obj`: 带颜色的轨迹OBJ文件
- `surface_with_trajectory.stl`: 合并的模型
- `trajectory_2d_projection.png`: 轨迹的2D投影图

## 注意事项

1. STL文件单位应与轨迹坐标单位一致
2. 轨迹宽度会根据曲面曲率自动调整
3. 对于复杂曲面，建议适当增加`lift`参数以避免轨迹嵌入曲面
4. 大型STL文件可能需要较长加载时间

## 常见问题

**Q: 轨迹没有完全贴合曲面？**
A: 将`project_to_surface`设为`True`，并将`lift`设为0

**Q: 轨迹看不清楚？**
A: 增加`lift`参数值，或调整`mesh_alpha`降低曲面透明度

**Q: 如何改变轨迹颜色？**
A: 修改`generate_trajectory_ribbon`方法中的`face_colors`值
