from pathlib import Path
from typing import Callable
from dataclasses import dataclass
import networkx as nx
from functools import partial
import numpy as np
from collections import defaultdict
import matplotlib.pyplot as plt


type Point = tuple[int, int]
type Instruction_fn = Callable[[], Point] | Callable[[Point], Point] | Callable[[Point, Point], Point]


@dataclass
class Instruction:
    fn: Instruction_fn
    arguments: list[str]


def at_function(x: int, y: int) -> Point:
    return x, y


def between_function(node_a: Point, node_b: Point) -> Point:
    middle = (np.array(node_a) + np.array(node_b)) / 2
    return middle[0].item(), middle[1].item()


def from_function(x: int, y:int, node: Point) -> Point:
    destination = np.array(node) + np.array([x, y])
    return destination[0].item(), destination[1].item()


def external_function(middle: Point, node: Point) -> Point:
    delta = np.array(middle) - np.array(node)
    point = middle + delta
    return point[0].item(), point[1].item()


def parse(text: str) -> tuple[str, Point | None, list[str]]:
    if "from" in text:
        left, right = text.split(" from ")
        x, y = left.split(",")
        return "from", (int(x), int(y)), [right.strip()]
    elif "between" in text:
        _, right = text.split("between")
        left, right = right.split(" and ")
        return "between", None, [left.strip(), right.strip()]
    else:
        _, right = text.split("at")
        left, right = right.split(",")
        return "at", (int(left), int(right)), []

def make_instruction_fn(instruction_type: str, point: Point | None) -> Instruction_fn:
    match instruction_type:
        case "at":
            return partial(at_function, *point)
        case "between":
            return between_function
        case _:
            return partial(from_function, *point)


def load_instructions() -> tuple[dict[str, Instruction], nx.Graph[str]]:
    lines = Path("data/day07.txt").read_text().splitlines()
    instructions = {}
    graph = nx.DiGraph()
    for line in lines:
        node, instruction = line.split(" is ")
        instruction_type, point, deps = parse(instruction)
        instructions[node] = Instruction(make_instruction_fn(instruction_type, point), deps)
        for dep in deps:
            graph.add_edge(dep.strip(), node.strip())
    return instructions, graph


def find_redundants(instructions: list[Instruction]) -> list[Instruction]:
    if all(instruction.arguments for instruction in instructions):
        return []
    return [
        instruction
        for instruction in instructions
        if instruction.arguments
    ]
    

def load_instructions2() -> tuple[dict[str, list[Instruction]], nx.Graph[str]]:
    lines = Path("data/day07-test3.txt").read_text().splitlines()
    instructions = defaultdict(list)
    graph = nx.DiGraph()
    for line in lines:
        node, instruction = line.split(" is ")
        instruction_type, point, deps = parse(instruction)
        instructions[node].append(Instruction(make_instruction_fn(instruction_type, point), deps))
        for dep in deps:
            graph.add_edge(dep.strip(), node.strip())
        if instruction_type == 'from':
            instructions[deps[0]].append(Instruction(make_instruction_fn(instruction_type, point), [node]))
            graph.add_edge(node.strip(), deps[0].strip())
        if instruction_type == 'between':
            external1, external2 = deps
            instructions[external1].append(Instruction(external_function, [node, external2]))
            graph.add_edge(node.strip(), external1.strip())
            graph.add_edge(external2.strip(), external1.strip())
            instructions[external2].append(Instruction(external_function, [node, external1]))
            graph.add_edge(node.strip(), external2.strip())
            graph.add_edge(external1.strip(), external2.strip())
    for node, node_instructions in instructions.items():
        redundants = find_redundants(node_instructions)
        for redundant in redundants:
            for argument in redundant.arguments:
                if graph.has_edge(argument, node):
                    graph.remove_edge(argument, node)
        if redundants:
            instructions[node] = [instruction for instruction in node_instructions if not instruction.arguments]
    return instructions, graph
        


def get_values(arguments: list[str], values: dict[str, Point]) -> list[Point]:
    return [
        values[arg]
        for arg in arguments
    ]


def part1(instructions: dict[str, Instruction], dependency_graph: nx.Graph[str]) -> Point:
    results = {}
    shovel_ancestors = nx.ancestors(dependency_graph, "SHOVEL") | {"SHOVEL"}
    subgraph = dependency_graph.subgraph(shovel_ancestors)
    for node in nx.topological_sort(subgraph):
        instruction = instructions[node]
        values = get_values(instruction.arguments, results)
        results[node] = instruction.fn(*values)
    return results["SHOVEL"]

def show_graph(graph: nx.Graph[int], nodes: set[str]):
    plt.figure(3, figsize=(24, 24))
    nx.draw(graph, node_size=1, labels={n: n for n in graph.nodes if n in nodes})
    plt.show()


def part2(instructions: dict[str, list[Instruction]], dependency_graph: nx.Graph[str]) -> Point:
    results = {}
    x_ancestors = nx.ancestors(dependency_graph, "X") | {"X"}
    subgraph = dependency_graph.subgraph(x_ancestors)
    subgraph = subgraph.to_undirected()
    subgraph = nx.minimum_spanning_tree(subgraph)
    parent = dict(nx.bfs_predecessors(subgraph, "X"))
    dag = nx.DiGraph()
    dag.add_nodes_from(subgraph.nodes())
    dag.add_edges_from((child, par) for child, par in parent.items())
    show_graph(dag, {"X", "SHOVEL"})
    for node in nx.topological_sort(dag):
        node_instructions = instructions[node]
        for instruction in node_instructions:
            try:
                values = get_values(instruction.arguments, results)
            except:
                continue
            results[node] = instruction.fn(*values)
    return results["X"]


if __name__ == "__main__":
    #hints, dep_graph = load_instructions()
    #print(part1(hints, dep_graph))
    hints, dep_graph = load_instructions2()
    print(part2(hints, dep_graph))
