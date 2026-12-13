from pathlib import Path
from dataclasses import dataclass
from typing import Literal
from copy import deepcopy

type Symbol = Literal["F", "7", "L", "J", "|", "-", ".", "#"]
type Position = Literal["up", "down", "left", "right"]
type Point = tuple[int, int]
type Constraint = Literal["open", "close"] | None


@dataclass
class Cell:
    symbol: Symbol
    constraints: dict[Position, Constraint]


@dataclass
class Board:
    size: Point
    points: dict[Point, Cell]

    def __str__(self) -> str:
        lines = []
        for row in range(self.size[0]):
            line = []
            for col in range(self.size[1]):
                line.append(self.points[row, col].symbol)
            lines.append(" ".join(line))
        return "\n".join(lines) + "\n"


def load_data() -> Board:
    def make_empty_constraint() -> dict[Position, Constraint]:
        return {"up": None, "down": None, "left": None, "right": None}

    lines = Path("data/day09-test.txt").read_text().splitlines()
    out = {}
    for row, line in enumerate(lines):
        for col, c in enumerate(line):
            c: Symbol
            out[row, col] = Cell(symbol=c, constraints=make_empty_constraint())
    return Board(size=(len(lines), len(lines[0])), points=out)


def neighbor_points(x: int, y: int) -> tuple[Point, Point, Point, Point]:
    up = (x - 1, y)
    down = (x + 1, y)
    left = (x, y - 1)
    right = (x, y + 1)
    return up, down, left, right


def set_neighbors(board: Board, symbol: Symbol, x: int, y: int) -> Board:
    up, down, left, right = neighbor_points(x, y)
    if symbol == '#':
        if up in board.points:
            board.points[up].constraints["down"] = "close"
        if down in board.points:
            board.points[down].constraints["up"] = "close"
        if left in board.points:
            board.points[left].constraints["right"] = "close"
        if right in board.points:
            board.points[right].constraints["left"] = "close"
    elif symbol == 'F':
        if up in board.points:
            board.points[up].constraints["down"] = "close"
        if down in board.points:
            board.points[down].constraints["up"] = "open"
        if left in board.points:
            board.points[left].constraints["right"] = "close"
        if right in board.points:
            board.points[right].constraints["left"] = "open"
    elif symbol == '7':
        if up in board.points:
            board.points[up].constraints["down"] = "close"
        if down in board.points:
            board.points[down].constraints["up"] = "open"
        if left in board.points:
            board.points[left].constraints["right"] = "open"
        if right in board.points:
            board.points[right].constraints["left"] = "close"
    elif symbol == 'J':
        if up in board.points:
            board.points[up].constraints["down"] = "open"
        if down in board.points:
            board.points[down].constraints["up"] = "close"
        if left in board.points:
            board.points[left].constraints["right"] = "open"
        if right in board.points:
            board.points[right].constraints["left"] = "close"
    elif symbol == 'L':
        if up in board.points:
            board.points[up].constraints["down"] = "open"
        if down in board.points:
            board.points[down].constraints["up"] = "close"
        if left in board.points:
            board.points[left].constraints["right"] = "close"
        if right in board.points:
            board.points[right].constraints["left"] = "open"
    elif symbol == '-':
        if up in board.points:
            board.points[up].constraints["down"] = "close"
        if down in board.points:
            board.points[down].constraints["up"] = "close"
        if left in board.points:
            board.points[left].constraints["right"] = "open"
        if right in board.points:
            board.points[right].constraints["left"] = "open"
    elif symbol == '|':
        if up in board.points:
            board.points[up].constraints["down"] = "open"
        if down in board.points:
            board.points[down].constraints["up"] = "open"
        if left in board.points:
            board.points[left].constraints["right"] = "close"
        if right in board.points:
            board.points[right].constraints["left"] = "close"
    return board


def set_symbol(board: Board, symbol: Symbol, x: int, y: int) -> Board:
    board.points[x, y].symbol = symbol
    return set_neighbors(board, symbol, x, y)


def initialize_board(board: Board) -> Board:
    for row, col in board.points.keys():
        if row == 0:
            board.points[row, col].constraints["up"] = "close"
        elif row == board.size[0] - 1:
            board.points[row, col].constraints["down"] = "close"
        if col == 0:
            board.points[row, col].constraints["left"] = "close"
        elif col == board.size[1] - 1:
            board.points[row, col].constraints["right"] = "close"
        if board.points[row, col].symbol != ".":
            set_neighbors(board, board.points[row, col].symbol, row, col)
    return board


