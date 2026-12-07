import re


def apply_button(val: int, btn: str) -> int:
    m = re.fullmatch(r"(\d+)->(\d+)", btn)
    if m:
        src, dst = m.group(1), m.group(2)
        replaced = str(val).replace(src, dst)
        return int(replaced) if replaced else 0

    if btn.startswith("*"):
        factor = int(btn[1:])
        return val * factor

    if btn.startswith("/"):
        divisor = int(btn[1:])
        return val // divisor

    if btn == "oct":
        return int(oct(val)[2:])

    if btn == "bksp":
        return val // 10

    append_val = int(btn)
    if val == 0:
        return append_val
    return int(f"{val}{append_val}")


def solve_part1(button_line: str) -> int:
    buttons = re.findall(r"\[([^\[\]]+)\]", button_line)

    reachable = {0}
    frontier = {0}

    for _ in range(3):
        next_frontier = set()
        for state in frontier:
            for btn in buttons:
                nxt = apply_button(state, btn)
                if nxt not in reachable:
                    next_frontier.add(nxt)
        reachable |= next_frontier
        frontier = next_frontier

    return sum(reachable)


with open("input.txt", "r") as f:
    raw_input = f.read().strip()

print("P1:", solve_part1(raw_input))

