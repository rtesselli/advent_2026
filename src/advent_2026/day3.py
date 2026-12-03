from pathlib import Path
import numpy as np
from scipy.signal import convolve2d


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


if __name__ == '__main__':
    tree_map = load_map()
    print(part1(tree_map))
