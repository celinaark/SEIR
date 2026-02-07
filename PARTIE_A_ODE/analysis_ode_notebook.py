"""
PARTIE A - Analysis of ODE Numerical Solutions
Jupyter Notebook for comparing methods and languages

"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Configure plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)
plt.rcParams['font.size'] = 11

# ============================================================================
# LOAD DATA
# ============================================================================

def load_ode_results():
   
    
    results = {}
    
    # Python results
    results['python_scipy'] = pd.read_csv('../results_python_scipy_rk45.csv')
    results['python_euler'] = pd.read_csv('../results_python_euler.csv')
    results['python_rk4'] = pd.read_csv('../results_python_rk4.csv')
    
    # C++ results
    results['cpp_euler'] = pd.read_csv('../results_cpp_euler.csv')
    results['cpp_rk4'] = pd.read_csv('../results_cpp_rk4.csv')
    
    return results

# ============================================================================
# ANALYSIS 1: SAME METHOD, DIFFERENT LANGUAGES
# ============================================================================

def compare_languages(results):
 
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Comparison: Same Method (Euler), Different Languages (Python vs C++)', 
                 fontsize=16, fontweight='bold')
    
    compartments = ['S', 'E', 'I', 'R']
    colors = ['blue', 'orange', 'red', 'green']
    
    for idx, (comp, color) in enumerate(zip(compartments, colors)):
        ax = axes[idx // 2, idx % 2]
        
        # Plot Python
        ax.plot(results['python_euler']['time'], 
                results['python_euler'][comp],
                label='Python Euler', linewidth=2, alpha=0.7, color=color)
        
        # Plot C++
        ax.plot(results['cpp_euler']['time'], 
                results['cpp_euler'][comp],
                label='C++ Euler', linewidth=2, linestyle='--', alpha=0.7, color=color)
        
        ax.set_xlabel('Time (days)', fontsize=12)
        ax.set_ylabel(f'Proportion {comp}', fontsize=12)
        ax.set_title(f'Compartment {comp}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('analysis_ode_euler_python_vs_cpp.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Calculate differences
    print("="*70)
    print("QUANTITATIVE COMPARISON: Python Euler vs C++ Euler")
    print("="*70)
    
    for comp in compartments:
        diff = results['python_euler'][comp] - results['cpp_euler'][comp]
        mae = np.mean(np.abs(diff))
        max_abs_diff = np.max(np.abs(diff))
        rmse = np.sqrt(np.mean(diff**2))
        
        print(f"\n{comp} compartment:")
        print(f"  Mean Absolute Error (MAE):     {mae:.2e}")
        print(f"  Root Mean Square Error (RMSE): {rmse:.2e}")
        print(f"  Maximum Absolute Difference:   {max_abs_diff:.2e}")

# ============================================================================
# ANALYSIS 2: DIFFERENT METHODS, SAME LANGUAGE
# ============================================================================

def compare_methods_python(results):
    """Compare Euler vs RK4 vs Scipy in Python"""
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Comparison: Different Methods in Python (Euler vs RK4 vs Scipy)', 
                 fontsize=16, fontweight='bold')
    
    compartments = ['S', 'E', 'I', 'R']
    colors = ['blue', 'orange', 'red', 'green']
    
    for idx, (comp, color) in enumerate(zip(compartments, colors)):
        ax = axes[idx // 2, idx % 2]
        
        # Plot all three methods
        ax.plot(results['python_scipy']['time'], 
                results['python_scipy'][comp],
                label='Scipy RK45 (Reference)', linewidth=2.5, alpha=0.9, color=color)
        
        ax.plot(results['python_euler']['time'], 
                results['python_euler'][comp],
                label='Manual Euler', linewidth=2, linestyle='--', alpha=0.7, color=color)
        
        ax.plot(results['python_rk4']['time'], 
                results['python_rk4'][comp],
                label='Manual RK4', linewidth=2, linestyle=':', alpha=0.7, color=color)
        
        ax.set_xlabel('Time (days)', fontsize=12)
        ax.set_ylabel(f'Proportion {comp}', fontsize=12)
        ax.set_title(f'Compartment {comp}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('analysis_ode_methods_comparison_python.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Calculate differences relative to Scipy 
    print("\n" + "="*70)
    print("QUANTITATIVE COMPARISON: Methods vs Scipy RK45 (Reference)")
    print("="*70)
    
    for method_name, method_key in [('Euler', 'python_euler'), ('RK4', 'python_rk4')]:
        print(f"\n{method_name} Method:")
        
        for comp in compartments:
            diff = results[method_key][comp] - results['python_scipy'][comp]
            mae = np.mean(np.abs(diff))
            rmse = np.sqrt(np.mean(diff**2))
            
            print(f"  {comp}: MAE={mae:.2e}, RMSE={rmse:.2e}")

# ============================================================================
# ANALYSIS 3: COMPREHENSIVE VISUALIZATION
# ============================================================================

def plot_all_compartments(results):
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Plot reference (Scipy)
    time = results['python_scipy']['time']
    ax.plot(time, results['python_scipy']['S'], label='S (Susceptible)', 
            linewidth=3, color='blue', alpha=0.8)
    ax.plot(time, results['python_scipy']['E'], label='E (Exposed)', 
            linewidth=3, color='orange', alpha=0.8)
    ax.plot(time, results['python_scipy']['I'], label='I (Infectious)', 
            linewidth=3, color='red', alpha=0.8)
    ax.plot(time, results['python_scipy']['R'], label='R (Recovered)', 
            linewidth=3, color='green', alpha=0.8)
    
    ax.set_xlabel('Time (days)', fontsize=14)
    ax.set_ylabel('Proportion of Population', fontsize=14)
    ax.set_title('SEIRS Epidemic Model - Complete Dynamics (Scipy RK45)', 
                 fontsize=16, fontweight='bold')
    ax.legend(fontsize=13, loc='best')
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 730)
    ax.set_ylim(0, 1.05)
    
    plt.tight_layout()
    plt.savefig('analysis_ode_complete_dynamics.png', dpi=300, bbox_inches='tight')
    plt.show()

# ============================================================================
# ANALYSIS 4: ERROR ANALYSIS OVER TIME
# ============================================================================

def analyze_error_evolution(results):
    
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle('Error Evolution: Euler vs RK4 (relative to Scipy RK45)', 
                 fontsize=16, fontweight='bold')
    
    compartments = ['S', 'E', 'I', 'R']
    
    for idx, comp in enumerate(compartments):
        ax = axes[idx // 2, idx % 2]
        
        time = results['python_scipy']['time']
        
        # Calculate error
        error_euler = np.abs(results['python_euler'][comp] - results['python_scipy'][comp])
        error_rk4 = np.abs(results['python_rk4'][comp] - results['python_scipy'][comp])
        
        ax.semilogy(time, error_euler, label='Euler Error', linewidth=2, color='red', alpha=0.7)
        ax.semilogy(time, error_rk4, label='RK4 Error', linewidth=2, color='blue', alpha=0.7)
        
        ax.set_xlabel('Time (days)', fontsize=12)
        ax.set_ylabel('Absolute Error (log scale)', fontsize=12)
        ax.set_title(f'Compartment {comp}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    plt.savefig('analysis_ode_error_evolution.png', dpi=300, bbox_inches='tight')
    plt.show()

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("PARTIE A - ODE NUMERICAL ANALYSIS")
    print("="*70)
    
    # Load  results
    print("\nLoading ODE simulation results...")
    results = load_ode_results()
    print(f"Loaded {len(results)} simulation results")
    
    # Analysis 1: Same method, different languages
    print("\n" + "-"*70)
    print("ANALYSIS 1: Same Method (Euler), Different Languages")
    print("-"*70)
    compare_languages(results)
    
    # Analysis 2: Different methods, same language
    print("\n" + "-"*70)
    print("ANALYSIS 2: Different Methods in Python")
    print("-"*70)
    compare_methods_python(results)
    
    # Analysis 3: Complete dynamics
    print("\n" + "-"*70)
    print("ANALYSIS 3: Complete SEIR Dynamics")
    print("-"*70)
    plot_all_compartments(results)
    
    # Analysis 4: Error evolution
    print("\n" + "-"*70)
    print("ANALYSIS 4: Error Evolution Over Time")
    print("-"*70)
    analyze_error_evolution(results)
    
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE!")
    print("="*70)