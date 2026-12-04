from collections import Counter
from pathlib import Path
from math import prod


def load_values() -> list[int]:
    lines = Path("data/day01.txt").read_text().splitlines()
    return [int(line) for line in lines]


def part1(data: list[int]) -> int:
    counter = Counter(data)
    return prod(value for value, freq in counter.most_common()[:3])


def part2(data: list[int]) -> int:
    counter = Counter(data)
    return prod(value for value, freq in counter.most_common()[-3:])


if __name__ == '__main__':
    values = load_values()
    print(part1(values))
    print(part2(values))
