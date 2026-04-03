from contagion_optimal_refresh_solver import build_default_graph, compare_heuristics, solve_best_plan


graph = build_default_graph()
print(solve_best_plan(graph)[0])
print(compare_heuristics(graph)["solver"])
