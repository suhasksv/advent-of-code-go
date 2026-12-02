from collections import Counter
import math

with open("input.txt", "r") as f:
    ids = [int(line.strip()) for line in f if line.strip()]

top_three = Counter(ids).most_common(3)

top_ids = [item_id for item_id, count in top_three]
answer = math.prod(top_ids)

print("Top 3 (ID, count):", top_three)
print("Answer:", answer)

