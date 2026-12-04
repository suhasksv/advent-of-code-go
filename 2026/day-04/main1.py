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
    barcodes = [line.strip() for line in f if line.strip()]

total_instructions = sum(min_instructions(b) for b in barcodes)
print("P1:", total_instructions)