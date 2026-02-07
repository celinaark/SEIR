/**
 * SEIRS Agent-Based Model 
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <random>
#include <algorithm>
#include <cmath>
#include <string>
#include <iomanip>

// ============================================================================
// SIMULATION PARAMETERS
// ============================================================================
const int N_AGENTS = 20000;
const int GRID_SIZE = 300;
const int N_DAYS = 730;
const double INFECTION_STRENGTH = 0.5;

const int N_INITIAL_INFECTED = 20;

const double PARAM_E = 3.0;
const double PARAM_I = 7.0;
const double PARAM_R = 365.0;

// States
enum State { STATE_S = 0, STATE_E = 1, STATE_I = 2, STATE_R = 3 };

// ============================================================================
// AGENT CLASS
// ============================================================================
class Agent {
public:
    int id;
    State state;
    int x, y;
    double time_in_state;
    double dE, dI, dR;
    
    Agent(int id_, State state_, int x_, int y_, double dE_, double dI_, double dR_)
        : id(id_), state(state_), x(x_), y(y_), time_in_state(0.0),
          dE(dE_), dI(dI_), dR(dR_) {}
    
    void move_random(std::mt19937& rng) {
        std::uniform_int_distribution<int> dist(0, GRID_SIZE - 1);
        x = dist(rng);
        y = dist(rng);
    }
    
    void update_state(const std::vector<Agent*>& neighbors, std::mt19937& rng) {
        if (state == STATE_S) {
            // Count infected neighbors
            int n_infected = 0;
            for (const auto& n : neighbors) {
                if (n->state == STATE_I) n_infected++;
            }
            
            if (n_infected > 0) {
                double p = 1.0 - std::exp(-INFECTION_STRENGTH * n_infected);
                std::uniform_real_distribution<double> dist(0.0, 1.0);
                if (dist(rng) < p) {
                    state = STATE_E;
                    time_in_state = 0.0;
                }
            }
        }
        else if (state == STATE_E) {
            if (time_in_state >= dE) {
                state = STATE_I;
                time_in_state = 0.0;
            }
        }
        else if (state == STATE_I) {
            if (time_in_state >= dI) {
                state = STATE_R;
                time_in_state = 0.0;
            }
        }
        else if (state == STATE_R) {
            if (time_in_state >= dR) {
                state = STATE_S;
                time_in_state = 0.0;
            }
        }
        
        time_in_state += 1.0;
    }
};

// ============================================================================
// SIMULATION CLASS
// ============================================================================
class SEIRSimulation {
private:
    std::vector<Agent> agents;
    std::vector<std::vector<std::vector<Agent*>>> grid;
    std::vector<std::vector<int>> history;
    std::mt19937 rng;
    
    double neg_exp(double mean) {
        std::uniform_real_distribution<double> dist(0.0, 1.0);
        return -mean * std::log(1.0 - dist(rng));
    }
    
    void clear_grid() {
        for (auto& row : grid) {
            for (auto& cell : row) {
                cell.clear();
            }
        }
    }
    
    void update_grid() {
        clear_grid();
        for (auto& agent : agents) {
            grid[agent.x][agent.y].push_back(&agent);
        }
    }
    
    std::vector<Agent*> get_neighbors(const Agent& agent) {
        std::vector<Agent*> neighbors;
        
        for (int dx = -1; dx <= 1; ++dx) {
            for (int dy = -1; dy <= 1; ++dy) {
                int nx = (agent.x + dx + GRID_SIZE) % GRID_SIZE;
                int ny = (agent.y + dy + GRID_SIZE) % GRID_SIZE;
                
                for (auto* n : grid[nx][ny]) {
                    if (n->id != agent.id) {
                        neighbors.push_back(n);
                    }
                }
            }
        }
        
        return neighbors;
    }
    
    std::vector<int> count_states() {
        std::vector<int> counts(4, 0);
        for (const auto& agent : agents) {
            counts[agent.state]++;
        }
        return counts;
    }
    
public:
    SEIRSimulation(unsigned int seed) : rng(seed) {
        // Initialize grid
        grid.resize(GRID_SIZE);
        for (auto& row : grid) {
            row.resize(GRID_SIZE);
        }
    }
    
    void initialize() {
        std::cout << "Initializing " << N_AGENTS << " agents..." << std::endl;
        
        // Select random infected agents
        std::vector<int> infected_ids(N_INITIAL_INFECTED);
        std::uniform_int_distribution<int> dist_id(0, N_AGENTS - 1);
        for (int i = 0; i < N_INITIAL_INFECTED; ++i) {
            int id;
            do {
                id = dist_id(rng);
            } while (std::find(infected_ids.begin(), infected_ids.end(), id) != infected_ids.end());
            infected_ids[i] = id;
        }
        
        // Create agents
        std::uniform_int_distribution<int> dist_pos(0, GRID_SIZE - 1);
        
        for (int i = 0; i < N_AGENTS; ++i) {
            State state = (std::find(infected_ids.begin(), infected_ids.end(), i) != infected_ids.end())
                         ? STATE_I : STATE_S;
            int x = dist_pos(rng);
            int y = dist_pos(rng);
            
            double dE = neg_exp(PARAM_E);
            double dI = neg_exp(PARAM_I);
            double dR = neg_exp(PARAM_R);
            
            agents.emplace_back(i, state, x, y, dE, dI, dR);
        }
        
        update_grid();
    }
    
    void step() {
        // Move all agents randomly
        for (auto& agent : agents) {
            agent.move_random(rng);
        }
        
        // Rebuild grid
        update_grid();
        
        // Create random execution order
        std::vector<int> order(N_AGENTS);
        for (int i = 0; i < N_AGENTS; ++i) order[i] = i;
        std::shuffle(order.begin(), order.end(), rng);
        
        // Update agents in random order
        for (int idx : order) {
            auto neighbors = get_neighbors(agents[idx]);
            agents[idx].update_state(neighbors, rng);
        }
    }
    
    void run() {
        std::cout << "Running simulation for " << N_DAYS << " days..." << std::endl;
        
        for (int day = 0; day < N_DAYS; ++day) {
            if (day % 100 == 0) {
                std::cout << "  Day " << day << "/" << N_DAYS << std::endl;
            }
            
            step();
            history.push_back(count_states());
        }
        
        std::cout << "Simulation completed!" << std::endl;
    }
    
    void save_results(const std::string& filename) {
        std::ofstream file(filename);
        file << "day,S,E,I,R\n";
        
        for (int day = 0; day < N_DAYS; ++day) {
            file << day << ","
                 << history[day][STATE_S] << ","
                 << history[day][STATE_E] << ","
                 << history[day][STATE_I] << ","
                 << history[day][STATE_R] << "\n";
        }
        
        file.close();
        std::cout << "Results saved to " << filename << std::endl;
    }
};

// ============================================================================
// MAIN EXECUTION
// ============================================================================
int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cout << "Usage: " << argv[0] << " <replication_id>" << std::endl;
        return 1;
    }
    
    int replication_id = std::atoi(argv[1]);
    
    std::cout << std::string(70, '=') << std::endl;
    std::cout << "SEIRS AGENT-BASED MODEL - C++" << std::endl;
    std::cout << "Replication: " << replication_id << std::endl;
    std::cout << std::string(70, '=') << std::endl;
    
    unsigned int seed = 1000 + replication_id;
    
    SEIRSimulation sim(seed);
    sim.initialize();
    sim.run();
    
    std::string filename = "results_cpp_abm_rep" + 
                          std::string(replication_id < 10 ? "0" : "") + 
                          std::to_string(replication_id) + ".csv";
    sim.save_results(filename);
    
    std::cout << std::string(70, '=') << std::endl;
    std::cout << "Simulation finished successfully!" << std::endl;
    std::cout << std::string(70, '=') << std::endl;
    
    return 0;
}