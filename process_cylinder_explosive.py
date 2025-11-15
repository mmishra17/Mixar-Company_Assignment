"""
Script to process cylinder.obj and explosive.obj for Task 1
"""

import os
import sys

# Import from load_inspect module
from load_inspect import load_and_inspect_mesh, print_statistics, visualize_mesh


def main():
    """
    Main function to process cylinder and explosive meshes.
    """
    # Get script directory and project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    # Process cylinder.obj
    print("=" * 80)
    print("Processing cylinder.obj")
    print("=" * 80)
    cylinder_path = os.path.join(project_root, "cylinder.obj")
    
    if os.path.exists(cylinder_path):
        try:
            mesh, vertices = load_and_inspect_mesh(cylinder_path)
            print_statistics(vertices, "cylinder")
            output_path = os.path.join(project_root, "cylinder.png")
            visualize_mesh(mesh, "cylinder", save_image=True, output_path=output_path)
            print("\n[OK] Completed processing: cylinder")
        except Exception as e:
            print(f"\n[ERROR] Error processing cylinder: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"File not found: {cylinder_path}")
    
    # Process explosive.obj
    print("\n" + "=" * 80)
    print("Processing explosive.obj")
    print("=" * 80)
    explosive_path = os.path.join(project_root, "explosive.obj")
    
    if os.path.exists(explosive_path):
        try:
            mesh, vertices = load_and_inspect_mesh(explosive_path)
            print_statistics(vertices, "explosive")
            output_path = os.path.join(project_root, "explosive.png")
            visualize_mesh(mesh, "explosive", save_image=True, output_path=output_path)
            print("\n[OK] Completed processing: explosive")
        except Exception as e:
            print(f"\n[ERROR] Error processing explosive: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"File not found: {explosive_path}")
    
    print("\n" + "=" * 80)
    print("TASK COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()

