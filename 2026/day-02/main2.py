from collections import Counter

COLOR_IDX = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
IDX_COLOR = {v: k for k, v in COLOR_IDX.items()}

with open("input.txt", "r") as f:
    program = f.read().strip()

counts = Counter(program)
curr_idx = 0
total_distance = 0
remaining = len(program)

while remaining > 0:
    for step in range(6, 0, -1):
        candidate_idx = (curr_idx + step) % 6
        candidate_char = IDX_COLOR[candidate_idx]

        if counts[candidate_char] > 0:
            n = counts[candidate_char]
            total_distance += step + 6 * (n - 1)

            counts[candidate_char] = 0
            remaining -= n
            curr_idx = candidate_idx
            break

print("Rearranged Total Distance:", total_distance)
