from pathlib import Path
import numpy as np
from scipy.signal import convolve2d
from itertools import combinations
from tqdm import tqdm

type Point = tuple[int, int]
type Square = frozenset[Point]


def load_map(test="") -> np.ndarray:
    lines = Path(f"data/day03{f'-{test}' if test else ''}.txt").read_text().splitlines()
    return np.array(
        [[c == '#' for c in line] for line in lines],
        dtype=bool
    )


def create_kernel(size: int) -> np.ndarray:
    k = np.zeros((size, size), dtype=int)
    k[0, 0] = k[size - 1, 0] = k[0, size - 1] = k[size - 1, size - 1] = 1
    return k


def part1(trees: np.ndarray) -> int:
    max_size = np.min(trees.shape)
    squares = 0
    for kernel_size in range(2, max_size + 1):
        kernel = create_kernel(kernel_size)
        convolved = convolve2d(trees, kernel, mode="same", boundary="fill", fillvalue=False)
        squares += np.sum(convolved == 4)
    return squares


def to_coordinates(matrix: np.ndarray) -> set[Point]:
    return set((a.item(), b.item()) for a, b in zip(*np.where(matrix)))


def orthogonal_vector(v: np.ndarray) -> np.ndarray:
    return np.array([-v[1], v[0]], dtype=v.dtype)


def to_tuple(v: np.ndarray) -> Point:
    return v[0], v[1]


def find_square(tree1: Point, tree2: Point, trees: set[Point]) -> Square | None:
    delta = np.array(tree2) - np.array(tree1)
    delta_ort = orthogonal_vector(delta)
    point3 = to_tuple(np.array(tree1) + delta_ort)
    if not point3 in trees:
        return None
    point4 = to_tuple(np.array(tree1) + delta + delta_ort)
    if not point4 in trees:
        return None
    return frozenset([tree1, tree2, point3, point4])


def part2(trees: set[Point]) -> int:
    squares = set()
    for tree1, tree2 in tqdm(combinations(trees, 2)):
        if square_candidate := find_square(tree1, tree2, trees):
            squares.add(square_candidate)
    return len(squares)


if __name__ == '__main__':
    tree_map = load_map()
    print(part1(tree_map))
    tree_coordinates = to_coordinates(tree_map)
    print(part2(tree_coordinates))
