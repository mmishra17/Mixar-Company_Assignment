import numpy as np
import open3d as o3d


def quantize_vertices(vertices, bin_size=1024, value_range=(0.0, 1.0)):
    """
    Quantize vertex coordinates to discrete bins.
    
    Args:
        vertices (np.ndarray): Normalized vertex coordinates (N x 3)
        bin_size (int): Number of bins for quantization (default: 1024)
        value_range (tuple): (min, max) range of input values. Default is (0.0, 1.0).
                            Use (-1.0, 1.0) for unit sphere normalization.
    
    Returns:
        np.ndarray: Quantized vertices (N x 3) as integers in range [0, bin_size-1]
        np.ndarray: Dequantized vertices (N x 3) in original value range
    """
    vertices = np.asarray(vertices, dtype=np.float64)
    min_val, max_val = value_range
    
    # Clamp to value range
    vertices_clamped = np.clip(vertices, min_val, max_val)
    
    # Normalize to [0, 1] for quantization
    if max_val != min_val:
        normalized = (vertices_clamped - min_val) / (max_val - min_val)
    else:
        normalized = vertices_clamped - min_val
    
    # Scale to [0, bin_size-1] and round to nearest integer
    quantized = np.round(normalized * (bin_size - 1)).astype(np.int32)
    
    # Dequantize: map back to [0, 1], then to original range
    dequantized_normalized = quantized.astype(np.float64) / (bin_size - 1)
    dequantized = dequantized_normalized * (max_val - min_val) + min_val
    
    return quantized, dequantized


def apply_quantization_to_mesh(mesh, quantized_vertices):
    """
    Apply quantized vertices to an Open3D mesh object.
    
    Args:
        mesh: Open3D mesh object
        quantized_vertices (np.ndarray): Quantized vertex coordinates (N x 3)
    
    Returns:
        Open3D mesh object with quantized vertices
    """
    # Create a copy to avoid modifying the original
    quantized_mesh = o3d.geometry.TriangleMesh(mesh)
    quantized_mesh.vertices = o3d.utility.Vector3dVector(quantized_vertices)
    
    return quantized_mesh


def print_quantization_stats(original_vertices, quantized_vertices, bin_size):
    """
    Print statistics about quantization.
    
    Args:
        original_vertices (np.ndarray): Original normalized vertex coordinates
        quantized_vertices (np.ndarray): Quantized vertex coordinates
        bin_size (int): Number of bins used for quantization
    """
    print("\n" + "=" * 60)
    print(f"Quantization Statistics (bin_size = {bin_size})")
    print("=" * 60)
    
    # Calculate quantization error
    error = np.abs(original_vertices - quantized_vertices)
    mean_error = error.mean(axis=0)
    max_error = error.max(axis=0)
    rmse = np.sqrt(np.mean((original_vertices - quantized_vertices) ** 2, axis=0))
    
    print(f"\nQuantization Error per axis:")
    print(f"  Mean Absolute Error: {mean_error}")
    print(f"  Max Absolute Error: {max_error}")
    print(f"  Root Mean Square Error: {rmse}")
    print(f"\n  Overall Mean Error: {error.mean():.6f}")
    print(f"  Overall Max Error: {error.max():.6f}")
    print(f"  Overall RMSE: {np.sqrt(np.mean((original_vertices - quantized_vertices) ** 2)):.6f}")
    print("=" * 60)

