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


def total_print_time(grid: list[list[str]]) -> int:
  total = 0
  for r, row in enumerate(grid):
    for c, ch in enumerate(row):
      if ch in BASE_TIME:
        total += BASE_TIME[ch] * (1 + r + 1000 * c)
  return total


def propagate(
    dom: list[list[set[str]]], grid: list[list[str]], rows: int, cols: int
) -> bool:
  changed = True
  while changed:
    changed = False
    for r in range(rows):
      for c in range(cols):
        if grid[r][c] == "#":
          continue
        if not dom[r][c]:
          return False

        new_dom = set(dom[r][c])
        for d, (dr, dc, opp) in DIRS.items():
          nr, nc = r + dr, c + dc
          if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
            new_dom = {p for p in new_dom if d not in PIPES[p]}
          else:
            nb_dom = dom[nr][nc]
            if not nb_dom:
              return False
            can_conn = any(opp in PIPES[p] for p in nb_dom)
            must_conn = all(opp in PIPES[p] for p in nb_dom)
            if not can_conn:
              new_dom = {p for p in new_dom if d not in PIPES[p]}
            elif must_conn:
              new_dom = {p for p in new_dom if d in PIPES[p]}

        if not new_dom:
          return False
        if len(new_dom) < len(dom[r][c]):
          dom[r][c] = new_dom
          changed = True
  return True


def has_no_premature_loop(
    dom: list[list[set[str]]],
    grid: list[list[str]],
    rows: int,
    cols: int,
    total_traces: int,
) -> bool:
  visited = set()
  for r in range(rows):
    for c in range(cols):
      if grid[r][c] == "#" or len(dom[r][c]) != 1 or (r, c) in visited:
        continue

      stack = [(r, c)]
      comp = set()
      closed = True
      while stack:
        cr, cc = stack.pop()
        if (cr, cc) in comp:
          continue
        comp.add((cr, cc))
        p = next(iter(dom[cr][cc]))
        for d in PIPES[p]:
          dr, dc, _ = DIRS[d]
          nr, nc = cr + dr, cc + dc
          if len(dom[nr][nc]) == 1:
            if (nr, nc) not in comp:
              stack.append((nr, nc))
          else:
            closed = False

      visited |= comp
      if closed and len(comp) < total_traces:
        return False
  return True


def solve(filename: str = "input.txt") -> tuple[int, int]:
  with open(filename, "r", encoding="utf-8") as f:
    grid = [list(line.strip()) for line in f if line.strip()]

  rows, cols = len(grid), len(grid[0])
  domains = [[set() for _ in range(cols)] for _ in range(rows)]
  total_traces = 0

  for r in range(rows):
    for c in range(cols):
      ch = grid[r][c]
      if ch == "#":
        continue
      total_traces += 1
      domains[r][c] = {ch} if ch in PIPES else set(PIPES.keys())

  # Part 1: Deterministic single-pass/fixed-point local deduction
  p1_dom = [[set(cell) for cell in row] for row in domains]
  propagate(p1_dom, grid, rows, cols)
  p1_grid = [
      [
          next(iter(p1_dom[r][c]))
          if len(p1_dom[r][c]) == 1
          else ("#" if grid[r][c] == "#" else ".")
          for c in range(cols)
      ]
      for r in range(rows)
  ]
  part1 = total_print_time(p1_grid)

  # Part 2: Full single closed loop deduction
  def backtrack(dom: list[list[set[str]]]) -> list[list[str]] | None:
    if not propagate(dom, grid, rows, cols):
      return None
    if not has_no_premature_loop(dom, grid, rows, cols, total_traces):
      return None

    best = None
    best_len = 10
    for r in range(rows):
      for c in range(cols):
        if grid[r][c] != "#" and 1 < len(dom[r][c]) < best_len:
          best = (r, c)
          best_len = len(dom[r][c])
          if best_len == 2:
            break
      if best_len == 2:
        break

    if best is None:
      return [
          [
              next(iter(dom[r][c])) if grid[r][c] != "#" else "#"
              for c in range(cols)
          ]
          for r in range(rows)
      ]

    r, c = best
    for choice in sorted(dom[r][c]):
      next_dom = [[set(cell) for cell in row] for row in dom]
      next_dom[r][c] = {choice}
      result = backtrack(next_dom)
      if result is not None:
        return result
    return None

  p2_grid = backtrack(domains)
  part2 = total_print_time(p2_grid)
  return part1, part2


if __name__ == "__main__":
  p1, p2 = solve("input.txt")
  print("Part 1:", p1)
  print("Part 2:", p2)