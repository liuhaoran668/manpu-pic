import numpy as np
import trimesh
from typing import List, Tuple, Optional
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

class TrajectoryOnSurface:
    """在STL曲面上生成和显示带宽度的轨迹"""
    
    def __init__(self, stl_path: str):
        """
        初始化
        Args:
            stl_path: STL文件路径
        """
        self.mesh = trimesh.load(stl_path, force='mesh')
        if not isinstance(self.mesh, trimesh.Trimesh):
            self.mesh = trimesh.util.concatenate(self.mesh.dump())
        print(f"STL加载成功: {len(self.mesh.vertices)} 个顶点, {len(self.mesh.faces)} 个面")
        
    def project_points_to_surface(self, points: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        将点投影到曲面上
        Args:
            points: 要投影的点 (N, 3)
        Returns:
            projected_points: 投影后的点
            normals: 投影点处的法向量
        """
        closest_points, distances, tri_ids = trimesh.proximity.closest_point(self.mesh, points)
        normals = self.mesh.face_normals[tri_ids]
        return closest_points, normals
    
    def generate_trajectory_ribbon(self, 
                                 centerline_points: np.ndarray, 
                                 width: float = 5.0, 
                                 lift: float = 0.1,
                                 project_to_surface: bool = True) -> trimesh.Trimesh:
        """
        生成带宽度的轨迹网格
        Args:
            centerline_points: 轨迹中心线点 (N, 3)
            width: 轨迹宽度
            lift: 轨迹离表面的提升高度（用于更好的可视化）
            project_to_surface: 是否将中心线投影到曲面上
        Returns:
            ribbon: 轨迹带网格
        """
        # 如果需要，将中心线投影到曲面
        if project_to_surface:
            centerline, normals = self.project_points_to_surface(centerline_points)
        else:
            centerline = centerline_points
            _, normals = self.project_points_to_surface(centerline_points)
        
        # 提升轨迹以便更好地显示
        centerline = centerline + normals * lift
        
        # 计算切向量
        tangents = np.zeros_like(centerline)
        if len(centerline) < 2:
            raise ValueError("轨迹至少需要2个点")
        
        # 中间点的切向量
        tangents[1:-1] = centerline[2:] - centerline[:-2]
        # 端点的切向量
        tangents[0] = centerline[1] - centerline[0]
        tangents[-1] = centerline[-1] - centerline[-2]
        
        # 归一化切向量
        tangents = tangents / (np.linalg.norm(tangents, axis=1, keepdims=True) + 1e-8)
        
        # 计算副法向量 (binormal = tangent × normal)
        binormals = np.cross(tangents, normals)
        binormals = binormals / (np.linalg.norm(binormals, axis=1, keepdims=True) + 1e-8)
        
        # 生成轨迹两侧的边界点
        half_width = width / 2.0
        left_edge = centerline + binormals * half_width
        right_edge = centerline - binormals * half_width
        
        # 构建三角网格
        N = len(centerline)
        vertices = np.vstack([left_edge, right_edge])
        faces = []
        
        for i in range(N - 1):
            # 每段由两个三角形组成
            v0 = i          # 左边当前点
            v1 = i + N      # 右边当前点
            v2 = i + 1      # 左边下一点
            v3 = i + N + 1  # 右边下一点
            
            faces.append([v0, v1, v3])
            faces.append([v0, v3, v2])
        
        faces = np.array(faces, dtype=np.int32)
        
        # 创建轨迹网格
        ribbon = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
        
        # 设置颜色（红色）
        ribbon.visual.face_colors = np.array([255, 0, 0, 200], dtype=np.uint8)
        
        return ribbon
    
    def create_sample_trajectory(self, trajectory_type: str = 'spiral') -> np.ndarray:
        """
        创建示例轨迹
        Args:
            trajectory_type: 轨迹类型 ('spiral', 'sine', 'circle')
        Returns:
            points: 轨迹点
        """
        bounds = self.mesh.bounds
        center = (bounds[0] + bounds[1]) / 2
        size = bounds[1] - bounds[0]
        
        t = np.linspace(0, 1, 100)
        
        if trajectory_type == 'spiral':
            # 螺旋线
            radius = min(size[0], size[1]) * 0.3
            angle = t * 4 * np.pi
            x = center[0] + radius * t * np.cos(angle)
            y = center[1] + radius * t * np.sin(angle)
            z = np.full_like(x, center[2])
            
        elif trajectory_type == 'sine':
            # 正弦波
            x = np.linspace(bounds[0][0] + size[0]*0.1, bounds[1][0] - size[0]*0.1, 100)
            y = center[1] + size[1] * 0.3 * np.sin(t * 4 * np.pi)
            z = np.full_like(x, center[2])
            
        elif trajectory_type == 'circle':
            # 圆形
            radius = min(size[0], size[1]) * 0.3
            angle = t * 2 * np.pi
            x = center[0] + radius * np.cos(angle)
            y = center[1] + radius * np.sin(angle)
            z = np.full_like(x, center[2])
            
        else:
            raise ValueError(f"未知的轨迹类型: {trajectory_type}")
        
        return np.column_stack([x, y, z])
    
    def visualize(self, trajectory_ribbon: trimesh.Trimesh, 
                  show_mesh: bool = True,
                  mesh_alpha: float = 0.3):
        """
        可视化曲面和轨迹
        Args:
            trajectory_ribbon: 轨迹网格
            show_mesh: 是否显示原始曲面
            mesh_alpha: 曲面透明度
        """
        # 创建场景
        scene = trimesh.Scene()
        
        if show_mesh:
            # 设置曲面为半透明灰色
            mesh_copy = self.mesh.copy()
            mesh_copy.visual.face_colors = np.array([150, 150, 150, int(255 * mesh_alpha)], 
                                                   dtype=np.uint8)
            scene.add_geometry(mesh_copy)
        
        # 添加轨迹
        scene.add_geometry(trajectory_ribbon)
        
        # 显示
        scene.show()
    
    def export_results(self, trajectory_ribbon: trimesh.Trimesh, 
                      export_combined: bool = True):
        """
        导出结果
        Args:
            trajectory_ribbon: 轨迹网格
            export_combined: 是否导出合并的网格
        """
        # 导出轨迹
        trajectory_ribbon.export("trajectory_ribbon.stl")
        print("轨迹已导出到: trajectory_ribbon.stl")
        
        # 导出带颜色的OBJ格式（保留颜色信息）
        trajectory_ribbon.export("trajectory_ribbon.obj")
        print("带颜色的轨迹已导出到: trajectory_ribbon.obj")
        
        if export_combined:
            # 合并原始曲面和轨迹
            combined = trimesh.util.concatenate([self.mesh, trajectory_ribbon])
            combined.export("surface_with_trajectory.stl")
            print("合并模型已导出到: surface_with_trajectory.stl")
    
    def plot_trajectory_2d(self, centerline_points: np.ndarray):
        """
        绘制轨迹的2D投影（用于调试）
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # XY平面
        ax1.plot(centerline_points[:, 0], centerline_points[:, 1], 'b-', linewidth=2)
        ax1.scatter(centerline_points[0, 0], centerline_points[0, 1], c='g', s=100, label='起点')
        ax1.scatter(centerline_points[-1, 0], centerline_points[-1, 1], c='r', s=100, label='终点')
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_title('轨迹 - XY平面')
        ax1.legend()
        ax1.grid(True)
        ax1.axis('equal')
        
        # XZ平面
        ax2.plot(centerline_points[:, 0], centerline_points[:, 2], 'b-', linewidth=2)
        ax2.scatter(centerline_points[0, 0], centerline_points[0, 2], c='g', s=100, label='起点')
        ax2.scatter(centerline_points[-1, 0], centerline_points[-1, 2], c='r', s=100, label='终点')
        ax2.set_xlabel('X')
        ax2.set_ylabel('Z')
        ax2.set_title('轨迹 - XZ平面')
        ax2.legend()
        ax2.grid(True)
        ax2.axis('equal')
        
        plt.tight_layout()
        plt.savefig('trajectory_2d_projection.png', dpi=150)
        plt.show()


# 使用示例
def main():
    # 请将这里替换为你的STL文件路径
    stl_file = "your_surface.stl"
    
    # 创建轨迹生成器
    traj_gen = TrajectoryOnSurface(stl_file)
    
    # 方法1: 使用预定义的轨迹类型
    # centerline = traj_gen.create_sample_trajectory('spiral')  # 或 'sine', 'circle'
    
    # 方法2: 自定义轨迹点
    # 示例：创建一条从模型一端到另一端的直线
    bounds = traj_gen.mesh.bounds
    start_point = np.array([bounds[0][0], (bounds[0][1] + bounds[1][1])/2, (bounds[0][2] + bounds[1][2])/2])
    end_point = np.array([bounds[1][0], (bounds[0][1] + bounds[1][1])/2, (bounds[0][2] + bounds[1][2])/2])
    centerline = np.linspace(start_point, end_point, 50)
    
    # 生成轨迹带
    ribbon = traj_gen.generate_trajectory_ribbon(
        centerline_points=centerline,
        width=5.0,           # 轨迹宽度（单位与STL相同）
        lift=0.5,            # 提升高度（让轨迹稍微浮在表面上以便观察）
        project_to_surface=True  # 是否投影到曲面
    )
    
    # 可视化
    traj_gen.visualize(ribbon, show_mesh=True, mesh_alpha=0.3)
    
    # 导出结果
    traj_gen.export_results(ribbon, export_combined=True)
    
    # 绘制2D投影图（可选）
    traj_gen.plot_trajectory_2d(centerline)


if __name__ == "__main__":
    main()
