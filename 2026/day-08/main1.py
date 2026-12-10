import math
import re


def get_char(seed: str, idx: int) -> str:
  base_len = len(seed)
  while idx > base_len:
    diff = idx - base_len
    n = (1 + math.isqrt(1 + 8 * (diff - 1))) // 2
    prev_len = base_len + (n - 1) * n // 2

    k = idx - prev_len
    idx = 2 * n - k
  return seed[idx - 1]


def solve(filename: str = "input.txt") -> str:
  with open(filename, "r", encoding="utf-8") as f:
    text = f.read()

  seed = re.search(r"Seed:\s*([A-Za-z]+)", text).group(1)
  start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
  length = int(re.search(r"Password length:\s*(\d+)", text).group(1))

  return "".join(get_char(seed, i) for i in range(start, start + length))


if __name__ == "__main__":
  print(solve("input.txt"))