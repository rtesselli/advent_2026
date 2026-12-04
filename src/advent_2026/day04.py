from pathlib import Path


def load_strings() -> list[str]:
    return Path("data/day04.txt").read_text().splitlines()


def find_min_len(line: str) -> int:
    if all(c == '?' for c in line):
        return 1
    if len(set(line) - {"?"}) == 1:
        return 1
    for candidate_len in range(2, len(line)):
        groups = [set() for _ in range(candidate_len)]
        for idx, c in enumerate(line):
            groups[idx % candidate_len].add(c)
        if all((len(group) == 1) or (len(group) == 2 and "?" in group) for group in groups):
            return candidate_len
    return len(line)


def part1(strings: list[str]) -> int:
    return sum(find_min_len(line) for line in strings)


def part2(strings: list[str]) -> int:
    big_string = "".join(strings)
    return find_min_len(big_string)


if __name__ == '__main__':
    lines = load_strings()
    print(part1(lines))
    print(part2(lines))
