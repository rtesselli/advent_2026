from pathlib import Path


def load_data() -> tuple[str, int, int]:
    lines = Path("data/day08.txt").read_text().splitlines()
    seed = lines[0].split(": ")[-1]
    pwd_start = int(lines[1].split(": ")[-1])
    pwd_len = int(lines[2].split(": ")[-1])
    return seed, pwd_start, pwd_len


def sequence_generator(seed: str):
    string = seed
    curr_start = 0
    curr_len = 1
    while True:
        extracted = string[curr_start:curr_start + curr_len]
        string += extracted[::-1]
        for c in extracted[::-1]:
            yield c
        curr_start += 1
        curr_len += 1


def part1(seed: str, pwd_start: int, pwd_len: int) -> str:
    pwd = []
    pwd_start -= len(seed) + 1
    for idx, c in enumerate(sequence_generator(seed)):
        if idx >= pwd_start and idx < pwd_start + pwd_len:
            pwd.append(c)
        if len(pwd) == pwd_len:
            return "".join(pwd)
    return ""


if __name__ == '__main__':
    data = load_data()
    print(data)
    print(part1(*data))
