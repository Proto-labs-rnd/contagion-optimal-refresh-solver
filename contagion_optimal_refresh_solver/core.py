from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Any, Iterable
import json
import math


@dataclass(frozen=True)
class Node:
    name: str
    quality: float
    refresh_gain: float
    cost: int
    critical: float = 0.6


@dataclass(frozen=True)
class Graph:
    nodes: dict[str, Node]
    edges: dict[str, list[str]]


@dataclass(frozen=True)
class SolverConfig:
    budget: int = 2
    contagion_factor: float = 0.18
    critical_penalty: float = 0.25


@dataclass(frozen=True)
class PlanResult:
    plan: tuple[str, ...]
    cost: int
    damage: float
    qualities: dict[str, float]


DEFAULT_GRAPH = Graph(
    nodes={
        "file_read": Node("file_read", 0.35, 0.45, 2),
        "memory_lookup": Node("memory_lookup", 0.48, 0.30, 1),
        "tool_search": Node("tool_search", 0.52, 0.25, 1),
        "router": Node("router", 0.58, 0.20, 1),
        "planner": Node("planner", 0.62, 0.20, 1),
        "synthesizer": Node("synthesizer", 0.67, 0.15, 1),
        "reporter": Node("reporter", 0.72, 0.10, 1),
    },
    edges={
        "file_read": ["memory_lookup", "tool_search", "router"],
        "memory_lookup": ["planner", "synthesizer"],
        "tool_search": ["planner"],
        "router": ["planner", "reporter"],
        "planner": ["synthesizer", "reporter"],
        "synthesizer": ["reporter"],
    },
)


def load_graph(path: str | Path) -> Graph:
    data = json.loads(Path(path).read_text())
    nodes = {
        name: Node(
            name=name,
            quality=float(spec["quality"]),
            refresh_gain=float(spec["refresh_gain"]),
            cost=int(spec["cost"]),
            critical=float(spec.get("critical", 0.6)),
        )
        for name, spec in data["nodes"].items()
    }
    edges = {k: list(v) for k, v in data["edges"].items()}
    return Graph(nodes=nodes, edges=edges)


def build_default_graph() -> Graph:
    return DEFAULT_GRAPH


def _apply_refreshes(graph: Graph, refresh_set: Iterable[str]) -> dict[str, float]:
    qualities = {name: node.quality for name, node in graph.nodes.items()}
    for name in refresh_set:
        node = graph.nodes[name]
        qualities[name] = min(1.0, qualities[name] + node.refresh_gain)
    return qualities


def propagate(graph: Graph, qualities: dict[str, float], config: SolverConfig) -> dict[str, float]:
    updated = dict(qualities)
    for parent, children in graph.edges.items():
        deficit = max(0.0, 1.0 - qualities[parent])
        for child in children:
            updated[child] = max(0.0, updated[child] - config.contagion_factor * deficit)
    return updated


def damage(graph: Graph, qualities: dict[str, float], config: SolverConfig) -> float:
    total = 0.0
    for name, q in qualities.items():
        node = graph.nodes[name]
        critical_gap = config.critical_penalty if q < node.critical else 0.0
        total += (1.0 - q) ** 2 + critical_gap
    return round(total, 4)


def simulate(graph: Graph, refreshes: Iterable[str] = (), config: SolverConfig | None = None) -> PlanResult:
    config = config or SolverConfig()
    refreshed = _apply_refreshes(graph, refreshes)
    propagated = propagate(graph, refreshed, config)
    total_cost = sum(graph.nodes[name].cost for name in refreshes)
    return PlanResult(tuple(refreshes), total_cost, damage(graph, propagated, config), propagated)


def solve_best_plan(graph: Graph, config: SolverConfig | None = None) -> list[PlanResult]:
    config = config or SolverConfig()
    names = list(graph.nodes)
    plans: list[PlanResult] = []
    for size in range(1, len(names) + 1):
        for combo in combinations(names, size):
            cost = sum(graph.nodes[name].cost for name in combo)
            if cost > config.budget:
                continue
            plans.append(simulate(graph, combo, config))
    return sorted(plans, key=lambda p: (p.damage, p.cost, len(p.plan), p.plan))


def compare_heuristics(graph: Graph, config: SolverConfig | None = None) -> dict[str, PlanResult]:
    config = config or SolverConfig()
    ranked = solve_best_plan(graph, config)
    most_decayed = sorted(graph.nodes, key=lambda n: graph.nodes[n].quality)[:1]
    highest_degree = sorted(graph.nodes, key=lambda n: len(graph.edges.get(n, [])), reverse=True)[:1]
    split_relay = ["memory_lookup", "tool_search"]
    return {
        "solver": ranked[0],
        "most_decayed": simulate(graph, most_decayed, config),
        "highest_degree": simulate(graph, highest_degree, config),
        "split_relay": simulate(graph, split_relay, config),
    }


def graph_to_dict(graph: Graph) -> dict[str, Any]:
    return {
        "nodes": {
            name: {
                "quality": node.quality,
                "refresh_gain": node.refresh_gain,
                "cost": node.cost,
                "critical": node.critical,
            }
            for name, node in graph.nodes.items()
        },
        "edges": graph.edges,
    }
