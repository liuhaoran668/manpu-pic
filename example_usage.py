import numpy as np
from trajectory_on_surface import TrajectoryOnSurface

def example_custom_trajectory():
    """自定义轨迹的示例"""
    
    # 1. 加载STL文件
    stl_file = "your_surface.stl"  # 替换为你的STL文件路径
    traj_gen = TrajectoryOnSurface(stl_file)
    
    # 2. 创建自定义轨迹 - 示例1：S形曲线
    bounds = traj_gen.mesh.bounds
    center = (bounds[0] + bounds[1]) / 2
    size = bounds[1] - bounds[0]
    
    t = np.linspace(0, 1, 100)
    x = np.linspace(bounds[0][0] + size[0]*0.1, bounds[1][0] - size[0]*0.1, 100)
    y = center[1] + size[1] * 0.3 * np.sin(t * 2 * np.pi)
    z = center[2] + size[2] * 0.2 * np.cos(t * np.pi)
    
    centerline = np.column_stack([x, y, z])
    
    # 3. 生成带宽度的轨迹
    ribbon = traj_gen.generate_trajectory_ribbon(
        centerline_points=centerline,
        width=8.0,              # 轨迹宽度
        lift=1.0,               # 离表面的高度
        project_to_surface=True # 投影到曲面
    )
    
    # 4. 可视化
    traj_gen.visualize(ribbon, show_mesh=True, mesh_alpha=0.3)
    
    # 5. 导出
    traj_gen.export_results(ribbon, export_combined=True)


def example_interactive_trajectory():
    """交互式定义轨迹的示例"""
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Button
    
    stl_file = "your_surface.stl"
    traj_gen = TrajectoryOnSurface(stl_file)
    
    # 获取模型边界用于设置视图
    bounds = traj_gen.mesh.bounds
    
    # 创建交互式绘图窗口
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # 显示网格的顶点（简化显示）
    vertices = traj_gen.mesh.vertices
    sample_indices = np.random.choice(len(vertices), min(1000, len(vertices)), replace=False)
    ax.scatter(vertices[sample_indices, 0], 
               vertices[sample_indices, 1], 
               vertices[sample_indices, 2], 
               c='gray', alpha=0.3, s=1)
    
    # 存储点击的点
    clicked_points = []
    
    def on_click(event):
        """鼠标点击事件处理"""
        if event.inaxes != ax:
            return
        
        # 获取点击位置（2D坐标）
        # 注意：3D图中的点击交互比较复杂，这里简化处理
        # 实际使用中可能需要更复杂的3D拾取逻辑
        
        # 为简化，我们在XY平面上选点，Z取中心高度
        if hasattr(event, 'xdata') and event.xdata is not None:
            x = event.xdata
            y = event.ydata
            z = (bounds[0][2] + bounds[1][2]) / 2
            
            clicked_points.append([x, y, z])
            
            # 绘制点
            ax.scatter([x], [y], [z], c='red', s=50)
            
            # 如果有多个点，绘制连线
            if len(clicked_points) > 1:
                points = np.array(clicked_points)
                ax.plot(points[:, 0], points[:, 1], points[:, 2], 'b-', linewidth=2)
            
            plt.draw()
    
    def generate_trajectory(event):
        """生成轨迹按钮的回调"""
        if len(clicked_points) < 2:
            print("请至少点击2个点来定义轨迹")
            return
        
        # 使用样条插值生成平滑轨迹
        from scipy.interpolate import interp1d
        
        points = np.array(clicked_points)
        t_orig = np.linspace(0, 1, len(points))
        t_interp = np.linspace(0, 1, 100)
        
        # 对每个坐标分别插值
        fx = interp1d(t_orig, points[:, 0], kind='cubic' if len(points) > 3 else 'linear')
        fy = interp1d(t_orig, points[:, 1], kind='cubic' if len(points) > 3 else 'linear')
        fz = interp1d(t_orig, points[:, 2], kind='cubic' if len(points) > 3 else 'linear')
        
        centerline = np.column_stack([fx(t_interp), fy(t_interp), fz(t_interp)])
        
        # 生成轨迹带
        ribbon = traj_gen.generate_trajectory_ribbon(
            centerline_points=centerline,
            width=5.0,
            lift=0.5,
            project_to_surface=True
        )
        
        # 关闭matplotlib窗口并显示3D结果
        plt.close()
        traj_gen.visualize(ribbon, show_mesh=True, mesh_alpha=0.3)
        traj_gen.export_results(ribbon, export_combined=True)
    
    # 添加按钮
    ax_button = plt.axes([0.7, 0.02, 0.2, 0.04])
    btn = Button(ax_button, '生成轨迹')
    btn.on_clicked(generate_trajectory)
    
    # 连接鼠标事件
    fig.canvas.mpl_connect('button_press_event', on_click)
    
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title('点击定义轨迹路径（至少2个点）')
    
    plt.show()


def example_from_file():
    """从文件读取轨迹点的示例"""
    
    stl_file = "your_surface.stl"
    traj_gen = TrajectoryOnSurface(stl_file)
    
    # 假设你有一个包含轨迹点的文件 (每行: x,y,z)
    # trajectory_points.txt 内容示例：
    # 10.5,20.3,5.0
    # 11.2,21.5,5.2
    # 12.0,22.8,5.5
    # ...
    
    try:
        # 从文件读取轨迹点
        points = []
        with open('trajectory_points.txt', 'r') as f:
            for line in f:
                if line.strip():
                    coords = line.strip().split(',')
                    if len(coords) == 3:
                        points.append([float(x) for x in coords])
        
        centerline = np.array(points)
        
        # 生成轨迹
        ribbon = traj_gen.generate_trajectory_ribbon(
            centerline_points=centerline,
            width=6.0,
            lift=0.8,
            project_to_surface=True
        )
        
        # 显示和导出
        traj_gen.visualize(ribbon, show_mesh=True, mesh_alpha=0.3)
        traj_gen.export_results(ribbon, export_combined=True)
        
    except FileNotFoundError:
        print("trajectory_points.txt 文件不存在")
        print("请创建一个包含轨迹点的文件，格式为每行一个点：x,y,z")


if __name__ == "__main__":
    # 选择一个示例运行
    print("请选择示例：")
    print("1. 自定义轨迹")
    print("2. 交互式轨迹（需要scipy）")
    print("3. 从文件读取轨迹")
    
    choice = input("输入选择 (1/2/3): ")
    
    if choice == '1':
        example_custom_trajectory()
    elif choice == '2':
        # 需要额外安装 scipy
        try:
            import scipy
            example_interactive_trajectory()
        except ImportError:
            print("请先安装scipy: pip install scipy")
    elif choice == '3':
        example_from_file()
    else:
        print("无效选择")
