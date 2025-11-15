import os
import sys
import glob
from pathlib import Path

# Import task modules
from load_inspect import load_and_inspect_mesh, print_statistics
from normalize_quantize import process_mesh as normalize_quantize_mesh, create_comparison_document
from reconstruct_error import process_reconstruction


def find_obj_files(data_dir):
    """
    Find all .obj files in the data directory.
    
    Args:
        data_dir (str): Path to data directory
    
    Returns:
        list: List of .obj file paths
    """
    obj_pattern = os.path.join(data_dir, "*.obj")
    obj_files = glob.glob(obj_pattern)
    return sorted(obj_files)


def process_all_meshes(data_dir, output_dir, bin_size=1024, visualize=False, 
                       skip_task1=False, skip_task2=False, skip_task3=False):
    """
    Process all .obj files in the data directory through all tasks.
    
    Args:
        data_dir (str): Path to data directory
        output_dir (str): Output directory for results
        bin_size (int): Quantization bin size
        visualize (bool): Whether to visualize meshes
        skip_task1 (bool): Skip Task 1 (load and inspect)
        skip_task2 (bool): Skip Task 2 (normalize and quantize)
        skip_task3 (bool): Skip Task 3 (reconstruct and error analysis)
    """
    # Find all .obj files
    obj_files = find_obj_files(data_dir)
    
    if not obj_files:
        print(f"No .obj files found in {data_dir}")
        return
    
    print("=" * 80)
    print("BATCH PROCESSING PIPELINE")
    print("=" * 80)
    print(f"\nFound {len(obj_files)} mesh files:")
    for obj_file in obj_files:
        print(f"  - {Path(obj_file).name}")
    print()
    
    # Process each mesh
    for i, mesh_path in enumerate(obj_files, 1):
        mesh_name = Path(mesh_path).stem
        print("\n" + "=" * 80)
        print(f"Processing mesh {i}/{len(obj_files)}: {mesh_name}")
        print("=" * 80)
        
        try:
            # Task 1: Load and Inspect
            if not skip_task1:
                print(f"\n[Task 1] Loading and inspecting: {mesh_name}")
                mesh, vertices = load_and_inspect_mesh(mesh_path)
                print_statistics(vertices, mesh_name)
            else:
                print(f"\n[Task 1] Skipped")
                mesh, vertices = load_and_inspect_mesh(mesh_path)
            
            # Task 2: Normalize and Quantize
            if not skip_task2:
                print(f"\n[Task 2] Normalizing and quantizing: {mesh_name}")
                results = normalize_quantize_mesh(mesh_path, output_dir, bin_size, False)
                mesh_name_path = Path(mesh_path).stem
                create_comparison_document(results, mesh_name_path, output_dir)
            else:
                print(f"\n[Task 2] Skipped")
            
            # Task 3: Reconstruct and Error Analysis
            if not skip_task3:
                print(f"\n[Task 3] Reconstructing and analyzing errors: {mesh_name}")
                error_data = process_reconstruction(mesh_path, output_dir, bin_size, False)
            else:
                print(f"\n[Task 3] Skipped")
            
            print(f"\n[OK] Completed processing: {mesh_name}")
            
        except Exception as e:
            print(f"\n[ERROR] Error processing {mesh_name}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print("\n" + "=" * 80)
    print("BATCH PROCESSING COMPLETE")
    print("=" * 80)
    print(f"\nProcessed {len(obj_files)} mesh files")
    print(f"Output files saved in: {output_dir}")
    print("  - Normalized meshes: outputs/normalized/")
    print("  - Quantized meshes: outputs/quantized/")
    print("  - Reconstructed meshes: outputs/reconstructed/")
    print("  - Error plots: outputs/plots/")
    print("  - Analysis documents: outputs/*.txt")


def create_summary_report(output_dir, data_dir):
    """
    Create a summary report of all processed meshes.
    
    Args:
        output_dir (str): Output directory
        data_dir (str): Data directory
    """
    obj_files = find_obj_files(data_dir)
    summary_path = os.path.join(output_dir, "processing_summary.txt")
    
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("PROCESSING SUMMARY REPORT\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Total meshes processed: {len(obj_files)}\n\n")
        f.write("Processed meshes:\n")
        for obj_file in obj_files:
            mesh_name = Path(obj_file).name
            f.write(f"  - {mesh_name}\n")
        f.write("\n")
        f.write("Generated files for each mesh:\n")
        f.write("  - Normalized meshes (Min-Max and Unit Sphere)\n")
        f.write("  - Quantized meshes (Min-Max and Unit Sphere)\n")
        f.write("  - Reconstructed meshes (Min-Max and Unit Sphere)\n")
        f.write("  - Error plots (per-axis and overall comparison)\n")
        f.write("  - Comparison documents (normalization and error analysis)\n")
        f.write("\n")
        f.write("Output directories:\n")
        f.write(f"  - {os.path.join(output_dir, 'normalized')}\n")
        f.write(f"  - {os.path.join(output_dir, 'quantized')}\n")
        f.write(f"  - {os.path.join(output_dir, 'reconstructed')}\n")
        f.write(f"  - {os.path.join(output_dir, 'plots')}\n")
    
    print(f"\nSummary report saved: {summary_path}")


def main():
    """
    Main function to run the complete pipeline on all meshes.
    """
    # Get script directory and project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    # Set up paths
    data_dir = os.path.join(project_root, "data")
    output_dir = os.path.join(project_root, "outputs")
    
    # Parse command line arguments
    visualize = False
    skip_task1 = False
    skip_task2 = False
    skip_task3 = False
    
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if arg == '--vis':
                visualize = True
            elif arg == '--skip-task1':
                skip_task1 = True
            elif arg == '--skip-task2':
                skip_task2 = True
            elif arg == '--skip-task3':
                skip_task3 = True
            elif arg.startswith('--data-dir='):
                data_dir = arg.split('=')[1]
            elif arg.startswith('--output-dir='):
                output_dir = arg.split('=')[1]
    
    # Bin size for quantization
    bin_size = 1024
    
    # Process all meshes
    process_all_meshes(
        data_dir, 
        output_dir, 
        bin_size, 
        visualize,
        skip_task1,
        skip_task2,
        skip_task3
    )
    
    # Create summary report
    create_summary_report(output_dir, data_dir)


if __name__ == "__main__":
    main()

