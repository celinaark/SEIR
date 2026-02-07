/**
 * SEIRS Epidemic Model - ODE Numerical Resolution
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <cmath>
#include <iomanip>
#include <string>

// ============================================================================
// MODEL PARAMETERS
// ============================================================================
const double RHO = 1.0 / 365.0;    // Loss of immunity rate
const double BETA = 0.5;            // Infection rate
const double SIGMA = 1.0 / 3.0;     // End of incubation rate
const double GAMMA = 1.0 / 7.0;     // Recovery rate

// Initial conditions
const double S0 = 0.999;
const double E0 = 0.0;
const double I0 = 0.001;
const double R0 = 0.0;

const int T_MAX = 730;              // Simulation duration

// ============================================================================
// STATE VECTOR CLASS
// ============================================================================
struct State {
    double S, E, I, R;
    
    State() : S(0), E(0), I(0), R(0) {}
    State(double s, double e, double i, double r) : S(s), E(e), I(i), R(r) {}
    
    State operator+(const State& other) const {
        return State(S + other.S, E + other.E, I + other.I, R + other.R);
    }
    
    State operator*(double scalar) const {
        return State(S * scalar, E * scalar, I * scalar, R * scalar);
    }
    
    double total() const {
        return S + E + I + R;
    }
};

// ============================================================================
// SEIRS MODEL EQUATIONS
// ============================================================================
State seirs_model(double t, const State& y) {
    State dydt;
    
    dydt.S = RHO * y.R - BETA * y.I * y.S;
    dydt.E = BETA * y.I * y.S - SIGMA * y.E;
    dydt.I = SIGMA * y.E - GAMMA * y.I;
    dydt.R = GAMMA * y.I - RHO * y.R;
    
    return dydt;
}

// ============================================================================
// SOLUTION STORAGE
// ============================================================================
struct Solution {
    std::vector<double> t;
    std::vector<State> y;
    std::string method;
    
    void save_to_csv(const std::string& filename) const {
        std::ofstream file(filename);
        file << std::setprecision(10);
        file << "time,S,E,I,R\n";
        
        for (size_t i = 0; i < t.size(); ++i) {
            file << t[i] << ","
                 << y[i].S << ","
                 << y[i].E << ","
                 << y[i].I << ","
                 << y[i].R << "\n";
        }
        
        file.close();
        std::cout << "Results saved to " << filename << std::endl;
    }
    
    double max_conservation_error() const {
        double max_err = 0.0;
        for (const auto& state : y) {
            double err = std::abs(state.total() - 1.0);
            if (err > max_err) max_err = err;
        }
        return max_err;
    }
};

// ============================================================================
// EULER METHOD
// ============================================================================
Solution solve_euler(double dt = 1.0) {
    int n_steps = static_cast<int>(T_MAX / dt) + 1;
    Solution sol;
    sol.method = "Euler_dt" + std::to_string(dt);
    sol.t.resize(n_steps);
    sol.y.resize(n_steps);
    
    // Initial conditions
    sol.t[0] = 0.0;
    sol.y[0] = State(S0, E0, I0, R0);
    
    // Euler integration
    for (int i = 0; i < n_steps - 1; ++i) {
        sol.t[i + 1] = sol.t[i] + dt;
        
        State dydt = seirs_model(sol.t[i], sol.y[i]);
        sol.y[i + 1] = sol.y[i] + dydt * dt;
    }
    
    return sol;
}

// ============================================================================
// RK4 METHOD
// ============================================================================
Solution solve_rk4(double dt = 1.0) {
    int n_steps = static_cast<int>(T_MAX / dt) + 1;
    Solution sol;
    sol.method = "RK4_dt" + std::to_string(dt);
    sol.t.resize(n_steps);
    sol.y.resize(n_steps);
    
    // Initial conditions
    sol.t[0] = 0.0;
    sol.y[0] = State(S0, E0, I0, R0);
    
    // RK4 integration
    for (int i = 0; i < n_steps - 1; ++i) {
        double t_curr = sol.t[i];
        State y_curr = sol.y[i];
        
        State k1 = seirs_model(t_curr, y_curr);
        State k2 = seirs_model(t_curr + dt/2, y_curr + k1 * (dt/2));
        State k3 = seirs_model(t_curr + dt/2, y_curr + k2 * (dt/2));
        State k4 = seirs_model(t_curr + dt, y_curr + k3 * dt);
        
        sol.t[i + 1] = t_curr + dt;
        sol.y[i + 1] = y_curr + (k1 + k2 * 2.0 + k3 * 2.0 + k4) * (dt / 6.0);
    }
    
    return sol;
}

// ============================================================================
// MAIN EXECUTION
// ============================================================================
int main() {
    std::cout << std::string(70, '=') << std::endl;
    std::cout << "SEIRS ODE NUMERICAL RESOLUTION - C++" << std::endl;
    std::cout << std::string(70, '=') << std::endl;
    
    // Solve with Euler method
    std::cout << "\n1. Solving with Euler Method (dt=1.0)..." << std::endl;
    Solution sol_euler = solve_euler(1.0);
    sol_euler.save_to_csv("results_cpp_euler.csv");
    
    // Solve with RK4 method
    std::cout << "\n2. Solving with RK4 Method (dt=1.0)..." << std::endl;
    Solution sol_rk4 = solve_rk4(1.0);
    sol_rk4.save_to_csv("results_cpp_rk4.csv");
    
    std::cout << "\n" << std::string(70, '=') << std::endl;
    std::cout << "All simulations completed successfully!" << std::endl;
    std::cout << std::string(70, '=') << std::endl;
    
    // Conservation check
    std::cout << std::scientific << std::setprecision(2);
    std::cout << "Euler - Max conservation error: " 
              << sol_euler.max_conservation_error() << std::endl;
    std::cout << "RK4 - Max conservation error: " 
              << sol_rk4.max_conservation_error() << std::endl;
    
    return 0;
}