from pathlib import Path
import math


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


def part1(str_seed: str, pwd_start: int, pwd_len: int) -> str:
    pwd = []
    pwd_start -= len(str_seed) + 1
    for idx, c in enumerate(sequence_generator(str_seed)):
        if pwd_start <= idx < pwd_start + pwd_len:
            pwd.append(c)
        if len(pwd) == pwd_len:
            return "".join(pwd)
    return ""


def part2(str_seed: str, pwd_start: int, pwd_len: int) -> str:
    pwd_start += 100000000000000
    out = []
    for i in range(pwd_start - 1, pwd_start + pwd_len - 1):
        while i >= len(str_seed):
            group_index = math.floor(-1 / 2 + math.sqrt(1 / 4 + 2 * (i - len(str_seed))))
            group_start = (group_index ** 2 + group_index) // 2 + len(str_seed)
            offset = i - group_start
            i = group_index + (group_index - offset)
        out.append(str_seed[i])
    return "".join(out)


if __name__ == '__main__':
    data = load_data()
    print(part1(*data))
    print(part2(*data))
