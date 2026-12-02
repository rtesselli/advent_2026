from pathlib import Path

def read_program() -> str:
    return Path("data/day02.txt").read_text().splitlines()[0]


def day02_part1(program: str) -> int:
    distance = 0
    curr_index = 0
    pattern = "roygbv"
    command_to_index = {k: p for p, k in enumerate(pattern)}
    for command in program:
        next_index = command_to_index[command]
        if next_index > curr_index:
            distance += next_index - curr_index
        else:
            distance += 6 - curr_index + next_index
        curr_index = next_index
    return distance


if __name__ == '__main__':
    code = read_program()
    print(day02_part1(code))
