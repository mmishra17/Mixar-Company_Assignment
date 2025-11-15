import numpy as np
import open3d as o3d


def normalize_min_max(vertices):
    """
    Normalize vertices using Min-Max normalization.
    Scales all coordinates to the range [0, 1] based on the min and max values
    across all axes.
    
    Args:
        vertices (np.ndarray): Vertex coordinates (N x 3)
    
    Returns:
        np.ndarray: Normalized vertices (N x 3) in range [0, 1]
        dict: Normalization parameters (min, max, scale) for potential denormalization
    """
    vertices = np.asarray(vertices, dtype=np.float64)
    
    # Find min and max across all dimensions
    min_val = vertices.min()
    max_val = vertices.max()
    
    # Handle edge case where all vertices are the same
    if max_val == min_val:
        return vertices, {'min': min_val, 'max': max_val, 'scale': 1.0}
    
    # Normalize to [0, 1]
    normalized = (vertices - min_val) / (max_val - min_val)
    
    params = {
        'min': min_val,
        'max': max_val,
        'scale': max_val - min_val
    }
    
    return normalized, params


def normalize_unit_sphere(vertices):
    """
    Normalize vertices using Unit Sphere normalization.
    Centers the mesh at origin and scales it to fit within a unit sphere (radius = 1).
    
    Args:
        vertices (np.ndarray): Vertex coordinates (N x 3)
    
    Returns:
        np.ndarray: Normalized vertices (N x 3) within unit sphere
        dict: Normalization parameters (center, scale) for potential denormalization
    """
    vertices = np.asarray(vertices, dtype=np.float64)
    
    # Center the mesh at origin
    center = vertices.mean(axis=0)
    centered = vertices - center
    
    # Find the maximum distance from center
    distances = np.linalg.norm(centered, axis=1)
    max_distance = distances.max()
    
    # Handle edge case where all vertices are at the same point
    if max_distance == 0:
        return centered, {'center': center, 'scale': 1.0}
    
    # Scale to fit within unit sphere (radius = 1)
    normalized = centered / max_distance
    
    params = {
        'center': center,
        'scale': max_distance
    }
    
    return normalized, params


def apply_normalization_to_mesh(mesh, normalized_vertices):
    """
    Apply normalized vertices to an Open3D mesh object.
    
    Args:
        mesh: Open3D mesh object
        normalized_vertices (np.ndarray): Normalized vertex coordinates (N x 3)
    
    Returns:
        Open3D mesh object with normalized vertices
    """
    # Create a copy to avoid modifying the original
    normalized_mesh = o3d.geometry.TriangleMesh(mesh)
    normalized_mesh.vertices = o3d.utility.Vector3dVector(normalized_vertices)
    
    return normalized_mesh


def print_normalization_stats(original_vertices, normalized_vertices, method_name):
    """
    Print statistics comparing original and normalized vertices.
    
    Args:
        original_vertices (np.ndarray): Original vertex coordinates
        normalized_vertices (np.ndarray): Normalized vertex coordinates
        method_name (str): Name of the normalization method
    """
    print("\n" + "=" * 60)
    print(f"Normalization Method: {method_name}")
    print("=" * 60)
    
    print("\nOriginal vertices statistics:")
    print(f"  Min: {original_vertices.min(axis=0)}")
    print(f"  Max: {original_vertices.max(axis=0)}")
    print(f"  Mean: {original_vertices.mean(axis=0)}")
    print(f"  Std: {original_vertices.std(axis=0)}")
    print(f"  Range: {original_vertices.max(axis=0) - original_vertices.min(axis=0)}")
    
    print("\nNormalized vertices statistics:")
    print(f"  Min: {normalized_vertices.min(axis=0)}")
    print(f"  Max: {normalized_vertices.max(axis=0)}")
    print(f"  Mean: {normalized_vertices.mean(axis=0)}")
    print(f"  Std: {normalized_vertices.std(axis=0)}")
    print(f"  Range: {normalized_vertices.max(axis=0) - normalized_vertices.min(axis=0)}")
    
    # Calculate distance from origin for unit sphere
    if method_name == "Unit Sphere":
        distances = np.linalg.norm(normalized_vertices, axis=1)
        print(f"\n  Distance from origin:")
        print(f"    Min: {distances.min():.6f}")
        print(f"    Max: {distances.max():.6f}")
        print(f"    Mean: {distances.mean():.6f}")
    print("=" * 60)


def denormalize_min_max(normalized_vertices, params):
    """
    Denormalize vertices that were normalized using Min-Max normalization.
    
    Args:
        normalized_vertices (np.ndarray): Normalized vertex coordinates (N x 3) in range [0, 1]
        params (dict): Normalization parameters containing 'min' and 'max'
    
    Returns:
        np.ndarray: Denormalized vertices (N x 3) in original scale
    """
    normalized_vertices = np.asarray(normalized_vertices, dtype=np.float64)
    min_val = params['min']
    max_val = params['max']
    scale = params['scale']
    
    # Denormalize: map from [0, 1] back to original range
    denormalized = normalized_vertices * scale + min_val
    
    return denormalized


def denormalize_unit_sphere(normalized_vertices, params):
    """
    Denormalize vertices that were normalized using Unit Sphere normalization.
    
    Args:
        normalized_vertices (np.ndarray): Normalized vertex coordinates (N x 3) in unit sphere
        params (dict): Normalization parameters containing 'center' and 'scale'
    
    Returns:
        np.ndarray: Denormalized vertices (N x 3) in original scale
    """
    normalized_vertices = np.asarray(normalized_vertices, dtype=np.float64)
    center = params['center']
    scale = params['scale']
    
    # Denormalize: scale back and translate to original position
    denormalized = normalized_vertices * scale + center
    
    return denormalized

