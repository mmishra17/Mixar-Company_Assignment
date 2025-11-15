import open3d as o3d
import numpy as np
import os
import sys
from pathlib import Path

# Import from other modules
from load_inspect import load_and_inspect_mesh, print_statistics
from normalization import (
    normalize_min_max, 
    normalize_unit_sphere, 
    apply_normalization_to_mesh,
    print_normalization_stats
)
from quantize import (
    quantize_vertices,
    apply_quantization_to_mesh,
    print_quantization_stats
)


def save_mesh(mesh, filepath, format='ply'):
    """
    Save mesh to file.
    
    Args:
        mesh: Open3D mesh object
        filepath (str): Path to save the mesh
        format (str): File format ('ply' or 'obj')
    """
    # Ensure directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Save mesh
    if format.lower() == 'ply':
        success = o3d.io.write_triangle_mesh(filepath, mesh)
    elif format.lower() == 'obj':
        success = o3d.io.write_triangle_mesh(filepath, mesh)
    else:
        raise ValueError(f"Unsupported format: {format}. Use 'ply' or 'obj'.")
    
    if success:
        print(f"  Saved: {filepath}")
    else:
        print(f"  Warning: Failed to save {filepath}")


def visualize_comparison(meshes, titles, window_name="Mesh Comparison"):
    """
    Visualize multiple meshes for comparison.
    
    Args:
        meshes (list): List of Open3D mesh objects
        titles (list): List of titles for each mesh
        window_name (str): Window name for visualization
    """
    print(f"\nVisualizing comparison: {', '.join(titles)}")
    print("Close the visualization window to continue.")
    o3d.visualization.draw_geometries(meshes, window_name=window_name)


def process_mesh(mesh_path, output_dir, bin_size=1024, visualize=True):
    """
    Process a mesh: normalize, quantize, save, and visualize.
    
    Args:
        mesh_path (str): Path to input mesh file
        output_dir (str): Output directory for saved meshes
        bin_size (int): Number of bins for quantization
        visualize (bool): Whether to visualize the meshes
    """
    # Load mesh
    print("=" * 80)
    print("Loading mesh...")
    print("=" * 80)
    mesh, vertices = load_and_inspect_mesh(mesh_path)
    mesh_name = Path(mesh_path).stem
    
    # Print original statistics
    print_statistics(vertices, mesh_name)
    
    # Create output directories
    normalized_dir = os.path.join(output_dir, "normalized")
    quantized_dir = os.path.join(output_dir, "quantized")
    os.makedirs(normalized_dir, exist_ok=True)
    os.makedirs(quantized_dir, exist_ok=True)
    
    results = {}
    
    # Method 1: Min-Max Normalization
    print("\n" + "=" * 80)
    print("METHOD 1: Min-Max Normalization")
    print("=" * 80)
    
    normalized_mm, params_mm = normalize_min_max(vertices)
    print_normalization_stats(vertices, normalized_mm, "Min-Max")
    
    mesh_normalized_mm = apply_normalization_to_mesh(mesh, normalized_mm)
    
    # Save normalized mesh
    normalized_mm_path = os.path.join(normalized_dir, f"{mesh_name}_minmax.ply")
    save_mesh(mesh_normalized_mm, normalized_mm_path, format='ply')
    
    # Quantize
    quantized_mm, dequantized_mm = quantize_vertices(normalized_mm, bin_size)
    print_quantization_stats(normalized_mm, dequantized_mm, bin_size)
    
    mesh_quantized_mm = apply_quantization_to_mesh(mesh_normalized_mm, dequantized_mm)
    
    # Save quantized mesh
    quantized_mm_path = os.path.join(quantized_dir, f"{mesh_name}_minmax_quantized.ply")
    save_mesh(mesh_quantized_mm, quantized_mm_path, format='ply')
    
    results['minmax'] = {
        'normalized_vertices': normalized_mm,
        'quantized_vertices': dequantized_mm,
        'mesh_normalized': mesh_normalized_mm,
        'mesh_quantized': mesh_quantized_mm,
        'params': params_mm,
        'quantization_error': np.mean(np.abs(normalized_mm - dequantized_mm))
    }
    
    # Method 2: Unit Sphere Normalization
    print("\n" + "=" * 80)
    print("METHOD 2: Unit Sphere Normalization")
    print("=" * 80)
    
    normalized_us, params_us = normalize_unit_sphere(vertices)
    print_normalization_stats(vertices, normalized_us, "Unit Sphere")
    
    mesh_normalized_us = apply_normalization_to_mesh(mesh, normalized_us)
    
    # Save normalized mesh
    normalized_us_path = os.path.join(normalized_dir, f"{mesh_name}_unitsphere.ply")
    save_mesh(mesh_normalized_us, normalized_us_path, format='ply')
    
    # Quantize (unit sphere normalization produces values in [-1, 1] range)
    quantized_us, dequantized_us = quantize_vertices(normalized_us, bin_size, value_range=(-1.0, 1.0))
    
    print_quantization_stats(normalized_us, dequantized_us, bin_size)
    
    mesh_quantized_us = apply_quantization_to_mesh(mesh_normalized_us, dequantized_us)
    
    # Save quantized mesh
    quantized_us_path = os.path.join(quantized_dir, f"{mesh_name}_unitsphere_quantized.ply")
    save_mesh(mesh_quantized_us, quantized_us_path, format='ply')
    
    results['unitsphere'] = {
        'normalized_vertices': normalized_us,
        'quantized_vertices': dequantized_us,
        'mesh_normalized': mesh_normalized_us,
        'mesh_quantized': mesh_quantized_us,
        'params': params_us,
        'quantization_error': np.mean(np.abs(normalized_us - dequantized_us))
    }
    
    # Visualize if requested
    if visualize:
        print("\n" + "=" * 80)
        print("VISUALIZATION")
        print("=" * 80)
        
        # Visualize original
        print("\n1. Visualizing original mesh...")
        o3d.visualization.draw_geometries([mesh], window_name=f"Original: {mesh_name}")
        
        # Visualize normalized meshes
        print("\n2. Visualizing normalized meshes (Min-Max and Unit Sphere)...")
        o3d.visualization.draw_geometries(
            [mesh_normalized_mm, mesh_normalized_us],
            window_name="Normalized Meshes Comparison"
        )
        
        # Visualize quantized meshes
        print("\n3. Visualizing quantized meshes (Min-Max and Unit Sphere)...")
        o3d.visualization.draw_geometries(
            [mesh_quantized_mm, mesh_quantized_us],
            window_name="Quantized Meshes Comparison"
        )
    
    return results


