from __future__ import annotations

import json
from pathlib import Path

from contagion_optimal_refresh_solver import (
    SolverConfig,
    build_default_graph,
    compare_heuristics,
    load_graph,
    simulate,
    solve_best_plan,
)
from contagion_optimal_refresh_solver.cli import main


def test_default_solver_prefers_relay_pair():
    graph = build_default_graph()
    best = solve_best_plan(graph)[0]
    assert best.plan == ("memory_lookup", "tool_search")
    assert best.damage == 2.9083


def test_simulation_is_deterministic_for_fixed_plan():
    graph = build_default_graph()
    result = simulate(graph, ["file_read"], SolverConfig(budget=2))
    assert result.plan == ("file_read",)
    assert result.cost == 2
    assert result.damage == 3.2031


def test_compare_heuristics_includes_solver_and_naive_picks():
    comparison = compare_heuristics(build_default_graph())
    assert comparison["solver"].damage < comparison["most_decayed"].damage
    assert comparison["solver"].damage < comparison["highest_degree"].damage
    assert comparison["split_relay"].damage == comparison["solver"].damage


def test_load_graph_from_json(tmp_path: Path):
    fixture = {
        "nodes": {
            "a": {"quality": 0.4, "refresh_gain": 0.2, "cost": 1},
            "b": {"quality": 0.5, "refresh_gain": 0.1, "cost": 1},
        },
        "edges": {"a": ["b"]},
    }
    path = tmp_path / "graph.json"
    path.write_text(json.dumps(fixture))
    graph = load_graph(path)
    assert graph.nodes["a"].quality == 0.4
    assert graph.edges == {"a": ["b"]}


def test_cli_help_and_simulate_json_output(capsys):
    try:
        main(["solve", "--help"])
    except SystemExit as exc:
        assert exc.code == 0
    assert main(["simulate", "--json", "--refresh", "memory_lookup", "tool_search"]) == 0
    out = capsys.readouterr().out
    assert '"damage": 2.9083' in out
