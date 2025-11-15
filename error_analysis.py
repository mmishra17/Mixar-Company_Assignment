import numpy as np
import matplotlib.pyplot as plt
import os


def compute_mse(original, reconstructed):
    """
    Compute Mean Squared Error (MSE) between original and reconstructed vertices.
    
    Args:
        original (np.ndarray): Original vertex coordinates (N x 3)
        reconstructed (np.ndarray): Reconstructed vertex coordinates (N x 3)
    
    Returns:
        float: Overall MSE
        np.ndarray: MSE per axis (3,)
    """
    original = np.asarray(original, dtype=np.float64)
    reconstructed = np.asarray(reconstructed, dtype=np.float64)
    
    # Compute squared error
    squared_error = (original - reconstructed) ** 2
    
    # MSE per axis
    mse_per_axis = squared_error.mean(axis=0)
    
    # Overall MSE
    mse_overall = squared_error.mean()
    
    return mse_overall, mse_per_axis


def compute_mae(original, reconstructed):
    """
    Compute Mean Absolute Error (MAE) between original and reconstructed vertices.
    
    Args:
        original (np.ndarray): Original vertex coordinates (N x 3)
        reconstructed (np.ndarray): Reconstructed vertex coordinates (N x 3)
    
    Returns:
        float: Overall MAE
        np.ndarray: MAE per axis (3,)
    """
    original = np.asarray(original, dtype=np.float64)
    reconstructed = np.asarray(reconstructed, dtype=np.float64)
    
    # Compute absolute error
    absolute_error = np.abs(original - reconstructed)
    
    # MAE per axis
    mae_per_axis = absolute_error.mean(axis=0)
    
    # Overall MAE
    mae_overall = absolute_error.mean()
    
    return mae_overall, mae_per_axis


def compute_rmse(original, reconstructed):
    """
    Compute Root Mean Squared Error (RMSE) between original and reconstructed vertices.
    
    Args:
        original (np.ndarray): Original vertex coordinates (N x 3)
        reconstructed (np.ndarray): Reconstructed vertex coordinates (N x 3)
    
    Returns:
        float: Overall RMSE
        np.ndarray: RMSE per axis (3,)
    """
    mse_overall, mse_per_axis = compute_mse(original, reconstructed)
    rmse_overall = np.sqrt(mse_overall)
    rmse_per_axis = np.sqrt(mse_per_axis)
    
    return rmse_overall, rmse_per_axis


def print_error_stats(original, reconstructed, method_name):
    """
    Print error statistics for a reconstruction method.
    
    Args:
        original (np.ndarray): Original vertex coordinates
        reconstructed (np.ndarray): Reconstructed vertex coordinates
        method_name (str): Name of the method
    """
    mse_overall, mse_per_axis = compute_mse(original, reconstructed)
    mae_overall, mae_per_axis = compute_mae(original, reconstructed)
    rmse_overall, rmse_per_axis = compute_rmse(original, reconstructed)
    
    print("\n" + "=" * 60)
    print(f"Reconstruction Error: {method_name}")
    print("=" * 60)
    print(f"\nMean Squared Error (MSE):")
    print(f"  Overall: {mse_overall:.8f}")
    print(f"  Per axis (X, Y, Z): {mse_per_axis}")
    print(f"\nMean Absolute Error (MAE):")
    print(f"  Overall: {mae_overall:.8f}")
    print(f"  Per axis (X, Y, Z): {mae_per_axis}")
    print(f"\nRoot Mean Squared Error (RMSE):")
    print(f"  Overall: {rmse_overall:.8f}")
    print(f"  Per axis (X, Y, Z): {rmse_per_axis}")
    print("=" * 60)
    
    return {
        'mse_overall': mse_overall,
        'mse_per_axis': mse_per_axis,
        'mae_overall': mae_overall,
        'mae_per_axis': mae_per_axis,
        'rmse_overall': rmse_overall,
        'rmse_per_axis': rmse_per_axis
    }


