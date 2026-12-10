from ortools.sat.python import cp_model

PIPES = {
    "|": 1 | 2,
    "-": 4 | 8,
    "F": 2 | 8,
    "7": 2 | 4,
    "L": 1 | 8,
    "J": 1 | 4,
}

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def solve_part2(filename: str = "input.txt") -> int:
  with open(filename, "r", encoding="utf-8") as f:
    grid = [list(line.strip()) for line in f if line.strip()]

  rows, cols = len(grid), len(grid[0])
  nodes = {}
  rev_nodes = []
  for r in range(rows):
    for c in range(cols):
      if grid[r][c] != "#":
        nodes[(r, c)] = len(rev_nodes)
        rev_nodes.append((r, c))

  n = len(rev_nodes)
  model = cp_model.CpModel()
  h_edge = {}
  v_edge = {}
  inc = [[] for _ in range(n)]

  for r in range(rows):
    for c in range(cols):
      if (r, c) not in nodes:
        continue
      u = nodes[(r, c)]
      if (r, c + 1) in nodes:
        v = nodes[(r, c + 1)]
        e = model.NewBoolVar(f"h_{r}_{c}")
        h_edge[(r, c)] = e
        inc[u].append(e)
        inc[v].append(e)
      if (r + 1, c) in nodes:
        v = nodes[(r + 1, c)]
        e = model.NewBoolVar(f"v_{r}_{c}")
        v_edge[(r, c)] = e
        inc[u].append(e)
        inc[v].append(e)

  for r in range(rows):
    for c in range(cols):
      if (r, c) not in nodes:
        continue
      u = nodes[(r, c)]
      model.Add(sum(inc[u]) == 2)
      ch = grid[r][c]
      if ch in PIPES:
        m = PIPES[ch]
        model.Add(v_edge.get((r - 1, c), 0) == (1 if (m & 1) else 0))
        model.Add(v_edge.get((r, c), 0) == (1 if (m & 2) else 0))
        model.Add(h_edge.get((r, c - 1), 0) == (1 if (m & 4) else 0))
        model.Add(h_edge.get((r, c), 0) == (1 if (m & 8) else 0))

  solver = cp_model.CpSolver()
  while True:
    status = solver.Solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
      raise ValueError("No valid single loop found.")

    adj = [[] for _ in range(n)]
    for (r, c), e in h_edge.items():
      if solver.Value(e):
        u, v = nodes[(r, c)], nodes[(r, c + 1)]
        adj[u].append(v)
        adj[v].append(u)
    for (r, c), e in v_edge.items():
      if solver.Value(e):
        u, v = nodes[(r, c)], nodes[(r + 1, c)]
        adj[u].append(v)
        adj[v].append(u)

    visited = [False] * n
    comps = []
    for i in range(n):
      if not visited[i]:
        comp = []
        stack = [i]
        visited[i] = True
        while stack:
          curr = stack.pop()
          comp.append(curr)
          for nxt in adj[curr]:
            if not visited[nxt]:
              visited[nxt] = True
              stack.append(nxt)
        comps.append(comp)

    if len(comps) == 1:
      total = 0
      for r in range(rows):
        for c in range(cols):
          if grid[r][c] == "#":
            continue
          en = (
              1
              if ((r - 1, c) in v_edge and solver.Value(v_edge[(r - 1, c)]))
              else 0
          )
          es = 2 if ((r, c) in v_edge and solver.Value(v_edge[(r, c)])) else 0
          ew = (
              4
              if ((r, c - 1) in h_edge and solver.Value(h_edge[(r, c - 1)]))
              else 0
          )
          ee = 8 if ((r, c) in h_edge and solver.Value(h_edge[(r, c)])) else 0
          mask = en | es | ew | ee
          for p, pm in PIPES.items():
            if pm == mask:
              total += BASE_TIME[p] * (1 + r + 1000 * c)
              break
      return total

    # Subtour elimination: every disconnected subloop must have >= 2 edges leaving it
    for comp in comps:
      comp_set = set(comp)
      cut_edges = []
      for u in comp:
        r, c = rev_nodes[u]
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
          nr, nc = r + dr, c + dc
          if (nr, nc) in nodes and nodes[(nr, nc)] not in comp_set:
            if dr == -1:
              cut_edges.append(v_edge[(nr, nc)])
            elif dr == 1:
              cut_edges.append(v_edge[(r, c)])
            elif dc == -1:
              cut_edges.append(h_edge[(nr, nc)])
            elif dc == 1:
              cut_edges.append(h_edge[(r, c)])
      model.Add(sum(cut_edges) >= 2)


if __name__ == "__main__":
  print("Part 2:", solve_part2("input.txt"))