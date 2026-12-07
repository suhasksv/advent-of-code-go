import re


def solve(filename="input.txt"):
  rules = {}

  with open(filename, "r") as f:
    for line in f:
      line = line.strip()
      if not line:
        continue

      if m := re.match(r"^([A-Z]+) is at (-?\d+),(-?\d+)$", line):
        name, x, y = m.groups()
        rules[name] = ("at", int(x), int(y))

      elif m := re.match(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$", line):
        name, dx, dy, ref = m.groups()
        rules[name] = ("from", int(dx), int(dy), ref)

      elif m := re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line):
        name, ref1, ref2 = m.groups()
        rules[name] = ("between", ref1, ref2)

  memo = {}

  def get_coords(name):
    if name in memo:
      return memo[name]

    rule = rules[name]
    kind = rule[0]

    if kind == "at":
      res = (rule[1], rule[2])
    elif kind == "from":
      _, dx, dy, ref = rule
      rx, ry = get_coords(ref)
      res = (rx + dx, ry + dy)
    elif kind == "between":
      _, ref1, ref2 = rule
      x1, y1 = get_coords(ref1)
      x2, y2 = get_coords(ref2)
      res = ((x1 + x2) // 2, (y1 + y2) // 2)

    memo[name] = res
    return res

  shovel_x, shovel_y = get_coords("SHOVEL")
  print(f"{shovel_x},{shovel_y}")


if __name__ == "__main__":
  solve("input.txt")
