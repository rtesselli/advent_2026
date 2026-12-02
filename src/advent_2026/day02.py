from pathlib import Path
from collections import Counter


def read_program() -> str:
    return Path("data/day02.txt").read_text().splitlines()[0]


def get_distance(next_index: int, curr_index: int) -> int:
    if next_index > curr_index:
        return next_index - curr_index
    return 6 - curr_index + next_index


def day02_part1(program: str) -> int:
    distance = 0
    curr_index = 0
    pattern = "roygbv"
    command_to_index = {k: p for p, k in enumerate(pattern)}
    for command in program:
        next_index = command_to_index[command]
        distance += get_distance(next_index, curr_index)
        curr_index = next_index
    return distance


def day02_part2(program: str) -> int:
    distance = 0
    curr_index = 0
    pattern = "roygbv"
    command_to_index = {k: p for p, k in enumerate(pattern)}
    counts = Counter(program)
    while counts:
        candidate_distances = {
            command: get_distance(command_to_index[command], curr_index) for command in counts.keys()
        }
        best_command, best_distance = max(candidate_distances.items(), key=lambda t: t[1])
        distance += best_distance
        counts.subtract(best_command)
        if counts[best_command] == 0:
            counts.pop(best_command)
        curr_index = command_to_index[best_command]
    return distance


if __name__ == '__main__':
    code = read_program()
    print(day02_part1(code))
    print(day02_part2(code))
