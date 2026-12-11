import re

PATTERN = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)

NEG_INF = float("-inf")
POS_INF = float("inf")


def normalize_intervals(
    ivs: list[tuple[int | float, int | float]],
) -> list[tuple[int | float, int | float]]:
  ivs = [(lo, hi) for lo, hi in ivs if lo <= hi]
  if not ivs:
    return []
  ivs.sort()
  merged = [ivs[0]]
  for lo, hi in ivs[1:]:
    plo, phi = merged[-1]
    if lo <= phi + 1:
      merged[-1] = (plo, max(phi, hi))
    else:
      merged.append((lo, hi))
  return merged


def intersect_intervals(
    a: list[tuple[int | float, int | float]],
    b: list[tuple[int | float, int | float]],
) -> list[tuple[int | float, int | float]]:
  res = []
  i = j = 0
  while i < len(a) and j < len(b):
    lo = max(a[i][0], b[j][0])
    hi = min(a[i][1], b[j][1])
    if lo <= hi:
      res.append((lo, hi))
    if a[i][1] < b[j][1]:
      i += 1
    else:
      j += 1
  return res


def union_intervals(
    a: list[tuple[int | float, int | float]],
    b: list[tuple[int | float, int | float]],
) -> list[tuple[int | float, int | float]]:
  return normalize_intervals(a + b)


def preimage_fn(
    ivs: list[tuple[int | float, int | float]], kind: str, val: int
) -> list[tuple[int | float, int | float]]:
  if kind == "add":
    return [(lo - val, hi - val) for lo, hi in ivs]
  return [(val - hi, val - lo) for lo, hi in reversed(ivs)]


def solve_part2(filename: str = "input.txt", target: int = 2026) -> int:
  instrs = []
  with open(filename, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if not line:
        continue
      match = PATTERN.match(line)
      if not match:
        raise ValueError(f"Unrecognized instruction: {line}")
      add_x, sub_x, op, cond_y = match.groups()
      kind = "add" if add_x is not None else "sub"
      val = int(add_x if add_x is not None else sub_x)
      y = int(cond_y) if cond_y is not None else None
      instrs.append((kind, val, op, y))

  cur: list[tuple[int | float, int | float]] = [(target, target)]
  for kind, val, op, y in reversed(instrs):
    f_inv = preimage_fn(cur, kind, val)
    if op is None:
      cur = f_inv
    elif op == "<":
      c_true = [(NEG_INF, y - 1)]
      c_false = [(y, POS_INF)]
      cur = union_intervals(
          intersect_intervals(c_true, f_inv),
          intersect_intervals(c_false, cur),
      )
    else:  # op == ">"
      c_true = [(y + 1, POS_INF)]
      c_false = [(NEG_INF, y)]
      cur = union_intervals(
          intersect_intervals(c_true, f_inv),
          intersect_intervals(c_false, cur),
      )

  total = 0
  for lo, hi in cur:
    if lo == NEG_INF or hi == POS_INF:
      raise ValueError("Infinitely many location IDs found.")
    total += int(hi - lo + 1)

  return total


if __name__ == "__main__":
  print("Part 2:", solve_part2("input.txt"))