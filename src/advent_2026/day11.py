from pathlib import Path
from typing import Callable
from tqdm import tqdm

from functools import partial

type Command = Callable[[int], int]

type ICommand = Callable[[int], set[int]]


def add_fn(x: int, acc: int) -> int:
    return acc + x


def sub_fn(x: int, acc: int) -> int:
    return x - acc


def add_inv(x: int, acc: int) -> set[int]:
    return {acc - x}


def sub_inv(x: int, acc: int) -> set[int]:
    return {x - acc}


def if_less(fn: Command, y: int, acc: int) -> int:
    if acc < y:
        return fn(acc)
    return acc


def if_greater(fn: Command, y: int, acc: int) -> int:
    if acc > y:
        return fn(acc)
    return acc


def if_less_inv(fn_inv: ICommand, y: int, acc: int) -> set[int]:
    candidates = set()
    result1 = fn_inv(acc).pop()
    if result1 < y:
        candidates.add(result1)
    if acc >= y:
        candidates.add(acc)
    return candidates


def if_greater_inv(fn_inv: ICommand, y: int, acc: int) -> set[int]:
    candidates = set()
    result1 = fn_inv(acc).pop()
    if result1 > y:
        candidates.add(result1)
    if acc <= y:
        candidates.add(acc)
    return candidates


def load_commands() -> list[Command]:
    def parse(text: str) -> Command:
        left, right = text.split(" = ")
        condition = None
        if "if" in right:
            fn_text, condition = right.split(" if ")
        else:
            fn_text = right
        if "+" in fn_text:
            acc, value = fn_text.split(" + ")
            fn = partial(add_fn, int(value))
        else:
            value, acc = fn_text.split(" - ")
            fn = partial(sub_fn, int(value))
        if condition:
            if ">" in condition:
                value = condition.split(" > ")[-1]
                fn = partial(if_greater, fn, int(value))
            else:
                value = condition.split(" < ")[-1]
                fn = partial(if_less, fn, int(value))
        return fn

    lines = Path("data/day11.txt").read_text().splitlines()
    return [
        parse(line)
        for line in lines
    ]


def load_inverse_commands() -> list[ICommand]:
    def parse(text: str) -> ICommand:
        left, right = text.split(" = ")
        condition = None
        if "if" in right:
            fn_text, condition = right.split(" if ")
        else:
            fn_text = right
        if "+" in fn_text:
            acc, value = fn_text.split(" + ")
            fn = partial(add_inv, int(value))
        else:
            value, acc = fn_text.split(" - ")
            fn = partial(sub_inv, int(value))
        if condition:
            if ">" in condition:
                value = condition.split(" > ")[-1]
                fn = partial(if_greater_inv, fn, int(value))
            else:
                value = condition.split(" < ")[-1]
                fn = partial(if_less_inv, fn, int(value))
        return fn

    lines = Path("data/day11.txt").read_text().splitlines()
    return [
        parse(line)
        for line in lines
    ][::-1]


def part1(commands: list[Command]) -> int:
    acc = 2026
    for command in commands:
        acc = command(acc)
    return acc


def part2(commands: list[ICommand]) -> int:
    frontier = {2026}
    for command in tqdm(commands, desc="First loop"):
        # print(f"Frontier: {frontier}")
        # print(f"Command: {command}")
        new_frontier = set()
        for value in frontier:
            values = command(value)
            # print(f"Output for input {value}: {values}")
            new_frontier = new_frontier.union(values)
        frontier = new_frontier
    return len(frontier)


if __name__ == '__main__':
    # instructions = load_commands()
    # print(part1(instructions))
    instructions = load_inverse_commands()
    # print(instructions)
    print(part2(instructions))
