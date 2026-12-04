def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for period in range(1, n + 1):
        valid = True
        for offset in range(period):
            seen_char = None
            for i in range(offset, n, period):
                ch = barcode[i]
                if ch != '?':
                    if seen_char is None:
                        seen_char = ch
                    elif ch != seen_char:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return period
    return n


with open("input.txt", "r") as f:
    giant_barcode = "".join(f.read().split())

print("Barcode length:", len(giant_barcode))
print("P2:", min_instructions(giant_barcode))