def create_comparison_document(results, mesh_name, output_dir, original_vertices=None):
    """
    Create a comparison document analyzing which normalization method preserves structure better.
    
    Args:
        results (dict): Dictionary containing results from both normalization methods
        mesh_name (str): Name of the processed mesh
        output_dir (str): Output directory for the document
        original_vertices (np.ndarray): Original vertex coordinates for comparison
    """
    doc_path = os.path.join(output_dir, f"{mesh_name}_comparison.txt")
    
    with open(doc_path, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("NORMALIZATION METHODS COMPARISON\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Mesh: {mesh_name}\n")
        f.write(f"Quantization bin size: 1024\n\n")
        
        f.write("-" * 80 + "\n")
        f.write("METHOD 1: Min-Max Normalization\n")
        f.write("-" * 80 + "\n")
        f.write("Description: Scales all coordinates to [0, 1] based on min and max values.\n")
        f.write("Parameters:\n")
        f.write(f"  Min: {results['minmax']['params']['min']:.6f}\n")
        f.write(f"  Max: {results['minmax']['params']['max']:.6f}\n")
        f.write(f"  Scale: {results['minmax']['params']['scale']:.6f}\n")
        f.write(f"Quantization Error: {results['minmax']['quantization_error']:.6f}\n\n")
        
        f.write("-" * 80 + "\n")
        f.write("METHOD 2: Unit Sphere Normalization\n")
        f.write("-" * 80 + "\n")
        f.write("Description: Centers mesh at origin and scales to fit within unit sphere.\n")
        f.write("Parameters:\n")
        f.write(f"  Center: {results['unitsphere']['params']['center']}\n")
        f.write(f"  Scale (max distance): {results['unitsphere']['params']['scale']:.6f}\n")
        f.write(f"Quantization Error: {results['unitsphere']['quantization_error']:.6f}\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("COMPARISON AND ANALYSIS\n")
        f.write("=" * 80 + "\n\n")
        
        # Calculate additional metrics
        mm_normalized = results['minmax']['normalized_vertices']
        us_normalized = results['unitsphere']['normalized_vertices']
        
        # Aspect ratio preservation - compare ranges
        mm_range = mm_normalized.max(axis=0) - mm_normalized.min(axis=0)
        us_range = us_normalized.max(axis=0) - us_normalized.min(axis=0)
        
        # Calculate how uniform the distribution is (lower std of ranges = more uniform)
        mm_range_uniformity = mm_range.std()
        us_range_uniformity = us_range.std()
        
        f.write("1. COORDINATE RANGE DISTRIBUTION:\n")
        f.write(f"   Min-Max ranges: X={mm_range[0]:.4f}, Y={mm_range[1]:.4f}, Z={mm_range[2]:.4f}\n")
        f.write(f"   Unit Sphere ranges: X={us_range[0]:.4f}, Y={us_range[1]:.4f}, Z={us_range[2]:.4f}\n")
        f.write(f"   Range uniformity (std of ranges):\n")
        f.write(f"     Min-Max: {mm_range_uniformity:.6f}\n")
        f.write(f"     Unit Sphere: {us_range_uniformity:.6f}\n")
        if mm_range_uniformity < us_range_uniformity:
            f.write("   -> Min-Max has more uniform coordinate distribution.\n\n")
        else:
            f.write("   -> Unit Sphere has more uniform coordinate distribution.\n\n")
        
        f.write("2. QUANTIZATION ERROR:\n")
        f.write(f"   Min-Max: {results['minmax']['quantization_error']:.6f}\n")
        f.write(f"   Unit Sphere: {results['unitsphere']['quantization_error']:.6f}\n")
        error_ratio = results['unitsphere']['quantization_error'] / results['minmax']['quantization_error']
        f.write(f"   Error ratio (Unit Sphere / Min-Max): {error_ratio:.2f}x\n")
        if results['minmax']['quantization_error'] < results['unitsphere']['quantization_error']:
            f.write("   -> Min-Max has lower quantization error (better precision).\n\n")
        else:
            f.write("   -> Unit Sphere has lower quantization error (better precision).\n\n")
        
        f.write("3. STRUCTURE PRESERVATION:\n")
        f.write("   Min-Max:\n")
        f.write("   - Preserves relative distances between vertices\n")
        f.write("   - Maintains original coordinate ranges proportionally\n")
        f.write("   - Coordinates in [0, 1] range (simpler quantization)\n")
        f.write("   - Better for axis-aligned meshes\n")
        f.write("   - Lower quantization error due to direct [0,1] mapping\n\n")
        
        f.write("   Unit Sphere:\n")
        f.write("   - Centers mesh at origin (good for rotation-invariant applications)\n")
        f.write("   - Preserves shape proportions uniformly in all directions\n")
        f.write("   - Coordinates in [-1, 1] range (wider range = more quantization levels)\n")
        f.write("   - Better for spherical or rotation-invariant meshes\n")
        f.write("   - Higher quantization error due to [-1,1] range requiring more bins\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("CONCLUSION\n")
        f.write("=" * 80 + "\n\n")
        
        # Determine which is better based on multiple factors
        mm_score = 0
        us_score = 0
        
        if results['minmax']['quantization_error'] < results['unitsphere']['quantization_error']:
            mm_score += 2
        else:
            us_score += 2
        
        if mm_range_uniformity < us_range_uniformity:
            mm_score += 1
        else:
            us_score += 1
        
        if mm_score > us_score:
            f.write("Overall Assessment: Min-Max normalization preserves mesh structure better.\n\n")
            f.write("Reasons:\n")
            f.write("1. Lower quantization error (better numerical precision)\n")
            f.write("2. Simpler quantization process (direct [0,1] mapping)\n")
            f.write("3. More predictable behavior for most mesh types\n")
            f.write("4. Better suited for axis-aligned geometries\n\n")
        elif us_score > mm_score:
            f.write("Overall Assessment: Unit Sphere normalization may be better for this mesh.\n\n")
            f.write("Reasons:\n")
            f.write("1. More uniform coordinate distribution\n")
            f.write("2. Better for rotation-invariant applications\n")
            f.write("3. Centers geometry at origin\n\n")
        else:
            f.write("Overall Assessment: Both methods have similar performance.\n\n")
        
        f.write("Application Guidelines:\n")
        f.write("- Use Min-Max for: General purpose processing, axis-aligned meshes, \n")
        f.write("                   minimal quantization error, simplicity\n")
        f.write("- Use Unit Sphere for: Rotation-invariant tasks, centered geometry requirements,\n")
        f.write("                      spherical meshes, uniform scaling\n")
    
    print(f"\nComparison document saved: {doc_path}")
    return doc_path


def main():
    """
    Main function to normalize and quantize meshes.
    """
    # Default mesh path (can be changed via command line argument)
    if len(sys.argv) > 1:
        mesh_path = sys.argv[1]
    else:
        # Default to branch.obj in data directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        mesh_path = os.path.join(project_root, "data", "branch.obj")
    
    # Output directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    output_dir = os.path.join(project_root, "outputs")
    
    # Bin size for quantization
    bin_size = 1024
    
    # Whether to visualize (set to False for batch processing)
    visualize = True
    if len(sys.argv) > 2 and sys.argv[2].lower() == '--no-vis':
        visualize = False
    
    try:
        # Process mesh (this loads the mesh internally)
        results = process_mesh(mesh_path, output_dir, bin_size, visualize)
        
        # Create comparison document
        mesh_name = Path(mesh_path).stem
        create_comparison_document(results, mesh_name, output_dir)
        
        print("\n" + "=" * 80)
        print("PROCESSING COMPLETE")
        print("=" * 80)
        print(f"\nOutput files saved in: {output_dir}")
        print("  - Normalized meshes: outputs/normalized/")
        print("  - Quantized meshes: outputs/quantized/")
        print("  - Comparison document: outputs/{mesh_name}_comparison.txt")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

