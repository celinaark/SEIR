#!/bin/bash
################################################################################
# Script d'automatisation pour exécuter toutes les simulations
# Projet de Synthèse M2 CHPS - SEIRS Epidemic Model
################################################################################

set -e  # Exit on error

echo "========================================================================"
echo "PROJET SYNTHÈSE M2 CHPS - AUTOMATED SIMULATION RUNNER"
echo "========================================================================"

# ============================================================================
# PARTIE A: ODE SIMULATIONS
# ============================================================================

echo ""
echo "========================================================================"
echo "PARTIE A: RÉSOLUTION NUMÉRIQUE (ODE)"
echo "========================================================================"

# Compile C++ ODE solver
echo ""
echo "Compiling C++ ODE solver..."
g++ -std=c++11 -O3 -o seirs_ode_cpp seirs_ode_cpp.cpp
echo "✓ C++ ODE compilation successful"

# Run Python ODE solver
echo ""
echo "Running Python ODE solver..."
python seirs_ode_python.py
echo "✓ Python ODE simulation complete"

# Run C++ ODE solver
echo ""
echo "Running C++ ODE solver..."
./seirs_ode_cpp
echo "✓ C++ ODE simulation complete"

# ============================================================================
# PARTIE B: AGENT-BASED MODEL SIMULATIONS (30 REPLICATIONS)
# ============================================================================

echo ""
echo "========================================================================"
echo "PARTIE B: MODÈLE MULTI-AGENTS (30 REPLICATIONS × 3 LANGUAGES)"
echo "========================================================================"

N_REPS=30

# Compile C ABM
echo ""
echo "Compiling C ABM..."
gcc -std=c11 -O3 -o seirs_abm_c seirs_abm_c.c -lm
echo "✓ C ABM compilation successful"

# Compile C++ ABM
echo ""
echo "Compiling C++ ABM..."
g++ -std=c++11 -O3 -o seirs_abm_cpp seirs_abm_cpp.cpp
echo "✓ C++ ABM compilation successful"

# Run C replications
echo ""
echo "----------------------------------------"
echo "Running C ABM (30 replications)..."
echo "----------------------------------------"
for i in $(seq 0 29); do
    echo "  C Replication $i/29"
    ./seirs_abm_c $i
done
echo "✓ All C replications complete"

# Run C++ replications
echo ""
echo "----------------------------------------"
echo "Running C++ ABM (30 replications)..."
echo "----------------------------------------"
for i in $(seq 0 29); do
    echo "  C++ Replication $i/29"
    ./seirs_abm_cpp $i
done
echo "✓ All C++ replications complete"

# Run Python replications
echo ""
echo "----------------------------------------"
echo "Running Python ABM (30 replications)..."
echo "----------------------------------------"
for i in $(seq 0 29); do
    echo "  Python Replication $i/29"
    python seirs_abm_python.py $i
done
echo "✓ All Python replications complete"

# ============================================================================
# SUMMARY
# ============================================================================

echo ""
echo "========================================================================"
echo "ALL SIMULATIONS COMPLETED SUCCESSFULLY!"
echo "========================================================================"
echo ""
echo "Generated files:"
echo ""
echo "PARTIE A (ODE):"
echo "  - results_python_scipy_rk45.csv"
echo "  - results_python_euler.csv"
echo "  - results_python_rk4.csv"
echo "  - results_cpp_euler.csv"
echo "  - results_cpp_rk4.csv"
echo ""
echo "PARTIE B (ABM):"
echo "  - results_c_abm_rep00.csv ... results_c_abm_rep29.csv      (30 files)"
echo "  - results_cpp_abm_rep00.csv ... results_cpp_abm_rep29.csv  (30 files)"
echo "  - results_python_abm_rep00.csv ... results_python_abm_rep29.csv (30 files)"
echo ""
echo "Next steps:"
echo "  1. Run 'jupyter notebook' to open analysis notebooks"
echo "  2. Execute analysis_ode_notebook.py for ODE analysis"
echo "  3. Execute analysis_abm_notebook.py for ABM statistical analysis"
echo ""
echo "========================================================================"