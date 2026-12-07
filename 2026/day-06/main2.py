from collections import defaultdict

def solve_part2(raw_input: str) -> tuple[int, int]:
    adj = defaultdict(set)
    for line in raw_input.strip().splitlines():
        if "-" not in line:
            continue
        u_str, vs_str = line.split("-")
        u = int(u_str)
        for v_str in vs_str.split(","):
            v = int(v_str)
            adj[u].add(v)
            adj[v].add(u)

    c4 = None
    for u in adj:
        for v in adj[u]:
            for w in adj[v]:
                if w != u and w not in adj[u]:
                    common = (adj[u] & adj[w]) - {v}
                    if common:
                        c4 = (u, v, w, next(iter(common)))
                        break
            if c4:
                break
        if c4:
            break

    pos = {
        c4[0]: (0, 0),
        c4[1]: (1, 0),
        c4[2]: (1, 1),
        c4[3]: (0, 1),
    }
    used = set(pos.values())

    changed = True
    while changed:
        changed = False

        for a in list(pos):
            for b in adj[a]:
                if b not in pos:
                    continue
                for c in adj[b]:
                    if c == a or c not in pos:
                        continue
                    for d in adj[a] & adj[c]:
                        if d != b and d not in pos:
                            pa, pb, pc = pos[a], pos[b], pos[c]
                            pd = (pa[0] + pc[0] - pb[0], pa[1] + pc[1] - pb[1])
                            pos[d] = pd
                            used.add(pd)
                            changed = True

        for a in list(pos):
            pa = pos[a]
            for b in adj[a]:
                if b not in pos:
                    continue
                pb = pos[b]
                dx, dy = pb[0] - pa[0], pb[1] - pa[1]
                perps = [(-dy, dx), (dy, -dx)]

                unplaced_cycles = []
                for c in adj[b]:
                    if c == a or c in pos:
                        continue
                    for d in adj[a] & adj[c]:
                        if d != b and d not in pos:
                            unplaced_cycles.append((c, d))

                free_perps = [
                    (px, py)
                    for px, py in perps
                    if (pa[0] + px, pa[1] + py) not in used
                    and (pb[0] + px, pb[1] + py) not in used
                ]

                if len(unplaced_cycles) == 1 and len(free_perps) == 1:
                    px, py = free_perps[0]
                    c, d = unplaced_cycles[0]
                    pos[c] = (pb[0] + px, pb[1] + py)
                    pos[d] = (pa[0] + px, pa[1] + py)
                    used.add(pos[c])
                    used.add(pos[d])
                    changed = True

        for r in list(set(adj) - set(pos)):
            p_nbrs = [pos[n] for n in adj[r] if n in pos]
            placed = False
            for i in range(len(p_nbrs)):
                for j in range(i + 1, len(p_nbrs)):
                    x1, y1 = p_nbrs[i]
                    x2, y2 = p_nbrs[j]
                    if (x1 == x2 or y1 == y2) and abs(x1 - x2) + abs(y1 - y2) == 2:
                        cand = ((x1 + x2) // 2, (y1 + y2) // 2)
                        pos[r] = cand
                        used.add(cand)
                        changed = True
                        placed = True
                        break
                if placed:
                    break

        for a in list(pos):
            unplaced_nbrs = [n for n in adj[a] if n not in pos]
            if len(unplaced_nbrs) == 1:
                pa = pos[a]
                free_cells = [
                    (pa[0] + dx, pa[1] + dy)
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if (pa[0] + dx, pa[1] + dy) not in used
                ]
                if len(free_cells) == 1:
                    r = unplaced_nbrs[0]
                    pos[r] = free_cells[0]
                    used.add(free_cells[0])
                    changed = True

    transforms = [
        lambda x, y: (x, y),
        lambda x, y: (-y, x),
        lambda x, y: (-x, -y),
        lambda x, y: (y, -x),
        lambda x, y: (-x, y),
        lambda x, y: (x, -y),
        lambda x, y: (y, x),
        lambda x, y: (-y, -x),
    ]

    t1, t2, t3 = (47, 30), (29, 59), (56, 35)
    for fn in transforms:
        q1, q2, q3 = fn(*pos[1]), fn(*pos[2]), fn(*pos[3])
        dx, dy = t1[0] - q1[0], t1[1] - q1[1]
        if (q2[0] + dx, q2[1] + dy) == t2 and (q3[0] + dx, q3[1] + dy) == t3:
            qx, qy = fn(*pos[2026])
            return (qx + dx, qy + dy)

    raise ValueError("No valid orientation found.")


if __name__ == "__main__":
    with open("input.txt", "r", encoding="utf-8") as f:
        data = f.read()
    x, y = solve_part2(data)
    print(f"{x},{y}")

