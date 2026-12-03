with open("input.txt", "r") as f:
    grid = [line.strip() for line in f if line.strip()]

rows = len(grid)
cols = len(grid[0]) if rows > 0 else 0

trees = {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == '#'}
tree_list = sorted(trees)

square_count = 0

for i, (r1, c1) in enumerate(tree_list):
    for j in range(i + 1, len(tree_list)):
        r2, c2 = tree_list[j]
        dr = r2 - r1
        dc = c2 - c1

        if dr < 0 or dc <= 0:
            continue

        p3 = (r1 + dc, c1 - dr)
        p4 = (r2 + dc, c2 - dr)

        if p3 in trees and p4 in trees:
            square_count += 1

print("P2:", square_count)