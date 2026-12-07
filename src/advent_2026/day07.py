from pathlib import Path
from typing import Callable
from dataclasses import dataclass
import networkx as nx
from functools import partial
import numpy as np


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


def load_instructions() -> tuple[dict[str, Instruction], nx.Graph[str]]:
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


if __name__ == "__main__":
    hints, dep_graph = load_instructions()
    print(part1(hints, dep_graph))
