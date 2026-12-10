from collections import deque
import heapq
import math


def bfs_distances(
    grid: list[str], start: tuple[int, int]
) -> dict[tuple[int, int], int]:
  rows, cols = len(grid), len(grid[0])
  dist = {start: 0}
  q = deque([start])
  while q:
    r, c = q.popleft()
    d = dist[(r, c)]
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      nr, nc = r + dr, c + dc
      if (
          0 <= nr < rows
          and 0 <= nc < cols
          and grid[nr][nc] != "#"
          and (nr, nc) not in dist
      ):
        dist[(nr, nc)] = d + 1
        q.append((nr, nc))
  return dist


def bfs_path(
    grid: list[str],
    start: tuple[int, int],
    goal: tuple[int, int],
    blocked: set[tuple[int, int]],
) -> list[tuple[int, int]] | None:
  if start in blocked or goal in blocked:
    return None
  rows, cols = len(grid), len(grid[0])
  parent = {start: None}
  q = deque([start])
  while q:
    r, c = q.popleft()
    if (r, c) == goal:
      path = []
      curr = goal
      while curr is not None:
        path.append(curr)
        curr = parent[curr]
      return path[::-1]
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      nr, nc = r + dr, c + dc
      if (
          0 <= nr < rows
          and 0 <= nc < cols
          and grid[nr][nc] != "#"
          and (nr, nc) not in blocked
          and (nr, nc) not in parent
      ):
        parent[(nr, nc)] = (r, c)
        q.append((nr, nc))
  return None


def min_bipartite_cost(cost_matrix: list[list[int]]) -> tuple[int, list[int]]:
  n = len(cost_matrix)
  u = [0] * (n + 1)
  v = [0] * (n + 1)
  p = [0] * (n + 1)
  way = [0] * (n + 1)
  for i in range(1, n + 1):
    p[0] = i
    j0 = 0
    minv = [10**15] * (n + 1)
    used = [False] * (n + 1)
    while True:
      used[j0] = True
      i0 = p[j0]
      delta = 10**15
      j1 = 0
      for j in range(1, n + 1):
        if not used[j]:
          cur = cost_matrix[i0 - 1][j - 1] - u[i0] - v[j]
          if cur < minv[j]:
            minv[j] = cur
            way[j] = j0
          if minv[j] < delta:
            delta = minv[j]
            j1 = j
      for j in range(n + 1):
        if used[j]:
          u[p[j]] += delta
          v[j] -= delta
        else:
          minv[j] -= delta
      j0 = j1
      if p[j0] == 0:
        break
    while True:
      j1 = way[j0]
      p[j0] = p[j1]
      j0 = j1
      if j0 == 0:
        break
  assignment = [0] * n
  for j in range(1, n + 1):
    assignment[p[j] - 1] = j - 1
  return -v[0], assignment


def try_sequential_schedule(
    grid: list[str],
    robots: list[tuple[int, int]],
    shelters: list[tuple[int, int]],
    assignment: list[int],
    target_cost: int,
) -> bool:
  k = len(robots)
  remaining = set(range(k))
  pos = list(robots)
  total_steps = 0

  while remaining:
    progressed = False
    for i in list(remaining):
      goal = shelters[assignment[i]]
      blocked = {pos[j] for j in range(k) if j != i}
      path = bfs_path(grid, pos[i], goal, blocked)
      if path is not None:
        total_steps += len(path) - 1
        pos[i] = goal
        remaining.remove(i)
        progressed = True
    if not progressed:
      return False

  return total_steps == target_cost


def solve_region(grid: list[str]) -> int:
  rows, cols = len(grid), len(grid[0])
  robots = []
  shelters = []

  for r, row in enumerate(grid):
    for c, ch in enumerate(row):
      if ch == "@":
        robots.append((r, c))
      elif ch == "S":
        shelters.append((r, c))

  k = len(robots)
  dist_to_shelter = [bfs_distances(grid, sh) for sh in shelters]

  init_cost = [
      [dist_to_shelter[j].get(robots[i], 10**12) for j in range(k)]
      for i in range(k)
  ]
  lb, assignment = min_bipartite_cost(init_cost)

  if try_sequential_schedule(grid, robots, shelters, assignment, lb):
    return lb

  cell_id = {}
  id_cell = []
  for r in range(rows):
    for c in range(cols):
      if grid[r][c] != "#":
        cell_id[(r, c)] = len(id_cell)
        id_cell.append((r, c))

  num_cells = len(id_cell)
  adj = [[] for _ in range(num_cells)]
  for idx, (r, c) in enumerate(id_cell):
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      nxt = cell_id.get((r + dr, c + dc))
      if nxt is not None:
        adj[idx].append(nxt)

  shelter_ids = [cell_id[sh] for sh in shelters]
  shelter_mask = 0
  for sid in shelter_ids:
    shelter_mask |= 1 << sid

  dist_table = [
      [dist_to_shelter[j].get(id_cell[cid], 10**12) for j in range(k)]
      for cid in range(num_cells)
  ]

  def heuristic(state: tuple[int, ...]) -> int:
    if k <= 6:
      return min_bipartite_cost([dist_table[cid] for cid in state])[0]
    row_sum = sum(min(dist_table[cid]) for cid in state)
    col_sum = sum(
        min(dist_table[cid][j] for cid in state) for j in range(k)
    )
    return max(row_sum, col_sum)

  start_state = tuple(sorted(cell_id[rob] for rob in robots))
  pq = [(heuristic(start_state), 0, start_state)]
  best_g = {start_state: 0}

  while pq:
    f, g, state = heapq.heappop(pq)
    if g > best_g.get(state, 10**18):
      continue

    occ_mask = 0
    for cid in state:
      occ_mask |= 1 << cid
    if (occ_mask & shelter_mask) == occ_mask:
      return g

    ng = g + 1
    for idx, cid in enumerate(state):
      for nxt in adj[cid]:
        if not (occ_mask & (1 << nxt)):
          lst = list(state)
          lst[idx] = nxt
          lst.sort()
          next_state = tuple(lst)
          if ng < best_g.get(next_state, 10**18):
            best_g[next_state] = ng
            heapq.heappush(pq, (ng + heuristic(next_state), ng, next_state))

  raise ValueError("No valid path found.")


def solve(filename: str = "input.txt") -> int:
  with open(filename, "r", encoding="utf-8") as f:
    blocks = [
        block.strip().splitlines()
        for block in f.read().strip().split("\n\n")
        if block.strip()
    ]

  return math.prod(solve_region(region) for region in blocks)


if __name__ == "__main__":
  print("Part 1:", solve("input.txt"))