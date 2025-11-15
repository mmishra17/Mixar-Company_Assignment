import open3d as o3d
import numpy as np
import os
import sys
from pathlib import Path

# Import from other modules
from load_inspect import load_and_inspect_mesh
from normalization import (
    normalize_min_max,
    normalize_unit_sphere,
    denormalize_min_max,
    denormalize_unit_sphere,
    apply_normalization_to_mesh
)
from quantize import quantize_vertices, apply_quantization_to_mesh
from error_analysis import (
    compute_mse,
    compute_mae,
    compute_rmse,
    print_error_stats,
    plot_error_per_axis,
    plot_overall_error_comparison
)


def reconstruct_mesh(original_mesh, original_vertices, normalization_method, bin_size=1024):
    """
    Reconstruct mesh by normalizing, quantizing, dequantizing, and denormalizing.
    
    Args:
        original_mesh: Original Open3D mesh object
        original_vertices (np.ndarray): Original vertex coordinates
        normalization_method (str): 'minmax' or 'unitsphere'
        bin_size (int): Number of bins for quantization
    
    Returns:
        tuple: (reconstructed_vertices, reconstructed_mesh, error_stats, params)
    """
    if normalization_method == 'minmax':
        # Normalize
        normalized_vertices, params = normalize_min_max(original_vertices)
        value_range = (0.0, 1.0)
        
        # Quantize (returns quantized integers and dequantized vertices)
        quantized, dequantized_normalized = quantize_vertices(
            normalized_vertices, bin_size, value_range
        )
        
        # Denormalize
        reconstructed_vertices = denormalize_min_max(dequantized_normalized, params)
        
    elif normalization_method == 'unitsphere':
        # Normalize
        normalized_vertices, params = normalize_unit_sphere(original_vertices)
        value_range = (-1.0, 1.0)
        
        # Quantize
        quantized, dequantized_normalized = quantize_vertices(
            normalized_vertices, bin_size, value_range
        )
        
        # Denormalize
        reconstructed_vertices = denormalize_unit_sphere(dequantized_normalized, params)
        
    else:
        raise ValueError(f"Unknown normalization method: {normalization_method}")
    
    # Create reconstructed mesh
    reconstructed_mesh = apply_normalization_to_mesh(original_mesh, reconstructed_vertices)
    
    # Compute error stats
    mse_overall, mse_per_axis = compute_mse(original_vertices, reconstructed_vertices)
    mae_overall, mae_per_axis = compute_mae(original_vertices, reconstructed_vertices)
    rmse_overall, rmse_per_axis = compute_rmse(original_vertices, reconstructed_vertices)
    
    error_stats = {
        'mse_overall': mse_overall,
        'mse_per_axis': mse_per_axis,
        'mae_overall': mae_overall,
        'mae_per_axis': mae_per_axis,
        'rmse_overall': rmse_overall,
        'rmse_per_axis': rmse_per_axis
    }
    
    return reconstructed_vertices, reconstructed_mesh, error_stats, params


