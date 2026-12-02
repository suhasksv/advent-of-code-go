COLOR_IDX = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}

with open("input.txt", "r") as f:
    program = f.read().strip()

curr_idx = 0
total_distance = 0

for char in program:
    target_idx = COLOR_IDX[char]
    step = (target_idx - curr_idx) % 6
    if step == 0:
        step = 6
    total_distance += step
    curr_idx = target_idx

print("Total Distance:", total_distance)