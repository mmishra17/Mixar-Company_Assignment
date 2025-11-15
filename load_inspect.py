import open3d as o3d
import numpy as np
import os
import sys


def load_and_inspect_mesh(mesh_path):
    """
    Load and inspect a 3D mesh file.
    
    Args:
        mesh_path (str): Path to the .obj mesh file
    
    Returns:
        tuple: (mesh, vertices) - Open3D mesh object and NumPy array of vertices
    """
    # Check if file exists
    if not os.path.exists(mesh_path):
        raise FileNotFoundError(f"Mesh file not found: {mesh_path}")
    
    # Load mesh
    mesh = o3d.io.read_triangle_mesh(mesh_path)
    
    # Check if mesh was loaded successfully
    if len(mesh.vertices) == 0:
        raise ValueError(f"Failed to load mesh or mesh has no vertices: {mesh_path}")
    
    # Extract vertex coordinates (x, y, z) as NumPy array
    vertices = np.asarray(mesh.vertices)
    
    return mesh, vertices


def print_statistics(vertices, mesh_name="Mesh"):
    """
    Print basic statistics about the mesh vertices.
    
    Args:
        vertices (np.ndarray): NumPy array of vertex coordinates (N x 3)
        mesh_name (str): Name of the mesh for display purposes
    """
    print("=" * 60)
    print(f"Statistics for: {mesh_name}")
    print("=" * 60)
    
    # Number of vertices
    num_vertices = len(vertices)
    print(f"\nNumber of vertices: {num_vertices}")
    
    # Calculate statistics per axis
    min_vals = vertices.min(axis=0)
    max_vals = vertices.max(axis=0)
    mean_vals = vertices.mean(axis=0)
    std_vals = vertices.std(axis=0)
    
    # Print statistics per axis (x, y, z)
    axes = ['X', 'Y', 'Z']
    print("\nStatistics per axis:")
    print("-" * 60)
    print(f"{'Axis':<10} {'Minimum':<15} {'Maximum':<15} {'Mean':<15} {'Std Dev':<15}")
    print("-" * 60)
    
    for i, axis in enumerate(axes):
        print(f"{axis:<10} {min_vals[i]:<15.6f} {max_vals[i]:<15.6f} "
              f"{mean_vals[i]:<15.6f} {std_vals[i]:<15.6f}")
    
    print("=" * 60)


def visualize_mesh(mesh, mesh_name="Mesh"):
    """
    Visualize the mesh using Open3D.
    
    Args:
        mesh: Open3D mesh object
        mesh_name (str): Name of the mesh for display purposes
    """
    print(f"\nVisualizing {mesh_name}...")
    print("Close the visualization window to continue.")
    o3d.visualization.draw_geometries([mesh], window_name=mesh_name)


def main():
    """
    Main function to load, inspect, and visualize mesh.
    """
    # Default mesh path (can be changed via command line argument)
    if len(sys.argv) > 1:
        mesh_path = sys.argv[1]
    else:
        # Default to branch.obj in data directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        mesh_path = os.path.join(project_root, "data", "branch.obj")
    
    try:
        # Load and inspect mesh
        mesh, vertices = load_and_inspect_mesh(mesh_path)
        
        # Get mesh name from file path
        mesh_name = os.path.basename(mesh_path)
        
        # Print statistics
        print_statistics(vertices, mesh_name)
        
        # Visualize the mesh (optional)
        visualize_mesh(mesh, mesh_name)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
