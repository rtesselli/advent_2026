from pathlib import Path
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np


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


def show_graph(graph: nx.Graph[int], nodes: list[int]):
    plt.figure(3, figsize=(24, 24))
    nx.draw_spectral(graph, node_size=1, labels={n: n for n in graph.nodes if n in nodes})
    plt.show()


def part2(graph: nx.Graph[int]) -> str:
    corners, borders = find_borders(graph)
    curr_node = corners[0]
    if nx.shortest_path_length(graph, corners[0], corners[1]) > nx.shortest_path_length(graph, corners[0], corners[2]):
        destination_node = corners[2]
    else:
        destination_node = corners[1]
    coords_to_node = {}
    node_to_coords = {}
    row = 0
    while len(coords_to_node) != len(graph.nodes):
        path = nx.shortest_path(graph, curr_node, destination_node)
        # show_graph(graph, path)
        for col, node in enumerate(path):
            coords_to_node[row, col] = node
            node_to_coords[node] = (row, col)
        try:
            curr_node = next(n for n in nx.neighbors(graph, curr_node) if n not in node_to_coords.keys())
        except StopIteration:
            curr_node = None
        try:
            destination_node = next(n for n in nx.neighbors(graph, destination_node) if n not in node_to_coords.keys())
        except StopIteration:
            destination_node = None
        row += 1
    # delta1 = np.array(node_to_coords[1]) - np.array([47,30])
    # delta2 = np.array(node_to_coords[2]) - np.array([29,59])
    # delta3 = np.array(node_to_coords[3]) - np.array([56,35])
    show_graph(graph, [1, 2, 3])
    # x, y -> y, -x
    # print(delta1)
    remapped = {k: (y, -x) for k, (x, y) in node_to_coords.items()}
    print(remapped)
    # x + 20, y + 66


if __name__ == '__main__':
    g = load_graph()
    print(part1(g))
    print(part2(g))
