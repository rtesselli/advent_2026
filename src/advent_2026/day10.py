from pathlib import Path
from typing import Callable

from functools import partial

type Command = Callable[[int], int]


def add_fn(x: int, acc: int) -> int:
    return acc + x


def sub_fn(x: int, acc: int) -> int:
    return x - acc


def if_less(fn: Command, y: int, acc: int) -> int:
    if acc < y:
        return fn(acc)
    return acc


def if_greater(fn: Command, y: int, acc: int) -> int:
    if acc > y:
        return fn(acc)
    return acc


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

    lines = Path("data/day10.txt").read_text().splitlines()
    return [
        parse(line)
        for line in lines
    ]


def part1(commands: list[Command]) -> int:
    acc = 2026
    for command in commands:
        acc = command(acc)
    return acc


if __name__ == '__main__':
    instructions = load_commands()
    print(part1(instructions))
