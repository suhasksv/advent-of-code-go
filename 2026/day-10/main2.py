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


def solve_broadcast_region(grid: list[str]) -> int:
  rows, cols = len(grid), len(grid[0])
  robots = []
  shelters = []

  for r, row in enumerate(grid):
    for c, ch in enumerate(row):
      if ch == "@":
        robots.append((r, c))
      elif ch == "S":
        shelters.append((r, c))

  cell_id = {}
  id_cell = []
  for r in range(rows):
    for c in range(cols):
      if grid[r][c] != "#":
        cell_id[(r, c)] = len(id_cell)
        id_cell.append((r, c))

  num_cells = len(id_cell)
  dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
  nxt_cell = [[0] * num_cells for _ in range(4)]
  for cid, (r, c) in enumerate(id_cell):
    for d, (dr, dc) in enumerate(dirs):
      nxt_cell[d][cid] = cell_id.get((r + dr, c + dc), cid)

  shelter_set = {cell_id[sh] for sh in shelters}
  k = len(robots)

  dist_to_shelter = [bfs_distances(grid, sh) for sh in shelters]
  min_dist = [
      min(dist_to_shelter[j].get(id_cell[cid], 10**9) for j in range(k))
      for cid in range(num_cells)
  ]

  def step(state: tuple[int, ...], d: int) -> tuple[int, ...]:
    occ = set(state)
    ordered = state if d in (0, 2) else reversed(state)
    out = []
    for cid in ordered:
      ncid = nxt_cell[d][cid]
      if ncid != cid and ncid not in occ:
        occ.remove(cid)
        occ.add(ncid)
        out.append(ncid)
      else:
        out.append(cid)
    out.sort()
    return tuple(out)

  start = tuple(sorted(cell_id[rob] for rob in robots))
  h0 = max(min_dist[cid] for cid in start)
  pq = [(h0, 0, start)]
  best_g = {start: 0}

  while pq:
    f, g, state = heapq.heappop(pq)
    if g > best_g.get(state, 10**18):
      continue
    if all(cid in shelter_set for cid in state):
      return g

    ng = g + 1
    for d in range(4):
      nstate = step(state, d)
      if ng < best_g.get(nstate, 10**18):
        best_g[nstate] = ng
        h = max(min_dist[cid] for cid in nstate)
        heapq.heappush(pq, (ng + h, ng, nstate))

  raise ValueError("No valid broadcast sequence found.")


def solve_part2(filename: str = "input.txt") -> int:
  with open(filename, "r", encoding="utf-8") as f:
    blocks = [
        block.strip().splitlines()
        for block in f.read().strip().split("\n\n")
        if block.strip()
    ]

  return math.prod(solve_broadcast_region(region) for region in blocks)


if __name__ == "__main__":
  print("Part 2:", solve_part2("input.txt"))