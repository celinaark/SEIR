

import os
from pathlib import Path
import pandas as pd
import sys


ODE_FILES = [
    'results_python_scipy_rk45.csv',
    'results_python_euler.csv',
    'results_python_rk4.csv',
    'results_cpp_euler.csv',
    'results_cpp_rk4.csv'
]

def generate_abm_files():
    
    files = []
    for lang in ['c', 'cpp', 'python']:
        for rep in range(30):
            files.append(f'results_{lang}_abm_rep{rep:02d}.csv')
    return files

ABM_FILES = generate_abm_files()

# ============================================================================
# VERIFICATION FUNCTIONS
# ============================================================================

def check_file_exists(filename):
    """Check if file exists and is readable"""
    if not os.path.exists(filename):
        return False, "File not found"
    
    if os.path.getsize(filename) == 0:
        return False, "File is empty"
    
    try:
        df = pd.read_csv(filename)
        if len(df) == 0:
            return False, "No data in file"
        return True, f"OK ({len(df)} rows)"
    except Exception as e:
        return False, f"Error reading: {str(e)}"

def verify_ode_results():
    """Verify ODE simulation results"""
    print("="*70)
    print("VERIFICATION: PARTIE A - ODE RESULTS")
    print("="*70)
    
    all_ok = True
    
    for filename in ODE_FILES:
        exists, msg = check_file_exists(filename)
        status = "✓" if exists else "✗"
        print(f"{status} {filename:40s} {msg}")
        all_ok = all_ok and exists
    
    return all_ok

def verify_abm_results():
    print("\n" + "="*70)
    print("VERIFICATION: PARTIE B - ABM RESULTS")
    print("="*70)
    
    # Check by language
    results = {}
    
    for lang in ['c', 'cpp', 'python']:
        print(f"\n{lang.upper()}:")
        count_ok = 0
        
        for rep in range(30):
            filename = f'results_{lang}_abm_rep{rep:02d}.csv'
            exists, msg = check_file_exists(filename)
            
            if exists:
                count_ok += 1
            else:
                print(f"  ✗ Rep {rep:02d}: {msg}")
        
        results[lang] = count_ok
        print(f"  Total: {count_ok}/30 replications")
    
    all_ok = all(count == 30 for count in results.values())
    return all_ok

def verify_data_integrity():
    
    print("\n" + "="*70)
    print("DATA INTEGRITY CHECKS")
    print("="*70)
    
    # Check ODE conservation (S+E+I+R = 1)
    print("\nODE Conservation Check (S+E+I+R should = 1):")
    
    for filename in ['results_python_scipy_rk45.csv', 'results_cpp_rk4.csv']:
        if os.path.exists(filename):
            df = pd.read_csv(filename)
            total = df['S'] + df['E'] + df['I'] + df['R']
            max_error = (total - 1.0).abs().max()
            status = "✓" if max_error < 1e-3 else "✗"
            print(f"  {status} {filename:40s} Max error: {max_error:.2e}")
    
    
    print("\nABM Population Check :")
    
    for lang in ['c', 'cpp', 'python']:
        filename = f'results_{lang}_abm_rep00.csv'
        if os.path.exists(filename):
            df = pd.read_csv(filename)
            total = df['S'] + df['E'] + df['I'] + df['R']
            is_correct = (total == 20000).all()
            status = "✓" if is_correct else "✗"
            print(f"  {status} {filename:40s} {'Correct' if is_correct else 'ERROR'}")

def count_files():
    """Count total files generated"""
    print("\n" + "="*70)
    print("FILE COUNT SUMMARY")
    print("="*70)
    
    ode_count = sum(1 for f in ODE_FILES if os.path.exists(f))
    abm_count = sum(1 for f in ABM_FILES if os.path.exists(f))
    
    print(f"\nODE Results:  {ode_count}/5 files")
    print(f"ABM Results:  {abm_count}/90 files (30 reps × 3 languages)")
    print(f"Total:        {ode_count + abm_count}/95 files")
    
    return ode_count + abm_count

def estimate_disk_usage():
    
    print("\n" + "="*70)
    print("DISK USAGE")
    print("="*70)
    
    total_size = 0
    
    for filename in ODE_FILES + ABM_FILES:
        if os.path.exists(filename):
            total_size += os.path.getsize(filename)
    
    # Convert to MB
    size_mb = total_size / (1024 * 1024)
    print(f"\nTotal disk usage: {size_mb:.2f} MB")

def generate_missing_report():
    
    missing = []
    
    for filename in ODE_FILES + ABM_FILES:
        if not os.path.exists(filename):
            missing.append(filename)
    
    if missing:
        print("\n" + "="*70)
        print("MISSING FILES REPORT")
        print("="*70)
        print(f"\nTotal missing: {len(missing)} files\n")
        
        for filename in missing[:10]:  # Show 10 premier missing files
            print(f"  - {filename}")
        
        if len(missing) > 10:
            print(f"  ... and {len(missing) - 10} more")
        
        # Group by type
        missing_ode = [f for f in missing if f in ODE_FILES]
        missing_abm = [f for f in missing if f in ABM_FILES]
        
        print(f"\nBreakdown:")
        print(f"  ODE: {len(missing_ode)} missing")
        print(f"  ABM: {len(missing_abm)} missing")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    print("\n" + "="*70)
    print(" VERIFICATION")
    print("="*70)
    
    # Verify ODE
    ode_ok = verify_ode_results()
    
    # Verify ABM
    abm_ok = verify_abm_results()
    
    # Data integrity
    verify_data_integrity()
    
    # Count files
    total_files = count_files()
    
    
    estimate_disk_usage()
    
    
    if not (ode_ok and abm_ok):
        generate_missing_report()
    
    # Final verdict
    print("\n" + "="*70)
    print("FINAL")
    print("="*70)
    
    if ode_ok and abm_ok:
        print("\n ALL CHECKS PASSED!")
        print("  All simulation files are present and readable.")
        print("  You can proceed with analysis.")
        return 0
    else:
        print("\n✗ SOME CHECKS FAILED!")
        print("  Some simulation files are missing or corrupted.")
        
        return 1

if __name__ == "__main__":
    exit_code = main()
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("\nIf all files are present:")
    print("  1. Run analysis notebooks:")
    print("     %run analysis_ode_notebook.py")
    print("     %run analysis_abm_notebook.py")
    print("\n  2. Generate  report with the results")
    print("  Run: ./run_all_simulations.sh")
    print("="*70 + "\n")
    
    sys.exit(exit_code)