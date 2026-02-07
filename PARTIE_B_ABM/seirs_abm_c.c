/**
 * SEIRS Agent-Based Model
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <string.h>

// ============================================================================
// SIMULATION PARAMETERS
// ============================================================================
#define N_AGENTS 20000
#define GRID_SIZE 300
#define N_DAYS 730
#define INFECTION_STRENGTH 0.5

#define N_INITIAL_INFECTED 20

#define PARAM_E 3.0
#define PARAM_I 7.0
#define PARAM_R 365.0

// States
#define STATE_S 0
#define STATE_E 1
#define STATE_I 2
#define STATE_R 3

// ============================================================================
// MERSENNE TWISTER PRNG
// ============================================================================
#define MT_N 624
#define MT_M 397
#define MT_MATRIX_A 0x9908b0dfUL
#define MT_UPPER_MASK 0x80000000UL
#define MT_LOWER_MASK 0x7fffffffUL

static unsigned long mt[MT_N];
static int mti = MT_N + 1;

void init_genrand(unsigned long s) {
    mt[0] = s & 0xffffffffUL;
    for (mti = 1; mti < MT_N; mti++) {
        mt[mti] = (1812433253UL * (mt[mti-1] ^ (mt[mti-1] >> 30)) + mti);
        mt[mti] &= 0xffffffffUL;
    }
}

unsigned long genrand_int32(void) {
    unsigned long y;
    static unsigned long mag01[2] = {0x0UL, MT_MATRIX_A};
    
    if (mti >= MT_N) {
        int kk;
        for (kk = 0; kk < MT_N - MT_M; kk++) {
            y = (mt[kk] & MT_UPPER_MASK) | (mt[kk+1] & MT_LOWER_MASK);
            mt[kk] = mt[kk+MT_M] ^ (y >> 1) ^ mag01[y & 0x1UL];
        }
        for (; kk < MT_N - 1; kk++) {
            y = (mt[kk] & MT_UPPER_MASK) | (mt[kk+1] & MT_LOWER_MASK);
            mt[kk] = mt[kk+(MT_M-MT_N)] ^ (y >> 1) ^ mag01[y & 0x1UL];
        }
        y = (mt[MT_N-1] & MT_UPPER_MASK) | (mt[0] & MT_LOWER_MASK);
        mt[MT_N-1] = mt[MT_M-1] ^ (y >> 1) ^ mag01[y & 0x1UL];
        mti = 0;
    }
    
    y = mt[mti++];
    y ^= (y >> 11);
    y ^= (y << 7) & 0x9d2c5680UL;
    y ^= (y << 15) & 0xefc60000UL;
    y ^= (y >> 18);
    
    return y;
}

double genrand_real2(void) {
    return genrand_int32() * (1.0/4294967296.0);
}

// ============================================================================
// AGENT STRUCTURE
// ============================================================================
typedef struct {
    int id;
    int state;
    int x, y;
    double time_in_state;
    double dE, dI, dR;
} Agent;

// ============================================================================
// GRID CELL 
// ============================================================================
typedef struct GridNode {
    Agent* agent;
    struct GridNode* next;
} GridNode;

// ============================================================================
// SIMULATION STRUCTURE
// ============================================================================
typedef struct {
    Agent* agents;
    GridNode*** grid;
    int* counts;
    int** history;
} Simulation;

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================
double neg_exp(double mean) {
    return -mean * log(1.0 - genrand_real2());
}

int rand_int(int max) {
    return (int)(genrand_real2() * max);
}

// ============================================================================
// SIMULATION FUNCTIONS
// ============================================================================
void init_grid(GridNode*** grid) {
    for (int i = 0; i < GRID_SIZE; i++) {
        for (int j = 0; j < GRID_SIZE; j++) {
            grid[i][j] = NULL;
        }
    }
}

void clear_grid(GridNode*** grid) {
    for (int i = 0; i < GRID_SIZE; i++) {
        for (int j = 0; j < GRID_SIZE; j++) {
            GridNode* node = grid[i][j];
            while (node != NULL) {
                GridNode* temp = node;
                node = node->next;
                free(temp);
            }
            grid[i][j] = NULL;
        }
    }
}

void add_to_grid(GridNode*** grid, Agent* agent) {
    GridNode* node = (GridNode*)malloc(sizeof(GridNode));
    node->agent = agent;
    node->next = grid[agent->x][agent->y];
    grid[agent->x][agent->y] = node;
}

void update_grid(Simulation* sim) {
    clear_grid(sim->grid);
    for (int i = 0; i < N_AGENTS; i++) {
        add_to_grid(sim->grid, &sim->agents[i]);
    }
}

int count_infected_neighbors(Simulation* sim, Agent* agent) {
    int count = 0;
    
    for (int dx = -1; dx <= 1; dx++) {
        for (int dy = -1; dy <= 1; dy++) {
            int nx = (agent->x + dx + GRID_SIZE) % GRID_SIZE;
            int ny = (agent->y + dy + GRID_SIZE) % GRID_SIZE;
            
            GridNode* node = sim->grid[nx][ny];
            while (node != NULL) {
                if (node->agent->id != agent->id && 
                    node->agent->state == STATE_I) {
                    count++;
                }
                node = node->next;
            }
        }
    }
    
    return count;
}

void update_agent_state(Simulation* sim, Agent* agent) {
    if (agent->state == STATE_S) {
        int n_infected = count_infected_neighbors(sim, agent);
        if (n_infected > 0) {
            double p = 1.0 - exp(-INFECTION_STRENGTH * n_infected);
            if (genrand_real2() < p) {
                agent->state = STATE_E;
                agent->time_in_state = 0.0;
            }
        }
    }
    else if (agent->state == STATE_E) {
        if (agent->time_in_state >= agent->dE) {
            agent->state = STATE_I;
            agent->time_in_state = 0.0;
        }
    }
    else if (agent->state == STATE_I) {
        if (agent->time_in_state >= agent->dI) {
            agent->state = STATE_R;
            agent->time_in_state = 0.0;
        }
    }
    else if (agent->state == STATE_R) {
        if (agent->time_in_state >= agent->dR) {
            agent->state = STATE_S;
            agent->time_in_state = 0.0;
        }
    }
    
    agent->time_in_state += 1.0;
}

void shuffle_agents(int* indices, int n) {
    for (int i = n - 1; i > 0; i--) {
        int j = rand_int(i + 1);
        int temp = indices[i];
        indices[i] = indices[j];
        indices[j] = temp;
    }
}

void simulation_step(Simulation* sim) {
    // Move all agents randomly
    for (int i = 0; i < N_AGENTS; i++) {
        sim->agents[i].x = rand_int(GRID_SIZE);
        sim->agents[i].y = rand_int(GRID_SIZE);
    }
    
    // Rebuild grid
    update_grid(sim);
    
    // Create random execution order
    int* order = (int*)malloc(N_AGENTS * sizeof(int));
    for (int i = 0; i < N_AGENTS; i++) order[i] = i;
    shuffle_agents(order, N_AGENTS);
    
    // Update agents in random order
    for (int i = 0; i < N_AGENTS; i++) {
        update_agent_state(sim, &sim->agents[order[i]]);
    }
    
    free(order);
}

void count_states(Simulation* sim) {
    memset(sim->counts, 0, 4 * sizeof(int));
    for (int i = 0; i < N_AGENTS; i++) {
        sim->counts[sim->agents[i].state]++;
    }
}

void initialize_simulation(Simulation* sim, unsigned long seed) {
    init_genrand(seed);
    
    printf("Initializing %d agents...\n", N_AGENTS);
    
    // Allocate memory
    sim->agents = (Agent*)malloc(N_AGENTS * sizeof(Agent));
    sim->grid = (GridNode***)malloc(GRID_SIZE * sizeof(GridNode**));
    for (int i = 0; i < GRID_SIZE; i++) {
        sim->grid[i] = (GridNode**)malloc(GRID_SIZE * sizeof(GridNode*));
    }
    init_grid(sim->grid);
    
    sim->counts = (int*)calloc(4, sizeof(int));
    sim->history = (int**)malloc(N_DAYS * sizeof(int*));
    for (int i = 0; i < N_DAYS; i++) {
        sim->history[i] = (int*)malloc(4 * sizeof(int));
    }
    
    // Select random infected agents
    int* infected = (int*)calloc(N_AGENTS, sizeof(int));
    for (int i = 0; i < N_INITIAL_INFECTED; i++) {
        int idx;
        do {
            idx = rand_int(N_AGENTS);
        } while (infected[idx]);
        infected[idx] = 1;
    }
    
    // Initialize agents
    for (int i = 0; i < N_AGENTS; i++) {
        sim->agents[i].id = i;
        sim->agents[i].state = infected[i] ? STATE_I : STATE_S;
        sim->agents[i].x = rand_int(GRID_SIZE);
        sim->agents[i].y = rand_int(GRID_SIZE);
        sim->agents[i].time_in_state = 0.0;
        sim->agents[i].dE = neg_exp(PARAM_E);
        sim->agents[i].dI = neg_exp(PARAM_I);
        sim->agents[i].dR = neg_exp(PARAM_R);
        
        add_to_grid(sim->grid, &sim->agents[i]);
    }
    
    free(infected);
}

void run_simulation(Simulation* sim) {
    printf("Running simulation for %d days...\n", N_DAYS);
    
    for (int day = 0; day < N_DAYS; day++) {
        if (day % 100 == 0) {
            printf("  Day %d/%d\n", day, N_DAYS);
        }
        
        simulation_step(sim);
        count_states(sim);
        
        for (int s = 0; s < 4; s++) {
            sim->history[day][s] = sim->counts[s];
        }
    }
    
    printf("Simulation completed!\n");
}

void save_results(Simulation* sim, const char* filename) {
    FILE* f = fopen(filename, "w");
    fprintf(f, "day,S,E,I,R\n");
    
    for (int day = 0; day < N_DAYS; day++) {
        fprintf(f, "%d,%d,%d,%d,%d\n",
                day,
                sim->history[day][STATE_S],
                sim->history[day][STATE_E],
                sim->history[day][STATE_I],
                sim->history[day][STATE_R]);
    }
    
    fclose(f);
    printf("Results saved to %s\n", filename);
}

void cleanup_simulation(Simulation* sim) {
    free(sim->agents);
    clear_grid(sim->grid);
    for (int i = 0; i < GRID_SIZE; i++) {
        free(sim->grid[i]);
    }
    free(sim->grid);
    free(sim->counts);
    for (int i = 0; i < N_DAYS; i++) {
        free(sim->history[i]);
    }
    free(sim->history);
}

// ============================================================================
// MAIN
// ============================================================================
int main(int argc, char* argv[]) {
    if (argc < 2) {
        printf("Usage: %s <replication_id>\n", argv[0]);
        return 1;
    }
    
    int replication_id = atoi(argv[1]);
    
    printf("======================================================================\n");
    printf("SEIRS AGENT-BASED MODEL - C\n");
    printf("Replication: %d\n", replication_id);
    printf("======================================================================\n");
    
    Simulation sim;
    unsigned long seed = 1000 + replication_id;
    
    initialize_simulation(&sim, seed);
    run_simulation(&sim);
    
    char filename[100];
    sprintf(filename, "results_c_abm_rep%02d.csv", replication_id);
    save_results(&sim, filename);
    
    cleanup_simulation(&sim);
    
    printf("======================================================================\n");
    printf("Simulation finished successfully!\n");
    printf("======================================================================\n");
    
    return 0;
}