# ==============================================================================
# Makefile for SEIRS Epidemic Model Project
# ==============================================================================

CC = gcc
CXX = g++
CFLAGS = -std=c11 -O3 -Wall -Wextra
CXXFLAGS = -std=c++11 -O3 -Wall -Wextra
LDFLAGS = -lm
PYTHON = python3


ODE_CPP = seirs_ode_cpp
ABM_C = seirs_abm_c
ABM_CPP = seirs_abm_cpp


ODE_CPP_SRC = PARTIE_A_ODE/seirs_ode_cpp.cpp
ABM_C_SRC = PARTIE_B_ABM/seirs_abm_c.c
ABM_CPP_SRC = PARTIE_B_ABM/seirs_abm_cpp.cpp

# Number of replications
N_REPS = 30

.PHONY: all clean cleanall help ode abm compile run_ode run_abm analysis verify

all: compile

help:
	@echo "Available targets: make all, make run_ode, make run_abm, make clean"

compile: ode abm
	@echo "All programs compiled successfully!"

ode: $(ODE_CPP)
abm: $(ABM_C) $(ABM_CPP)

$(ODE_CPP): $(ODE_CPP_SRC)
	$(CXX) $(CXXFLAGS) -o $@ $<

$(ABM_C): $(ABM_C_SRC)
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

$(ABM_CPP): $(ABM_CPP_SRC)
	$(CXX) $(CXXFLAGS) -o $@ $<

run_ode: compile
	@echo "Running Python ODE..."
	$(PYTHON) PARTIE_A_ODE/seirs_ode_python.py
	@echo "Running C++ ODE..."
	./$(ODE_CPP)

run_abm_c: $(ABM_C)
	@for i in $$(seq 0 $$(($(N_REPS)-1))); do ./$(ABM_C) $$i; done

run_abm_cpp: $(ABM_CPP)
	@for i in $$(seq 0 $$(($(N_REPS)-1))); do ./$(ABM_CPP) $$i; done

run_abm_python:
	@for i in $$(seq 0 $$(($(N_REPS)-1))); do $(PYTHON) PARTIE_B_ABM/seirs_abm_python.py $$i; done

run_abm: run_abm_c run_abm_cpp run_abm_python

run_all: run_ode run_abm

analysis:
	$(PYTHON) PARTIE_A_ODE/analysis_ode_notebook.py
	$(PYTHON) PARTIE_B_ABM/analysis_abm_notebook.py

verify:
	$(PYTHON) verify_results.py

clean:
	rm -f $(ODE_CPP) $(ABM_C) $(ABM_CPP)

cleanall: clean
	rm -f results_*.csv analysis_*.png
