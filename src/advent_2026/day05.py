from pathlib import Path
from typing import Callable
from functools import partial
import re

type Command = Callable[[int], int]


def number_fn(x: int, acc: int) -> int:
    if acc == 0:
        return x
    return int(str(acc) + str(x))


def prod_fn(x: int, acc: int) -> int:
    return acc * x


def div_fn(x: int, acc: int) -> int:
    return acc // x


def replace_fn(x: int, y: int, acc: int) -> int:
    return int(str(acc).replace(str(x), str(y)))


def to_oct(acc: int) -> int:
    return int(oct(acc)[2:])


def backspace(acc: int) -> int:
    str_acc = str(acc)
    if len(str_acc) == 1:
        return 0
    return int(str_acc[:-1])


def create_command(text: str) -> Command:
    if text.isnumeric():
        fn = partial(number_fn, int(text))
        fn.__name__ = "number"
        return fn
    if text.startswith("*"):
        fn = partial(prod_fn, int(text[-1]))
        fn.__name__ = "prod"
        return fn
    if text.startswith("/"):
        fn = partial(div_fn, int(text[-1]))
        fn.__name__ = "div"
        return fn
    if "->" in text:
        a, b = text.split("->")
        fn = partial(replace_fn, a, b)
        fn.__name__ = f"replace_{a}"
        return fn
    if text == "oct":
        return to_oct
    return backspace


def load_commands() -> set[Command]:
    line = Path("data/day05.txt").read_text().splitlines()[0]
    regex = r"\[([\*\/]?[0-9](?:->[0-9])?|oct|bksp)\]"
    return {
        create_command(command_str)
        for command_str in re.findall(regex, line)
    }


def drop_unsafe(acc: int, candidates: set[Command]) -> set[Command]:
    safe = set()
    for command in candidates:
        if command(acc) <= 9999:
            safe.add(command)
    return safe


def to_exclude(acc: int, command: Command) -> bool:
    if command.__name__.startswith("replace"):
        to_replace = command.__name__.split("_")[-1]
        return to_replace not in str(acc)
    if command.__name__ == 'oct':
        return acc < 8
    return False


cache = set()


def explore(commands: set[Command], acc: int, step: int, seen: set[int], max_step: int = 3) -> set[int]:
    cache.add((acc, step))
    if step == max_step:
        return set()
    if acc == 0:
        next_candidates = {
            command
            for command in commands
            if command.__name__ in {"number", "replace_0"}
        }
    else:
        next_candidates = {
            command
            for command in commands
            if not to_exclude(acc, command)
        }
    next_candidates = drop_unsafe(acc, next_candidates)
    to_add = set()
    for command in next_candidates:
        next_acc = command(acc)
        to_add.add(next_acc)
        if (next_acc, step + 1) not in cache:
            seen = seen.union(explore(commands, next_acc, step + 1, seen, max_step=max_step))
    seen = seen.union(to_add)
    return seen


def part1(commands: set[Command]) -> int:
    values = explore(commands, 0, 0, {0})
    return sum(values)


def part2(commands: set[Command]) -> int:
    global cache
    cache = set()
    values = explore(commands, 0, 0, {0}, max_step=20)
    return sum(values)


if __name__ == '__main__':
    buttons = load_commands()
    print(part1(buttons))
    print(part2(buttons))
