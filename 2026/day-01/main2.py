from collections import Counter
import math

with open("input.txt", "r") as f:
    ids = [int(line.strip()) for line in f if line.strip()]

bottom_three = Counter(ids).most_common()[-3:]

bottom_ids = [item_id for item_id, count in bottom_three]
answer = math.prod(bottom_ids)

print("Bottom 3 (ID, count):", bottom_three)
print("Answer:", answer)