def save_reconstructed_mesh(mesh, filepath, format='ply'):
    """
    Save reconstructed mesh to file.
    
    Args:
        mesh: Open3D mesh object
        filepath (str): Path to save the mesh
        format (str): File format ('ply' or 'obj')
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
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


def visualize_reconstructed_meshes(original_mesh, reconstructed_meshes, mesh_name, method_names):
    """
    Visualize original and reconstructed meshes.
    
    Args:
        original_mesh: Original Open3D mesh object
        reconstructed_meshes (list): List of reconstructed mesh objects
        mesh_name (str): Name of the mesh
        method_names (list): List of method names
    """
    print("\n" + "=" * 80)
    print("VISUALIZATION")
    print("=" * 80)
    
    # Visualize original
    print("\n1. Visualizing original mesh...")
    o3d.visualization.draw_geometries([original_mesh], window_name=f"Original: {mesh_name}")
    
    # Visualize each reconstructed mesh
    for i, (reconstructed_mesh, method_name) in enumerate(zip(reconstructed_meshes, method_names)):
        print(f"\n{i+2}. Visualizing reconstructed mesh: {method_name}...")
        o3d.visualization.draw_geometries(
            [reconstructed_mesh],
            window_name=f"Reconstructed ({method_name}): {mesh_name}"
        )
    
    # Visualize comparison (original vs all reconstructions)
    print(f"\n{len(reconstructed_meshes)+2}. Visualizing comparison (Original vs Reconstructions)...")
    all_meshes = [original_mesh] + reconstructed_meshes
    o3d.visualization.draw_geometries(
        all_meshes,
        window_name=f"Comparison: {mesh_name}"
    )


def create_error_analysis_document(error_data, mesh_name, output_dir, bin_size=1024):
    """
    Create an analysis document with conclusions about reconstruction error.
    
    Args:
        error_data (dict): Dictionary with method names as keys and error stats as values
        mesh_name (str): Name of the mesh
        output_dir (str): Output directory for the document
        bin_size (int): Quantization bin size
    """
    doc_path = os.path.join(output_dir, f"{mesh_name}_error_analysis.txt")
    
    with open(doc_path, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("RECONSTRUCTION ERROR ANALYSIS\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Mesh: {mesh_name}\n")
        f.write(f"Quantization bin size: {bin_size}\n\n")
        
        f.write("-" * 80 + "\n")
        f.write("ERROR METRICS SUMMARY\n")
        f.write("-" * 80 + "\n\n")
        
        methods = list(error_data.keys())
        
        for method in methods:
            stats = error_data[method]
            f.write(f"{method}:\n")
            f.write(f"  MSE Overall: {stats['mse_overall']:.8f}\n")
            f.write(f"  MSE Per Axis (X, Y, Z): {stats['mse_per_axis']}\n")
            f.write(f"  MAE Overall: {stats['mae_overall']:.8f}\n")
            f.write(f"  MAE Per Axis (X, Y, Z): {stats['mae_per_axis']}\n")
            f.write(f"  RMSE Overall: {stats['rmse_overall']:.8f}\n")
            f.write(f"  RMSE Per Axis (X, Y, Z): {stats['rmse_per_axis']}\n")
            f.write("\n")
        
        f.write("=" * 80 + "\n")
        f.write("COMPARISON AND ANALYSIS\n")
        f.write("=" * 80 + "\n\n")
        
        # Find best method for each metric
        best_mae_method = min(methods, key=lambda m: error_data[m]['mae_overall'])
        best_mse_method = min(methods, key=lambda m: error_data[m]['mse_overall'])
        best_rmse_method = min(methods, key=lambda m: error_data[m]['rmse_overall'])
        
        f.write("Best Methods:\n")
        f.write(f"  Lowest MAE: {best_mae_method} ({error_data[best_mae_method]['mae_overall']:.8f})\n")
        f.write(f"  Lowest MSE: {best_mse_method} ({error_data[best_mse_method]['mse_overall']:.8f})\n")
        f.write(f"  Lowest RMSE: {best_rmse_method} ({error_data[best_rmse_method]['rmse_overall']:.8f})\n\n")
        
        # Compare methods
        f.write("Error Comparison:\n")
        for i, method1 in enumerate(methods):
            for method2 in methods[i+1:]:
                mae1 = error_data[method1]['mae_overall']
                mae2 = error_data[method2]['mae_overall']
                
                if mae1 < mae2:
                    better_method = method1
                    worse_method = method2
                    better_mae = mae1
                    worse_mae = mae2
                else:
                    better_method = method2
                    worse_method = method1
                    better_mae = mae2
                    worse_mae = mae1
                
                # Calculate improvement percentage
                mae_improvement = ((worse_mae - better_mae) / worse_mae) * 100
                
                f.write(f"  {method1} vs {method2}:\n")
                f.write(f"    {better_method} has {mae_improvement:.2f}% lower MAE\n")
                f.write(f"    {better_method} MAE: {better_mae:.8f}\n")
                f.write(f"    {worse_method} MAE: {worse_mae:.8f}\n")
        f.write("\n")
        
        # Analyze error per axis
        f.write("Error Distribution Per Axis:\n")
        for method in methods:
            mae_per_axis = error_data[method]['mae_per_axis']
            f.write(f"  {method}:\n")
            f.write(f"    X-axis MAE: {mae_per_axis[0]:.8f}\n")
            f.write(f"    Y-axis MAE: {mae_per_axis[1]:.8f}\n")
            f.write(f"    Z-axis MAE: {mae_per_axis[2]:.8f}\n")
            f.write(f"    Axis with highest error: {['X', 'Y', 'Z'][np.argmax(mae_per_axis)]}\n")
            f.write(f"    Axis with lowest error: {['X', 'Y', 'Z'][np.argmin(mae_per_axis)]}\n")
        f.write("\n")
        
        f.write("=" * 80 + "\n")
        f.write("CONCLUSION\n")
        f.write("=" * 80 + "\n\n")
        
        # Determine which method is best overall
        best_overall = best_mae_method  # Use MAE as primary metric
        
        f.write(f"Which normalization and quantization combination gives the least error?\n")
        f.write(f"\nBased on the analysis, {best_overall} normalization with quantization ")
        f.write(f"(bin size={bin_size}) produces the least reconstruction error.\n")
        f.write(f"Specifically:\n")
        f.write(f"- MAE: {error_data[best_overall]['mae_overall']:.8f}\n")
        f.write(f"- MSE: {error_data[best_overall]['mse_overall']:.8f}\n")
        f.write(f"- RMSE: {error_data[best_overall]['rmse_overall']:.8f}\n\n")
        
        f.write("What pattern do you observe?\n\n")
        
        # Analyze patterns
        if best_overall == 'Min-Max':
            f.write("1. Min-Max normalization generally produces lower reconstruction error because:\n")
            f.write("   - It uses the full [0, 1] range more efficiently for quantization\n")
            f.write("   - The quantization process is more direct (no range shifting needed)\n")
            f.write("   - Better precision preservation in the normalized space\n\n")
        else:
            f.write("1. Unit Sphere normalization may produce lower error for certain meshes because:\n")
            f.write("   - It preserves geometric proportions more uniformly\n")
            f.write("   - Centering at origin can help with error distribution\n\n")
        
        # Check if errors are similar
        mae_values = [error_data[m]['mae_overall'] for m in methods]
        mae_ratio_max = max(mae_values) / min(mae_values)
        
        if mae_ratio_max < 1.5:
            f.write("2. The error difference between methods is relatively small (< 1.5x), ")
            f.write("indicating that both normalization methods perform similarly for this mesh.\n\n")
        else:
            f.write(f"2. There is a significant error difference ({mae_ratio_max:.2f}x) between methods, ")
            f.write("indicating that the choice of normalization method matters for this mesh type.\n\n")
        
        # Analyze axis-wise patterns
        all_mae_per_axis = {m: error_data[m]['mae_per_axis'] for m in methods}
        axis_errors = {
            'X': [all_mae_per_axis[m][0] for m in methods],
            'Y': [all_mae_per_axis[m][1] for m in methods],
            'Z': [all_mae_per_axis[m][2] for m in methods]
        }
        
        max_axis_error = max([max(errors) for errors in axis_errors.values()])
        min_axis_error = min([min(errors) for errors in axis_errors.values()])
        axis_ratio = max_axis_error / min_axis_error if min_axis_error > 0 else 0
        
        f.write("3. Error distribution across axes:\n")
        f.write(f"   - Error varies across axes by up to {axis_ratio:.2f}x\n")
        f.write("   - This suggests that the mesh geometry has different scales or complexities ")
        f.write("along different axes, which affects quantization precision.\n\n")
        
        f.write("4. Recommendations:\n")
        f.write(f"   - For this mesh type, use {best_overall} normalization for minimal error\n")
        f.write(f"   - Consider the application requirements: Min-Max is better for axis-aligned ")
        f.write("meshes, while Unit Sphere is better for rotation-invariant applications\n")
        f.write(f"   - The quantization bin size of {bin_size} provides good balance between ")
        f.write("precision and storage efficiency\n")
    
    print(f"\nError analysis document saved: {doc_path}")
    return doc_path


def process_reconstruction(mesh_path, output_dir, bin_size=1024, visualize=True):
    """
    Process mesh reconstruction and error analysis.
    
    Args:
        mesh_path (str): Path to input mesh file
        output_dir (str): Output directory for saved meshes and plots
        bin_size (int): Number of bins for quantization
        visualize (bool): Whether to visualize the meshes
    """
    # Load mesh
    print("=" * 80)
    print("Loading mesh...")
    print("=" * 80)
    mesh, vertices = load_and_inspect_mesh(mesh_path)
    mesh_name = Path(mesh_path).stem
    
    # Create output directories
    reconstructed_dir = os.path.join(output_dir, "reconstructed")
    plots_dir = os.path.join(output_dir, "plots")
    os.makedirs(reconstructed_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)
    
    # Process both normalization methods
    methods = ['minmax', 'unitsphere']
    method_names = ['Min-Max', 'Unit Sphere']
    
    reconstructed_meshes = []
    error_data = {}
    
    for method, method_name in zip(methods, method_names):
        print("\n" + "=" * 80)
        print(f"Processing: {method_name} Normalization")
        print("=" * 80)
        
        # Reconstruct mesh
        reconstructed_vertices, reconstructed_mesh, error_stats, params = reconstruct_mesh(
            mesh, vertices, method, bin_size
        )
        
        # Print error stats
        print_error_stats(vertices, reconstructed_vertices, method_name)
        
        # Save reconstructed mesh
        reconstructed_path = os.path.join(reconstructed_dir, f"{mesh_name}_{method}_reconstructed.ply")
        save_reconstructed_mesh(reconstructed_mesh, reconstructed_path, format='ply')
        
        # Store results
        reconstructed_meshes.append(reconstructed_mesh)
        error_data[method_name] = error_stats
    
    # Plot errors
    print("\n" + "=" * 80)
    print("Generating error plots...")
    print("=" * 80)
    plot_error_per_axis(error_data, plots_dir, mesh_name)
    plot_overall_error_comparison(error_data, plots_dir, mesh_name)
    
    # Visualize if requested
    if visualize:
        visualize_reconstructed_meshes(mesh, reconstructed_meshes, mesh_name, method_names)
    
    # Create analysis document
    print("\n" + "=" * 80)
    print("Creating error analysis document...")
    print("=" * 80)
    create_error_analysis_document(error_data, mesh_name, output_dir, bin_size)
    
    return error_data


def main():
    """
    Main function to reconstruct meshes and analyze errors.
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
        # Process reconstruction and error analysis
        error_data = process_reconstruction(mesh_path, output_dir, bin_size, visualize)
        
        print("\n" + "=" * 80)
        print("PROCESSING COMPLETE")
        print("=" * 80)
        print(f"\nOutput files saved in: {output_dir}")
        print("  - Reconstructed meshes: outputs/reconstructed/")
        print("  - Error plots: outputs/plots/")
        print("  - Error analysis document: outputs/{mesh_name}_error_analysis.txt")
        
        # Print summary
        print("\n" + "=" * 80)
        print("ERROR SUMMARY")
        print("=" * 80)
        for method_name, stats in error_data.items():
            print(f"\n{method_name}:")
            print(f"  MAE: {stats['mae_overall']:.8f}")
            print(f"  MSE: {stats['mse_overall']:.8f}")
            print(f"  RMSE: {stats['rmse_overall']:.8f}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

