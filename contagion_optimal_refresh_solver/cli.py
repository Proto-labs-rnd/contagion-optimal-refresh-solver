from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Sequence

from .core import (
    SolverConfig,
    build_default_graph,
    compare_heuristics,
    graph_to_dict,
    load_graph,
    simulate,
    solve_best_plan,
)


def _load_graph_arg(path: str | None):
    return load_graph(path) if path else build_default_graph()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="contagion-optimal-refresh-solver",
        description="Optimize refresh budgets over a contagion graph.",
    )
    parser.add_argument("--graph", help="Path to a graph JSON file.")
    parser.add_argument("--budget", type=int, default=int(os.getenv("CONTAGION_BUDGET", "2")), help="Refresh budget.")
    parser.add_argument("--contagion-factor", type=float, default=float(os.getenv("CONTAGION_CONTAGION_FACTOR", "0.18")))
    parser.add_argument("--critical-penalty", type=float, default=float(os.getenv("CONTAGION_CRITICAL_PENALTY", "0.25")))
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging.")

    sub = parser.add_subparsers(dest="command", required=True)

    p_sim = sub.add_parser("simulate", help="Simulate a refresh set.")
    p_sim.add_argument("--refresh", nargs="*", default=[], help="Nodes to refresh.")
    p_sim.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_solve = sub.add_parser("solve", help="Find the best plan under budget.")
    p_solve.add_argument("--top", type=int, default=5, help="How many plans to print.")
    p_solve.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_cmp = sub.add_parser("compare-heuristics", help="Compare solver vs heuristics.")
    p_cmp.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser


def _dump_json(payload) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s %(message)s")
    graph = _load_graph_arg(args.graph)
    config = SolverConfig(
        budget=args.budget,
        contagion_factor=args.contagion_factor,
        critical_penalty=args.critical_penalty,
    )

    logging.debug("Loaded graph with %d nodes", len(graph.nodes))

    if args.command == "simulate":
        result = simulate(graph, args.refresh, config)
        payload = {"plan": result.plan, "cost": result.cost, "damage": result.damage, "qualities": result.qualities}
        if args.json:
            _dump_json(payload)
        else:
            print(f"plan={result.plan} cost={result.cost} damage={result.damage}")
        return 0

    if args.command == "solve":
        results = solve_best_plan(graph, config)[: args.top]
        payload = [{"plan": r.plan, "cost": r.cost, "damage": r.damage} for r in results]
        if args.json:
            _dump_json(payload)
        else:
            for r in results:
                print(f"plan={r.plan} cost={r.cost} damage={r.damage}")
        return 0

    comparison = compare_heuristics(graph, config)
    payload = {k: {"plan": v.plan, "cost": v.cost, "damage": v.damage} for k, v in comparison.items()}
    if args.json:
        _dump_json(payload)
    else:
        for name, r in comparison.items():
            print(f"{name}: plan={r.plan} cost={r.cost} damage={r.damage}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
