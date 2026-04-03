# contagion-optimal-refresh-solver

Optimize a limited refresh budget over a dependency graph where decay propagates through contagion paths.

## What it does
- loads a graph from JSON
- simulates refresh + decay propagation
- searches for the best refresh plan under budget
- compares solver output to naive heuristics

## Install
```bash
pip install -e .
```

## Usage
```bash
contagion-optimal-refresh-solver solve
contagion-optimal-refresh-solver simulate --refresh memory_lookup tool_search
contagion-optimal-refresh-solver compare-heuristics --json
```

## Example
```python
from contagion_optimal_refresh_solver import build_default_graph, solve_best_plan

best = solve_best_plan(build_default_graph())[0]
print(best.plan, best.damage)
```

## Configuration
- `--budget`: refresh budget
- `--contagion-factor`: contagion strength
- `--critical-penalty`: penalty for falling below critical quality
- `--graph`: custom graph JSON

## Project layout
- `contagion_optimal_refresh_solver/core.py` — graph model, simulation, solver
- `contagion_optimal_refresh_solver/cli.py` — argparse CLI
- `tests/` — solver and CLI tests
- `examples/` — runnable examples
