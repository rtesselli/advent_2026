from pathlib import Path
import networkx as nx


def load_graph() -> nx.Graph[int]:
    lines = Path("data/day06.txt").read_text().splitlines()
    g = nx.Graph()
    for line in lines:
        v, neighbors = line.split("-")
        neighbors = neighbors.split(",")
        for n in neighbors:
            g.add_edge(int(v), int(n))
    return g


def find_borders(g: nx.Graph[int]) -> tuple[list[int], set[int]]:
    return [k for k, v in g.degree if v == 2], {k for k, v in g.degree if v <= 3}


def part1(graph) -> int | None:
    corners, borders = find_borders(graph)
    for node in (n for n in g.nodes if n not in borders):
        if (
                nx.shortest_path_length(g, node, corners[0]) ==
                nx.shortest_path_length(g, node, corners[1]) ==
                nx.shortest_path_length(g, node, corners[2]) ==
                nx.shortest_path_length(g, node, corners[3])
        ):
            return node
    return None


if __name__ == '__main__':
    g = load_graph()
    print(part1(g))
