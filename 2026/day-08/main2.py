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


def get_password(seed: str, start: int, length: int) -> str:
  return "".join(get_char(seed, i) for i in range(start, start + length))


def solve(filename: str = "input.txt") -> tuple[str, str]:
  with open(filename, "r", encoding="utf-8") as f:
    text = f.read()

  seed = re.search(r"Seed:\s*([A-Za-z]+)", text).group(1)
  start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
  length = int(re.search(r"Password length:\s*(\d+)", text).group(1))

  part1 = get_password(seed, start, length)
  part2 = get_password(seed, start + 100_000_000_000_000, length)
  return part1, part2


if __name__ == "__main__":
  p1, p2 = solve("input.txt")
  print("Part 1:", p1)
  print("Part 2:", p2)