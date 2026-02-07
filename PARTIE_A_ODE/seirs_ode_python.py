import numpy as np
from scipy.integrate import solve_ivp
import json

# ============================================================================
# MODEL PARAMETERS
# ============================================================================
RHO = 1/365      # Loss of immunity rate
BETA = 0.5       # Infection rate
SIGMA = 1/3      # End of incubation rate
GAMMA = 1/7      # Recovery rate

# Initial conditions
S0, E0, I0, R0 = 0.999, 0.0, 0.001, 0.0
T_MAX = 730      # Simulation duration 

# ============================================================================
# SEIRS MODEL EQUATIONS
# ============================================================================
def seirs_model(t, y):

    
    S, E, I, R = y
    
    dS = RHO * R - BETA * I * S
    dE = BETA * I * S - SIGMA * E
    dI = SIGMA * E - GAMMA * I
    dR = GAMMA * I - RHO * R
    
    return [dS, dE, dI, dR]

# ============================================================================
# METHOD 1: SCIPY SOLVE_IVP (High-Order Adaptive Method)
# ============================================================================
def solve_scipy(method='RK45'):
   
    y0 = [S0, E0, I0, R0]
    t_span = (0, T_MAX)
    t_eval = np.linspace(0, T_MAX, T_MAX + 1)
    
    sol = solve_ivp(seirs_model, t_span, y0, method=method, 
                    t_eval=t_eval, dense_output=True)
    
    return {
        't': sol.t,
        'S': sol.y[0],
        'E': sol.y[1],
        'I': sol.y[2],
        'R': sol.y[3],
        'method': f'scipy_{method}'
    }

# ============================================================================
# METHOD 2: MANUAL EULER METHOD
# ============================================================================
def solve_euler(dt=1.0):
    
    n_steps = int(T_MAX / dt) + 1
    t = np.linspace(0, T_MAX, n_steps)
    
    S = np.zeros(n_steps)
    E = np.zeros(n_steps)
    I = np.zeros(n_steps)
    R = np.zeros(n_steps)
    
    # Initial conditions
    S[0], E[0], I[0], R[0] = S0, E0, I0, R0
    
    # Euler integration
    for i in range(n_steps - 1):
        y = [S[i], E[i], I[i], R[i]]
        dydt = seirs_model(t[i], y)
        
        S[i+1] = S[i] + dt * dydt[0]
        E[i+1] = E[i] + dt * dydt[1]
        I[i+1] = I[i] + dt * dydt[2]
        R[i+1] = R[i] + dt * dydt[3]
    
    return {
        't': t,
        'S': S,
        'E': E,
        'I': I,
        'R': R,
        'method': f'Euler_dt{dt}'
    }

# ============================================================================
# METHOD 3: MANUAL RK4 METHOD
# ============================================================================
def solve_rk4(dt=1.0):
   
    n_steps = int(T_MAX / dt) + 1
    t = np.linspace(0, T_MAX, n_steps)
    
    S = np.zeros(n_steps)
    E = np.zeros(n_steps)
    I = np.zeros(n_steps)
    R = np.zeros(n_steps)
    
    # Initial conditions
    S[0], E[0], I[0], R[0] = S0, E0, I0, R0
    
    # RK4 integration
    for i in range(n_steps - 1):
        y = np.array([S[i], E[i], I[i], R[i]])
        
        k1 = np.array(seirs_model(t[i], y))
        k2 = np.array(seirs_model(t[i] + dt/2, y + dt*k1/2))
        k3 = np.array(seirs_model(t[i] + dt/2, y + dt*k2/2))
        k4 = np.array(seirs_model(t[i] + dt, y + dt*k3))
        
        y_next = y + (dt/6) * (k1 + 2*k2 + 2*k3 + k4)
        
        S[i+1], E[i+1], I[i+1], R[i+1] = y_next
    
    return {
        't': t,
        'S': S,
        'E': E,
        'I': I,
        'R': R,
        'method': f'RK4_dt{dt}'
    }

# ============================================================================
# SAVE RESULTS TO FILE
# ============================================================================
def save_results(solution, filename):
   
    data = np.column_stack([solution['t'], solution['S'], 
                           solution['E'], solution['I'], solution['R']])
    header = 'time,S,E,I,R'
    np.savetxt(filename, data, delimiter=',', header=header, comments='')
    print(f"Results saved to {filename}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == "__main__":
    print("="*70)
    print("SEIRS ODE NUMERICAL RESOLUTION - PYTHON")
    print("="*70)
    
    # Solve with different methods
    print("\n1. Solving with Scipy (RK45)...")
    sol_scipy = solve_scipy(method='RK45')
    save_results(sol_scipy, 'results_python_scipy_rk45.csv')
    
    print("\n2. Solving with Manual Euler Method (dt=1.0)...")
    sol_euler = solve_euler(dt=1.0)
    save_results(sol_euler, 'results_python_euler.csv')
    
    print("\n3. Solving with Manual RK4 Method (dt=1.0)...")
    sol_rk4 = solve_rk4(dt=1.0)
    save_results(sol_rk4, 'results_python_rk4.csv')
    
    print("\n" + "="*70)
    print("All simulations completed successfully!")
    print("="*70)
    
    # Conservation check (S+E+I+R should = 1)
    for sol, name in [(sol_scipy, 'Scipy'), (sol_euler, 'Euler'), (sol_rk4, 'RK4')]:
        total = sol['S'] + sol['E'] + sol['I'] + sol['R']
        max_error = np.max(np.abs(total - 1.0))
        print(f"{name} - Max conservation error: {max_error:.2e}")