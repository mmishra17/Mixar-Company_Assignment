# 3D Mesh Preprocessing Pipeline

A comprehensive pipeline for processing 3D mesh files through normalization, quantization, and error analysis. This project implements three main tasks:

1. **Task 1**: Load and inspect mesh data
2. **Task 2**: Normalize and quantize meshes using two different methods
3. **Task 3**: Dequantize, denormalize, and measure reconstruction errors

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Output Files](#output-files)
- [Key Observations](#key-observations)
- [Results Summary](#results-summary)

## Features

- **Mesh Loading**: Load and inspect .obj mesh files with detailed statistics
- **Normalization Methods**: 
  - Min-Max normalization (scales to [0, 1])
  - Unit Sphere normalization (centers and scales to unit sphere)
- **Quantization**: Quantize normalized vertices with configurable bin size (default: 1024)
- **Error Analysis**: Compute MSE, MAE, and RMSE for reconstruction accuracy
- **Visualization**: Visualize original, normalized, quantized, and reconstructed meshes
- **Batch Processing**: Process multiple meshes in a single run
- **Comprehensive Reporting**: Generate comparison documents and error analysis reports

## Requirements

- Python 3.8 or higher
- Required packages:
  - `open3d` - For mesh loading, processing, and visualization
  - `numpy` - For numerical computations
  - `matplotlib` - For error visualization plots

## Installation

**Note**: The virtual environment (`.venv`) is not included in this submission to keep the package size under 25 MB. You will need to create your own virtual environment.

1. **Clone or navigate to the project directory**:
   ```bash
   cd mesh_preproc
   ```

2. **Create and activate a virtual environment** (required):
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\Activate.ps1

   # Linux/Mac
   python -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install open3d numpy matplotlib
   ```

## Usage

### Task 1: Load and Inspect Mesh

Load a mesh file and print basic statistics:

```bash
# Process default mesh (branch.obj)
python src/load_inspect.py

# Process a specific mesh
python src/load_inspect.py data/girl.obj
```

**Output**: Prints vertex count, min, max, mean, and standard deviation per axis (X, Y, Z).

### Task 2: Normalize and Quantize Mesh

Normalize and quantize a mesh using both methods:

```bash
# Process default mesh with visualization
python src/normalize_quantize.py

# Process without visualization (faster for batch processing)
python src/normalize_quantize.py data/branch.obj --no-vis

# Process a specific mesh
python src/normalize_quantize.py data/girl.obj
```

**Output**: 
- Normalized meshes (Min-Max and Unit Sphere)
- Quantized meshes (Min-Max and Unit Sphere)
- Comparison document analyzing which method preserves structure better

### Task 3: Reconstruct and Measure Error

Reconstruct meshes and measure reconstruction errors:

```bash
# Process default mesh with visualization
python src/reconstruct_error.py

# Process without visualization
python src/reconstruct_error.py data/branch.obj --no-vis

# Process a specific mesh
python src/reconstruct_error.py data/girl.obj
```

**Output**:
- Reconstructed meshes (Min-Max and Unit Sphere)
- Error plots (per-axis and overall comparison)
- Error analysis document with conclusions

### Batch Processing: Process All Meshes

Process all .obj files in the data directory:

```bash
# Process all meshes (all tasks, no visualization)
python src/run_pipeline.py

# Process all meshes with visualization (will show windows for each mesh)
python src/run_pipeline.py --vis

# Skip specific tasks
python src/run_pipeline.py --skip-task1        # Skip Task 1
python src/run_pipeline.py --skip-task2        # Skip Task 2
python src/run_pipeline.py --skip-task3        # Skip Task 3
```

**Output**: Processes all valid mesh files and generates outputs for each mesh.

## Project Structure

```
mesh_preproc/
├── data/                          # Input mesh files (.obj)
│   ├── branch.obj
│   ├── cylinder.obj
│   ├── explosive.obj
│   ├── fence.obj
│   ├── girl.obj
│   ├── person.obj
│   ├── table.obj
│   └── talwar.obj
├── src/                           # Source code
│   ├── load_inspect.py           # Task 1: Load and inspect meshes
│   ├── normalization.py          # Normalization functions
│   ├── quantize.py               # Quantization functions
│   ├── normalize_quantize.py     # Task 2: Normalize and quantize
│   ├── error_analysis.py         # Error computation and plotting
│   ├── reconstruct_error.py      # Task 3: Reconstruct and measure error
│   └── run_pipeline.py           # Batch processing pipeline
├── outputs/                       # Generated output files
│   ├── normalized/               # Normalized meshes
│   ├── quantized/                # Quantized meshes
│   ├── reconstructed/            # Reconstructed meshes
│   ├── plots/                    # Error visualization plots
│   ├── *.txt                     # Analysis documents
│   └── processing_summary.txt    # Batch processing summary
├── README.md                     # This file
├── report.pdf                    # Project report
└── branch.png                    # Example visualization

Note: The virtual environment (.venv) and Python cache files (__pycache__) 
are not included to keep the submission size under 25 MB. Create your own 
virtual environment following the Installation instructions above.
```

## Output Files

For each processed mesh, the following files are generated:

### Normalized Meshes
- `{mesh_name}_minmax.ply` - Min-Max normalized mesh
- `{mesh_name}_unitsphere.ply` - Unit Sphere normalized mesh

### Quantized Meshes
- `{mesh_name}_minmax_quantized.ply` - Min-Max quantized mesh
- `{mesh_name}_unitsphere_quantized.ply` - Unit Sphere quantized mesh

### Reconstructed Meshes
- `{mesh_name}_minmax_reconstructed.ply` - Min-Max reconstructed mesh
- `{mesh_name}_unitsphere_reconstructed.ply` - Unit Sphere reconstructed mesh

### Plots
- `{mesh_name}_error_per_axis.png` - Error per axis (X, Y, Z) comparison
- `{mesh_name}_error_overall.png` - Overall error comparison

### Analysis Documents
- `{mesh_name}_comparison.txt` - Normalization method comparison
- `{mesh_name}_error_analysis.txt` - Error analysis and conclusions

## Key Observations

### 1. Normalization Method Performance

**Min-Max Normalization:**
- Preserves original aspect ratios proportionally
- Maps coordinates directly to [0, 1] range
- Simpler quantization process (direct mapping)
- Better for axis-aligned meshes
- Generally has lower quantization error in normalized space

**Unit Sphere Normalization:**
- Centers mesh at origin (good for rotation-invariant applications)
- Preserves shape proportions uniformly in all directions
- Maps coordinates to [-1, 1] range (requires range adjustment for quantization)
- Better for spherical or rotation-invariant meshes
- May have slightly higher quantization error due to wider range

### 2. Reconstruction Error Patterns

Based on analysis of 8 processed meshes:

- **Error Magnitude**: Reconstruction errors are very small (typically < 0.001 in MAE)
- **Method Comparison**: The difference between Min-Max and Unit Sphere methods is relatively small (< 1.5x in most cases)
- **Axis Distribution**: Error distribution varies across axes, typically by up to 1.08x, indicating different geometric complexities along different axes
- **Best Method**: Results vary by mesh type:
  - **Unit Sphere** tends to perform slightly better for meshes with more uniform geometry
  - **Min-Max** performs better for axis-aligned meshes with clear bounding boxes

### 3. Quantization Impact

- **Bin Size 1024**: Provides excellent balance between precision and storage efficiency
- **Quantization Error**: Very low (typically < 0.001 in normalized space)
- **Error Propagation**: Quantization errors are well-preserved through the reconstruction pipeline
- **Practical Impact**: Errors are negligible for most applications, indicating effective quantization

### 4. Mesh-Specific Observations

Based on the processed meshes:

- **Complex/Organic Meshes** (girl.obj, person.obj, branch.obj):
  - Unit Sphere normalization performs significantly better (up to 23% lower error)
  - Show more variation in error across axes (up to 1.34x difference)
  - Benefit from uniform proportion preservation
  
- **Simple/Geometric Meshes** (cylinder.obj, table.obj, talwar.obj):
  - Min-Max normalization often performs better or equally well
  - Show more uniform error distribution
  - Benefit from direct axis-aligned scaling
  
- **Irregular Meshes** (explosive.obj, fence.obj):
  - Unit Sphere normalization performs better
  - Error distribution reflects geometric complexity
  - Benefit from centered normalization approach

### 5. Performance Comparison Examples

**Best Case - Unit Sphere (girl.obj)**:
- Unit Sphere MAE: 0.00026322 (23.27% better than Min-Max)
- Min-Max MAE: 0.00034306
- Significant improvement for complex organic shapes

**Best Case - Min-Max (cylinder.obj)**:
- Min-Max MAE: 0.00028206
- Unit Sphere MAE: Higher (exact value in analysis document)
- Better for simple geometric shapes

**Typical Case (branch.obj)**:
- Unit Sphere MAE: 0.00063161 (3.30% better)
- Min-Max MAE: 0.00065316
- Small but consistent improvement

### 6. Computational Efficiency

- Processing time is primarily dependent on mesh complexity (number of vertices)
- Batch processing efficiently handles multiple meshes
- Visualization can be disabled for faster batch processing
- Typical processing time: < 1 second per mesh (without visualization)

## Results Summary

### Processed Meshes: 8 meshes
1. branch.obj - 1,365 vertices
2. cylinder.obj
3. explosive.obj
4. fence.obj
5. girl.obj
6. person.obj
7. table.obj
8. talwar.obj

### Generated Files: 81 files total
- 16 normalized meshes (8 meshes × 2 methods)
- 16 quantized meshes (8 meshes × 2 methods)
- 16 reconstructed meshes (8 meshes × 2 methods)
- 16 error plots (8 meshes × 2 plot types)
- 16 analysis documents (8 meshes × 2 document types)
- 1 processing summary

### Key Findings

Based on analysis of 8 processed meshes:

1. **Both normalization methods perform well** with reconstruction errors typically < 0.001 (MAE)

2. **Method performance varies by mesh type**:
   - **Unit Sphere performs better** for: branch, explosive, fence, girl, person (5 meshes)
   - **Min-Max performs better** for: cylinder, table, talwar (3 meshes)
   - The difference is typically small (3-23% improvement), indicating both methods are viable

3. **Error magnitudes**:
   - MAE ranges from 0.00023 to 0.00064 (very low reconstruction errors)
   - MSE ranges from 0.00000008 to 0.00000057
   - Errors are negligible for most practical applications

4. **Error distribution across axes**:
   - Error varies by up to 1.34x across different axes
   - This indicates different geometric complexities along X, Y, Z axes
   - Unit Sphere tends to have more uniform error distribution

5. **Quantization with 1024 bins**:
   - Provides excellent precision (errors < 0.001)
   - Maintains good storage efficiency
   - Suitable for most 3D mesh applications

6. **Choice of normalization method**:
   - **Min-Max**: Better for simple, axis-aligned geometries (cylinders, tables, simple objects)
   - **Unit Sphere**: Better for complex, organic shapes (people, characters, irregular objects)
   - Consider mesh geometry characteristics when choosing a method

## Troubleshooting

### Common Issues

1. **Module not found errors**:
   - **First-time setup**: Create a virtual environment (see Installation section above)
   - Ensure virtual environment is activated
   - Install dependencies: `pip install open3d numpy matplotlib`

2. **Mesh loading errors**:
   - Verify mesh file exists and is a valid .obj file
   - Check that the file is not empty or corrupted

3. **Visualization not working**:
   - Ensure display is available (not running on headless server)
   - Use `--no-vis` flag to skip visualization

4. **Encoding errors** (Windows):
   - The code handles UTF-8 encoding properly
   - If issues persist, ensure Python is using UTF-8 encoding

## License

This project is provided as-is for educational and research purposes.

## Author

Mesh Preprocessing Pipeline - 3D Mesh Analysis and Processing

---

For questions or issues, please refer to the analysis documents in the `outputs/` directory for detailed results and conclusions.

