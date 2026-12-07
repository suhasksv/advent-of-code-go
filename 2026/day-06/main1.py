from collections import deque
import math


def find_middle_light(filename: str = "input.txt") -> int:
    adj: dict[int, set[int]] = {}

    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            left, right = line.split("-")
            u = int(left)
            adj.setdefault(u, set())
            for v_str in right.split(","):
                v = int(v_str)
                adj.setdefault(v, set())
                adj[u].add(v)
                adj[v].add(u)

    total_lights = len(adj)
    n = math.isqrt(total_lights)
    if n * n != total_lights or n % 2 == 0:
        raise ValueError(f"Expected an odd-sized square grid, got {total_lights} lights.")

    corners = [node for node, neighbors in adj.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corner lights with degree 2, found {len(corners)}.")

    def bfs_distances(start: int) -> dict[int, int]:
        dist = {start: 0}
        queue = deque([start])
        while queue:
            curr = queue.popleft()
            for nxt in adj[curr]:
                if nxt not in dist:
                    dist[nxt] = dist[curr] + 1
                    queue.append(nxt)
        return dist

    # Pick one corner and find an adjacent corner (shortest distance = n - 1 along an edge)
    dist_a = bfs_distances(corners[0])
    adjacent_corners = [c for c in corners[1:] if dist_a[c] == n - 1]
    if not adjacent_corners:
        raise ValueError("Could not find an adjacent corner at distance N - 1.")

    dist_b = bfs_distances(adjacent_corners[0])

    # For an odd N x N grid, the center is at Manhattan distance (n - 1) from every corner
    target_dist = n - 1
    candidates = [
        node
        for node in adj
        if dist_a.get(node) == target_dist and dist_b.get(node) == target_dist
    ]

    if len(candidates) != 1:
        raise ValueError(f"Expected 1 center light, found {candidates}.")

    return candidates[0]


if __name__ == "__main__":
    print(find_middle_light("input.txt"))

