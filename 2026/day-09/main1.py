PIPES = {
    "|": {"N", "S"},
    "-": {"W", "E"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"},
}

DIRS = {
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
    "W": (0, -1, "E"),
    "E": (0, 1, "W"),
}

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def deduce(grid: list[list[str]]) -> list[list[str]]:
  rows, cols = len(grid), len(grid[0])
  changed = True

  while changed:
    changed = False
    for r in range(rows):
      for c in range(cols):
        if grid[r][c] != ".":
          continue

        must_connect = set()
        cant_connect = set()

        for d, (dr, dc, opp) in DIRS.items():
          nr, nc = r + dr, c + dc
          if not (0 <= nr < rows and 0 <= nc < cols):
            cant_connect.add(d)
          else:
            nb = grid[nr][nc]
            if nb == "#":
              cant_connect.add(d)
            elif nb in PIPES:
              if opp in PIPES[nb]:
                must_connect.add(d)
              else:
                cant_connect.add(d)

        valid = [
            shape
            for shape, dirs in PIPES.items()
            if must_connect.issubset(dirs) and dirs.isdisjoint(cant_connect)
        ]

        if len(valid) == 1:
          grid[r][c] = valid[0]
          changed = True

  return grid


def total_print_time(grid: list[list[str]]) -> int:
  total = 0
  for r, row in enumerate(grid):
    for c, ch in enumerate(row):
      if ch in BASE_TIME:
        position_factor = 1 + r + 1000 * c
        total += BASE_TIME[ch] * position_factor
  return total


def solve(filename: str = "input.txt") -> int:
  with open(filename, "r", encoding="utf-8") as f:
    grid = [list(line.strip()) for line in f if line.strip()]

  repaired = deduce(grid)
  return total_print_time(repaired)


if __name__ == "__main__":
  print("Part 1:", solve("input.txt"))