def find_candidate(board: Board, x: int, y: int) -> Symbol | None:
    if board.points[x, y].symbol != '.':
        return None
    if sum(v is None for v in board.points[x, y].constraints.values()) <= 2:
        up = board.points[x, y].constraints["up"]
        down = board.points[x, y].constraints["down"]
        left = board.points[x, y].constraints["left"]
        right = board.points[x, y].constraints["right"]
        if (left == 'open' and right == 'open') or (
                up == 'close' and down == 'close'):
            return "-"
        if (up == 'open' and down == 'open') or (
                left == 'close' and right == 'close'):
            return "|"
        if (right == 'open' and down == 'open') or (
                up == 'close' and left == 'close'):
            return "F"
        if (left == 'open' and down == 'open') or (
                up == 'close' and right == 'close'):
            return "7"
        if (left == 'open' and up == 'open') or (
                down == 'close' and right == 'close'):
            return "J"
        if (right == 'open' and up == 'open') or (
                down == 'close' and left == 'close'):
            return "L"
    return None


def fill_ready(board: Board) -> set[Point]:
    filled = set()
    for row, col in board.points.keys():
        if candidate := find_candidate(board, row, col):
            board = set_symbol(board, candidate, row, col)
            filled.add((row, col))
    return filled


def solve(queue: set[Point], board: Board) -> Board:
    while queue:
        x, y = queue.pop()
        for neighbor in neighbor_points(x, y):
            if neighbor in board.points:
                x_neighbor, y_neighbor = neighbor
                new_symbol = find_candidate(board, x_neighbor, y_neighbor)
                if new_symbol:
                    set_symbol(board, new_symbol, x_neighbor, y_neighbor)
                    queue.add(neighbor)
    return board


def partial_board_fix(board: Board) -> Board:
    board = initialize_board(board)
    queue = fill_ready(board)
    return solve(queue, board)


def print_cost(board: Board):
    cost = 0
    for row, col in board.points:
        component = board.points[row, col].symbol
        match component:
            case "|":
                component_cost = 2
            case "-":
                component_cost = 3
            case "F":
                component_cost = 5
            case "7":
                component_cost = 7
            case "L":
                component_cost = 11
            case "J":
                component_cost = 13
            case _:
                component_cost = 0
        cost += component_cost * (1 + row + col * 1000)
    return cost


def part1(board: Board) -> int:
    board = partial_board_fix(board)
    return print_cost(board)


def is_possible(symbol: Symbol, constraints: dict[Position, Constraint]) -> bool:
    up = constraints["up"]
    down = constraints["down"]
    left = constraints["left"]
    right = constraints["right"]
    if symbol == 'F':
        return down != "close" and right != "close" and up != "open" and left != "open"
    elif symbol == "7":
        return down != "close" and left != "close" and up != "open" and right != "open"
    elif symbol == "L":
        return up != "close" and right != "close" and down != "open" and left != "open"
    elif symbol == 'J':
        return up != "close" and left != "close" and down != "open" and right != "open"
    elif symbol == '|':
        return up != "close" and down != "close" and left != "open" and right != "open"
    elif symbol == '-':
        return left != "close" and right != "close" and up != "open" and down != "open"
    else:
        return False


def possible_symbols(board: Board, point: Point) -> list[Symbol]:
    return [
        symbol for symbol in ("F", "7", "L", "J", "|", "-", "#", ".")
        if is_possible(symbol, board.points[point].constraints)
    ]


def part2(board: Board) -> int:
    def solve_full(curr_board: Board) -> Board:
        to_investigate = [
            point
            for point, data in board.points.items()
            if data.symbol == '.'
        ]
        if not to_investigate:
            return curr_board
        copied_board = deepcopy(curr_board)
        for point in to_investigate:
            x, y = point
            for symbol in possible_symbols(curr_board, point):
                copied_board = set_symbol(copied_board, symbol, x, y)
                copied_board = solve({point}, copied_board)
                print(copied_board)

    board = solve_full(board)
    return print_cost(board)


if __name__ == '__main__':
    circuit = load_data()
    result = part1(circuit)
    print(part2(circuit))
