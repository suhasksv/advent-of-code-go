from collections import deque
import heapq
import re

PORTS = ("U", "D", "L", "R")
N = 19
OPENINGS = {
    "U": (0, 9),
    "D": (N - 1, 9),
    "L": (9, 0),
    "R": (9, N - 1),
}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}
DELTA = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def parse_input(text: str):
    rooms = {}
    blocks = re.split(r'\n(?=Room\s+")', text.strip())
    for block in blocks:
        lines = [line.rstrip("\r") for line in block.splitlines() if line.strip()]
        header = lines[0]
        m = re.match(r'^Room\s+"(.)":$', header)
        if not m:
            continue
        name = m.group(1)
        body = lines[1:]
        rec_grid = body[:N]
        mundane_grid = body[N : 2 * N]
        assert len(rec_grid) == N and len(mundane_grid) == N
        rooms[name] = (rec_grid, mundane_grid)
    return rooms


def mundane_port_dists(grid):
    dists = {p: {} for p in PORTS}
    for src_p in PORTS:
        sr, sc = OPENINGS[src_p]
        if grid[sr][sc] != ".":
            continue
        seen = {(sr, sc): 0}
        q = deque([(sr, sc, 0)])
        while q:
            r, c, d = q.popleft()
            for dr, dc in DELTA.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < N and 0 <= nc < N and grid[nr][nc] == "." and (nr, nc) not in seen:
                    seen[(nr, nc)] = d + 1
                    q.append((nr, nc, d + 1))
        for dst_p in PORTS:
            dr, dc = OPENINGS[dst_p]
            if (dr, dc) in seen:
                dists[src_p][dst_p] = seen[(dr, dc)]
    return dists


def contract_room(rec_grid, sub_dists):
    out = {p: {} for p in PORTS}

    for start_p in PORTS:
        pq = []
        best = {}

        for i in range(N):
            if start_p == "U":
                r, c = 0, i
            elif start_p == "D":
                r, c = N - 1, i
            elif start_p == "L":
                r, c = i, 0
            else:  # "R"
                r, c = i, N - 1

            state = (r, c, start_p)
            best[state] = 0
            heapq.heappush(pq, (0, state))

        while pq:
            cost, (r, c, p) = heapq.heappop(pq)
            if cost != best.get((r, c, p)):
                continue

            room_here = rec_grid[r][c]
            here_map = sub_dists[room_here].get(p, {})

            for np, move_cost in here_map.items():
                ncost = cost + move_cost
                nstate = (r, c, np)
                if ncost < best.get(nstate, float("inf")):
                    best[nstate] = ncost
                    heapq.heappush(pq, (ncost, nstate))

            dr, dc = DELTA[p]
            nr, nc = r + dr, c + dc
            if 0 <= nr < N and 0 <= nc < N:
                nstate = (nr, nc, OPPOSITE[p])
                ncost = cost + 1
                if ncost < best.get(nstate, float("inf")):
                    best[nstate] = ncost
                    heapq.heappush(pq, (ncost, nstate))

        for end_p in PORTS:
            candidates = []
            for i in range(N):
                if end_p == "U":
                    st = (0, i, "U")
                elif end_p == "D":
                    st = (N - 1, i, "D")
                elif end_p == "L":
                    st = (i, 0, "L")
                else:  # "R"
                    st = (i, N - 1, "R")
                if st in best:
                    candidates.append(best[st])
            if candidates:
                out[start_p][end_p] = min(candidates)

    return out


def solve(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    current = {name: mundane_port_dists(grid) for name, (_, grid) in rooms.items()}

    for _ in range(expansions + 1):
        current = {
            name: contract_room(rec_grid, current)
            for name, (rec_grid, _) in rooms.items()
        }

    return current["T"]["L"]["R"]


if __name__ == "__main__":
    with open("input.txt", "r", encoding="utf-8") as f:
        print(solve(f.read(), expansions=8))
