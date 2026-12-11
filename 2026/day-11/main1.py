import re

PATTERN = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def solve_part1(filename: str = "input.txt", initial_acc: int = 2026) -> int:
  acc = initial_acc
  with open(filename, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if not line:
        continue

      match = PATTERN.match(line)
      if not match:
        raise ValueError(f"Unrecognized instruction: {line}")

      add_x, sub_x, op, cond_y = match.groups()
      if op is not None:
        y = int(cond_y)
        if op == "<" and not (acc < y):
          continue
        if op == ">" and not (acc > y):
          continue

      if add_x is not None:
        acc += int(add_x)
      else:
        acc = int(sub_x) - acc

  return acc


if __name__ == "__main__":
  print("Part 1:", solve_part1("input.txt"))