graph = {
    "A": ["B", "C"],
    "B": ["C"],
    "C": [],
    "D": ["A"]
}

if "E" not in graph:
    graph["E"] = []

print(graph)