def plot_error_per_axis(error_data, output_dir, mesh_name):
    """
    Plot reconstruction error per axis (X, Y, Z) for different methods.
    
    Args:
        error_data (dict): Dictionary with method names as keys and error stats as values
        output_dir (str): Output directory for plots
        mesh_name (str): Name of the mesh
    """
    os.makedirs(output_dir, exist_ok=True)
    
    methods = list(error_data.keys())
    axes = ['X', 'Y', 'Z']
    
    # Prepare data
    mae_per_axis = {method: error_data[method]['mae_per_axis'] for method in methods}
    mse_per_axis = {method: error_data[method]['mse_per_axis'] for method in methods}
    rmse_per_axis = {method: error_data[method]['rmse_per_axis'] for method in methods}
    
    # Create figure with subplots
    fig, axes_plots = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle(f'Reconstruction Error Per Axis - {mesh_name}', fontsize=14, fontweight='bold')
    
    x_pos = np.arange(len(axes))
    width = 0.35
    colors = ['steelblue', 'coral', 'mediumseagreen', 'gold', 'plum']
    
    # Plot MAE
    ax1 = axes_plots[0]
    for i, method in enumerate(methods):
        offset = (i - len(methods)/2 + 0.5) * width / len(methods)
        ax1.bar(x_pos + offset, mae_per_axis[method], width/len(methods), 
                label=method, alpha=0.8, color=colors[i % len(colors)])
    ax1.set_xlabel('Axis', fontsize=11)
    ax1.set_ylabel('Mean Absolute Error (MAE)', fontsize=11)
    ax1.set_title('MAE Per Axis', fontsize=12, fontweight='bold')
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(axes)
    ax1.legend(fontsize=9)
    ax1.grid(True, alpha=0.3, axis='y')
    ax1.set_axisbelow(True)
    
    # Plot MSE
    ax2 = axes_plots[1]
    for i, method in enumerate(methods):
        offset = (i - len(methods)/2 + 0.5) * width / len(methods)
        ax2.bar(x_pos + offset, mse_per_axis[method], width/len(methods), 
                label=method, alpha=0.8, color=colors[i % len(colors)])
    ax2.set_xlabel('Axis', fontsize=11)
    ax2.set_ylabel('Mean Squared Error (MSE)', fontsize=11)
    ax2.set_title('MSE Per Axis', fontsize=12, fontweight='bold')
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(axes)
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.3, axis='y')
    ax2.set_axisbelow(True)
    
    # Plot RMSE
    ax3 = axes_plots[2]
    for i, method in enumerate(methods):
        offset = (i - len(methods)/2 + 0.5) * width / len(methods)
        ax3.bar(x_pos + offset, rmse_per_axis[method], width/len(methods), 
                label=method, alpha=0.8, color=colors[i % len(colors)])
    ax3.set_xlabel('Axis', fontsize=11)
    ax3.set_ylabel('Root Mean Squared Error (RMSE)', fontsize=11)
    ax3.set_title('RMSE Per Axis', fontsize=12, fontweight='bold')
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels(axes)
    ax3.legend(fontsize=9)
    ax3.grid(True, alpha=0.3, axis='y')
    ax3.set_axisbelow(True)
    
    plt.tight_layout()
    
    # Save plot
    plot_path = os.path.join(output_dir, f"{mesh_name}_error_per_axis.png")
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"  Saved error plot: {plot_path}")
    plt.close()


def plot_overall_error_comparison(error_data, output_dir, mesh_name):
    """
    Plot overall error comparison for different methods.
    
    Args:
        error_data (dict): Dictionary with method names as keys and error stats as values
        output_dir (str): Output directory for plots
        mesh_name (str): Name of the mesh
    """
    os.makedirs(output_dir, exist_ok=True)
    
    methods = list(error_data.keys())
    
    # Prepare data
    mae_overall = [error_data[method]['mae_overall'] for method in methods]
    mse_overall = [error_data[method]['mse_overall'] for method in methods]
    rmse_overall = [error_data[method]['rmse_overall'] for method in methods]
    
    # Create figure with subplots
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle(f'Overall Reconstruction Error Comparison - {mesh_name}', 
                 fontsize=14, fontweight='bold')
    
    x_pos = np.arange(len(methods))
    width = 0.6
    
    colors_bar = ['steelblue', 'coral', 'mediumseagreen']
    
    # Plot MAE
    bars1 = axes[0].bar(x_pos, mae_overall, width, alpha=0.8, color=colors_bar[0])
    axes[0].set_xlabel('Method', fontsize=11)
    axes[0].set_ylabel('Mean Absolute Error (MAE)', fontsize=11)
    axes[0].set_title('Overall MAE', fontsize=12, fontweight='bold')
    axes[0].set_xticks(x_pos)
    axes[0].set_xticklabels(methods, rotation=45, ha='right', fontsize=10)
    axes[0].grid(True, alpha=0.3, axis='y')
    axes[0].set_axisbelow(True)
    # Add value labels on bars
    for i, (bar, val) in enumerate(zip(bars1, mae_overall)):
        axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    f'{val:.2e}', ha='center', va='bottom', fontsize=8)
    
    # Plot MSE
    bars2 = axes[1].bar(x_pos, mse_overall, width, alpha=0.8, color=colors_bar[1])
    axes[1].set_xlabel('Method', fontsize=11)
    axes[1].set_ylabel('Mean Squared Error (MSE)', fontsize=11)
    axes[1].set_title('Overall MSE', fontsize=12, fontweight='bold')
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(methods, rotation=45, ha='right', fontsize=10)
    axes[1].grid(True, alpha=0.3, axis='y')
    axes[1].set_axisbelow(True)
    # Add value labels on bars
    for i, (bar, val) in enumerate(zip(bars2, mse_overall)):
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    f'{val:.2e}', ha='center', va='bottom', fontsize=8)
    
    # Plot RMSE
    bars3 = axes[2].bar(x_pos, rmse_overall, width, alpha=0.8, color=colors_bar[2])
    axes[2].set_xlabel('Method', fontsize=11)
    axes[2].set_ylabel('Root Mean Squared Error (RMSE)', fontsize=11)
    axes[2].set_title('Overall RMSE', fontsize=12, fontweight='bold')
    axes[2].set_xticks(x_pos)
    axes[2].set_xticklabels(methods, rotation=45, ha='right', fontsize=10)
    axes[2].grid(True, alpha=0.3, axis='y')
    axes[2].set_axisbelow(True)
    # Add value labels on bars
    for i, (bar, val) in enumerate(zip(bars3, rmse_overall)):
        axes[2].text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    f'{val:.2e}', ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    
    # Save plot
    plot_path = os.path.join(output_dir, f"{mesh_name}_error_overall.png")
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"  Saved error comparison plot: {plot_path}")
    plt.close()

