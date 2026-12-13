from pathlib import Path
from dataclasses import dataclass
from typing import Literal
from copy import deepcopy
import numpy as np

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

    lines = Path("data/day09.txt").read_text().splitlines()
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


def step(
    board: Board,
    position: Point,
    coming_from: Point | None = None,
) -> Point | None:
    symbol = board.points[position].symbol
    delta = (0, 0)
    if coming_from:
        delta = np.array(position) - np.array(coming_from)
        delta = (delta[0].item(), delta[1].item())
    if symbol == "F":
        return ((position[0], position[1] + 1)
                if delta == (-1, 0)
                else (position[0] + 1, position[1]))
    elif symbol == "7":
        return ((position[0] + 1, position[1])
                if delta == (0, 1)
                else (position[0], position[1] - 1))
    elif symbol == "L":
        return ((position[0], position[1] + 1)
                if delta == (1, 0)
                else (position[0] - 1, position[1]))
    elif symbol == "J":
        return ((position[0], position[1] - 1)
                if delta == (1, 0)
                else (position[0] - 1, position[1]))
    elif symbol == "|":
        return ((position[0] + 1, position[1])
                if delta == (1, 0)
                else (position[0] - 1, position[1]))
    elif symbol == "-":
        return ((position[0], position[1] + 1)
                if delta == (0, 1)
                else (position[0], position[1] - 1))
    return None


def find_cycle(board: Board, start: Point) -> list[Point] | None:
    steps = [start]
    next_position = step(board, start)
    curr_position = start
    board_size = get_board_size(board)
    while next_position != start:
        steps.append(next_position)
        next_ = step(board, next_position, curr_position)
        if next_ is None:
            return None
        curr_position = next_position
        next_position = next_
        if len(steps) > board_size:
            return None
    return steps


def get_board_size(board: Board) -> int:
    return sum(v.symbol != "#" for k, v in board.points.items())


def part2(board: Board) -> int:
    def solve_full(curr_board: Board) -> Board | None:
        to_try = [
            (point, sum(c is None for c in data.constraints.values()))
            for point, data in curr_board.points.items()
            if data.symbol == '.'
        ]
        print(f"To try: {len(to_try)}")
        if not to_try:
            cycle = find_cycle(curr_board, (0, 0))
            if cycle and len(cycle) == board_size:
                return curr_board
            return None
        for idx, point in enumerate(sorted(to_try, key=lambda t: t[1])):
            point, _ = point
            (x, y) = point
            print(f"Trial {idx}, point: {point}")
            for symbol in possible_symbols(curr_board, point):
                print(f"Trying: {symbol}")
                copied_board = deepcopy(curr_board)
                copied_board = set_symbol(copied_board, symbol, x, y)
                if any(
                        p for p, d in copied_board.points.items() if
                                d.symbol == '.' and (sum(
                                    c == 'open' for c in d.constraints.values()
                                ) >= 3 or
                                                     sum(
                                                         c == 'close' for c in
                                                                 d.constraints.values()
                                                     ) >= 3)
                ):
                    continue
                after_solve = solve({point}, deepcopy(copied_board))
                diffs = {
                    p
                    for p, d in after_solve.points.items()
                    if after_solve.points[p].symbol != copied_board.points[p].symbol
                }
                small_cycle_found = False
                for p in diffs:
                    cycle = find_cycle(after_solve, p)
                    if cycle:
                        if len(cycle) == board_size:
                            print("Found good cycle")
                            return after_solve
                        print("Found small cycle")
                        small_cycle_found = True
                        break
                if small_cycle_found:
                    continue
                print("Recurring...")
                result = solve_full(after_solve)
                print("Done sub-call")
                if result is not None:
                    print("Sub-call is good")
                    return result
            print(f"Explored all possible symbols for {point}")
            return None
        print(f"Explored all points to try")
        return None

    board_size = get_board_size(board)
    board = solve_full(board)
    return print_cost(board)


if __name__ == '__main__':
    circuit = load_data()
    print(part1(circuit))
    print(part2(circuit))
