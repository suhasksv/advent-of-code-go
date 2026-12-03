with open("input.txt") as f:
    grid = [line.strip() for line in f if line.strip()]

rows =  len(grid)
cols = len(grid[0]) if rows > 0 else 0
max_side = min(rows, cols)

square_count = 0

for r in range(rows):
    for c in range(cols):
        if grid[r][c] != '#':
            continue
        for d in range(1, min(rows - r, cols - c)):
            if (
                grid[r][c + d] == '#'
                and grid[r + d][c] == '#'
                and grid[r + d][c + d] == '#'
            ):
                square_count += 1

print("P1:", square_count)