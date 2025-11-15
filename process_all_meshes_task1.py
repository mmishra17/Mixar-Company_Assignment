"""
Script to process all OBJ files for Task 1: Load and Inspect Mesh
Generates statistics and images for each mesh file.
"""

import os
import sys
import glob
from pathlib import Path

# Import from load_inspect module
from load_inspect import load_and_inspect_mesh, print_statistics, visualize_mesh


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


def process_all_meshes_task1(data_dir, output_dir=None, save_images=True):
    """
    Process all .obj files for Task 1: Load and Inspect.
    
    Args:
        data_dir (str): Path to data directory
        output_dir (str): Directory to save images (if None, saves in project root)
        save_images (bool): Whether to save images
    """
    # Find all .obj files
    obj_files = find_obj_files(data_dir)
    
    if not obj_files:
        print(f"No .obj files found in {data_dir}")
        return
    
    print("=" * 80)
    print("TASK 1: LOAD AND INSPECT MESHES")
    print("=" * 80)
    print(f"\nFound {len(obj_files)} mesh files:")
    for obj_file in obj_files:
        print(f"  - {Path(obj_file).name}")
    print()
    
    # Set up output directory
    if output_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        output_dir = project_root
    
    # Process each mesh
    for i, mesh_path in enumerate(obj_files, 1):
        mesh_name = Path(mesh_path).stem
        
        print("\n" + "=" * 80)
        print(f"Processing mesh {i}/{len(obj_files)}: {mesh_name}")
        print("=" * 80)
        
        try:
            # Load and inspect mesh
            mesh, vertices = load_and_inspect_mesh(mesh_path)
            
            # Print statistics
            print_statistics(vertices, mesh_name)
            
            # Save image if requested
            if save_images:
                output_path = os.path.join(output_dir, f"{mesh_name}.png")
                visualize_mesh(mesh, mesh_name, save_image=True, output_path=output_path)
            
            print(f"\n[OK] Completed processing: {mesh_name}")
            
        except Exception as e:
            print(f"\n[ERROR] Error processing {mesh_name}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print("\n" + "=" * 80)
    print("TASK 1 COMPLETE")
    print("=" * 80)
    print(f"\nProcessed {len(obj_files)} mesh files")
    if save_images:
        print(f"Images saved in: {output_dir}")


def main():
    """
    Main function to process all meshes for Task 1.
    """
    # Get script directory and project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    # Set up paths
    data_dir = os.path.join(project_root, "data")
    output_dir = project_root  # Save images in project root
    
    # Parse command line arguments
    save_images = True
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if arg == '--no-images':
                save_images = False
            elif arg.startswith('--data-dir='):
                data_dir = arg.split('=')[1]
            elif arg.startswith('--output-dir='):
                output_dir = arg.split('=')[1]
    
    # Process all meshes
    process_all_meshes_task1(data_dir, output_dir, save_images)


if __name__ == "__main__":
    main()

