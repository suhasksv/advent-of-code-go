from collections import deque
import re

MAX_VAL = 9999


def apply_button(val: int, btn: str) -> int:
    m = re.fullmatch(r"(\d+)->(\d+)", btn)
    if m:
        src, dst = m.group(1), m.group(2)
        replaced = str(val).replace(src, dst)
        nxt = int(replaced) if replaced else 0

    elif btn.startswith("*"):
        nxt = val * int(btn[1:])

    elif btn.startswith("/"):
        nxt = val // int(btn[1:])

    elif btn == "oct":
        nxt = int(oct(val)[2:])

    elif btn == "bksp":
        nxt = val // 10

    else:
        append_val = int(btn)
        nxt = append_val if val == 0 else int(f"{val}{append_val}")

    return nxt if nxt <= MAX_VAL else val


def solve_part2(button_line: str) -> int:
    buttons = re.findall(r"\[([^\[\]]+)\]", button_line)

    visited = {0}
    queue = deque([0])

    while queue:
        state = queue.popleft()
        for btn in buttons:
            nxt = apply_button(state, btn)
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    return sum(visited)


with open("input.txt", "r") as f:
    raw_input = f.read().strip()

print("P2", solve_part2(raw_input))

