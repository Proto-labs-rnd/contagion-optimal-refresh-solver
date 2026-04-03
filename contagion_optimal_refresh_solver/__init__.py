"""Contagion-optimal refresh solver package."""

from .core import (
    Graph,
    Node,
    PlanResult,
    SolverConfig,
    build_default_graph,
    compare_heuristics,
    load_graph,
    solve_best_plan,
    simulate,
)

__all__ = [
    "Graph",
    "Node",
    "PlanResult",
    "SolverConfig",
    "build_default_graph",
    "compare_heuristics",
    "load_graph",
    "solve_best_plan",
    "simulate",
]

__version__ = "0.1.0"
