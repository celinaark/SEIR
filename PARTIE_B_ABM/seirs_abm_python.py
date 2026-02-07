"""
SEIRS Agent-Based Model

"""

import numpy as np
import sys
import csv

# ============================================================================
# SIMULATION PARAMETERS
# ============================================================================
N_AGENTS = 20000
GRID_SIZE = 300
N_DAYS = 730
INFECTION_STRENGTH = 0.5

# Initial infected agents
N_INITIAL_INFECTED = 20

# Duration parameters for exponential distribution
PARAM_E = 3.0
PARAM_I = 7.0
PARAM_R = 365.0

# States
STATE_S = 0
STATE_E = 1
STATE_I = 2
STATE_R = 3

# ============================================================================
# AGENT CLASS
# ============================================================================
class Agent:
   
    
    def __init__(self, agent_id, state, x, y, dE, dI, dR):
        self.id = agent_id
        self.state = state
        self.x = x
        self.y = y
        self.time_in_state = 0.0
        
        # Duration parameters (drawn once at initialization)
        self.dE = dE
        self.dI = dI
        self.dR = dR
    
    def move_random(self, grid_size, rng):
        #Move to a random position on the grid
        self.x = rng.integers(0, grid_size)
        self.y = rng.integers(0, grid_size)
    
    def update_state(self, neighbors, rng):
       
        
        if self.state == STATE_S:
            # Check for infection
            n_infected = sum(1 for n in neighbors if n.state == STATE_I)
            if n_infected > 0:
                p = 1.0 - np.exp(-INFECTION_STRENGTH * n_infected)
                if rng.uniform() < p:
                    self.state = STATE_E
                    self.time_in_state = 0.0
        
        elif self.state == STATE_E:
            # Transition to Infectious
            if self.time_in_state >= self.dE:
                self.state = STATE_I
                self.time_in_state = 0.0
        
        elif self.state == STATE_I:
            # Transition to Recovered
            if self.time_in_state >= self.dI:
                self.state = STATE_R
                self.time_in_state = 0.0
        
        elif self.state == STATE_R:
            # Loss of immunity
            if self.time_in_state >= self.dR:
                self.state = STATE_S
                self.time_in_state = 0.0
        
        self.time_in_state += 1.0

# ============================================================================
# SIMULATION CLASS
# ============================================================================
class SEIRSimulation:
    
    
    def __init__(self, seed):
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.agents = []
        self.grid = [[[] for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.history = {STATE_S: [], STATE_E: [], STATE_I: [], STATE_R: []}
        
    def neg_exp(self, mean):
        
        return -mean * np.log(1.0 - self.rng.uniform())
    
    def initialize(self):
        
        print(f"Initializing {N_AGENTS} agents...")
        
        # Create agents
        infected_ids = self.rng.choice(N_AGENTS, N_INITIAL_INFECTED, replace=False)
        
        for i in range(N_AGENTS):
            state = STATE_I if i in infected_ids else STATE_S
            x = self.rng.integers(0, GRID_SIZE)
            y = self.rng.integers(0, GRID_SIZE)
            
            # Draw duration parameters
            dE = self.neg_exp(PARAM_E)
            dI = self.neg_exp(PARAM_I)
            dR = self.neg_exp(PARAM_R)
            
            agent = Agent(i, state, x, y, dE, dI, dR)
            self.agents.append(agent)
            self.grid[x][y].append(agent)
    
    def get_neighbors(self, agent):
        
        neighbors = []
        
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                # Toroidal grid  
                nx = (agent.x + dx) % GRID_SIZE
                ny = (agent.y + dy) % GRID_SIZE
                neighbors.extend(self.grid[nx][ny])
        
        # Remove self
        neighbors = [n for n in neighbors if n.id != agent.id]
        return neighbors
    
    def update_grid(self):
        
        self.grid = [[[] for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for agent in self.agents:
            self.grid[agent.x][agent.y].append(agent)
    
    def step(self):
        
        
        # 1. Move all agents randomly
        for agent in self.agents:
            agent.move_random(GRID_SIZE, self.rng)
        
        # 2. Rebuild spatial grid
        self.update_grid()
        
        # 3. Random execution order (shuffle agents)
        agent_order = list(self.agents)
        self.rng.shuffle(agent_order)
        
        # 4. Update each agent state (asynchronous)
        for agent in agent_order:
            neighbors = self.get_neighbors(agent)
            agent.update_state(neighbors, self.rng)
    
    def count_states(self):
        
        counts = {STATE_S: 0, STATE_E: 0, STATE_I: 0, STATE_R: 0}
        for agent in self.agents:
            counts[agent.state] += 1
        return counts
    
    def run(self):
       
        print(f"Running simulation for {N_DAYS} days...")
        
        for day in range(N_DAYS):
            if day % 100 == 0:
                print(f"  Day {day}/{N_DAYS}")
            
            self.step()
            counts = self.count_states()
            
            self.history[STATE_S].append(counts[STATE_S])
            self.history[STATE_E].append(counts[STATE_E])
            self.history[STATE_I].append(counts[STATE_I])
            self.history[STATE_R].append(counts[STATE_R])
        
        print("Simulation completed!")
    
    def save_results(self, filename):
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['day', 'S', 'E', 'I', 'R'])
            
            for day in range(N_DAYS):
                writer.writerow([
                    day,
                    self.history[STATE_S][day],
                    self.history[STATE_E][day],
                    self.history[STATE_I][day],
                    self.history[STATE_R][day]
                ])
        
        print(f"Results saved to {filename}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python seirs_abm_python.py <replication_id>")
        sys.exit(1)
    
    replication_id = int(sys.argv[1])
    
    print("="*70)
    print(f"SEIRS AGENT-BASED MODEL - PYTHON")
    print(f"Replication: {replication_id}")
    print("="*70)
    
    
    seed = 1000 + replication_id
    
    sim = SEIRSimulation(seed)
    sim.initialize()
    sim.run()
    
    output_file = f"results_python_abm_rep{replication_id:02d}.csv"
    sim.save_results(output_file)
    
    print("="*70)
    print("Simulation finished successfully!")
    print("="*70)