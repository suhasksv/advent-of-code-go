from fractions import Fraction
from pathlib import Path


def solve():
    text = Path("input.txt").read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    names = set()
    for line in lines:
        words = line.split()
        if 'is at' in line:
            names.add(words[0])
        elif 'from' in line:
            names.add(words[0])
            names.add(words[-1])
        elif 'between' in line:
            names.add(words[0])
            names.add(words[3])
            names.add(words[-1])

    names = sorted(list(names))
    name_to_idx = {name: i for i, name in enumerate(names)}
    N = len(names)

    A_x = []
    A_y = []

    for line in lines:
        words = line.split()
        row_dict = {}
        if 'is at' in line:
            name = words[0]
            x, y = map(int, words[-1].split(','))
            row_dict[name_to_idx[name]] = Fraction(1)
            A_x.append((row_dict.copy(), Fraction(x)))
            A_y.append((row_dict.copy(), Fraction(y)))

        elif 'from' in line:
            name1 = words[0]
            name2 = words[-1]
            dx, dy = map(int, words[2].split(','))
            row_dict[name_to_idx[name1]] = Fraction(1)
            row_dict[name_to_idx[name2]] = Fraction(-1)
            A_x.append((row_dict.copy(), Fraction(dx)))
            A_y.append((row_dict.copy(), Fraction(dy)))

        elif 'between' in line:
            name1 = words[0]
            name2 = words[3]
            name3 = words[-1]
            row_dict[name_to_idx[name1]] = Fraction(2)

            row_dict[name_to_idx[name2]] = row_dict.get(name_to_idx[name2], Fraction(0)) - Fraction(1)
            row_dict[name_to_idx[name3]] = row_dict.get(name_to_idx[name3], Fraction(0)) - Fraction(1)

            A_x.append((row_dict.copy(), Fraction(0)))
            A_y.append((row_dict.copy(), Fraction(0)))

    def solve_gauss(augmented_matrix):
        rows = []
        for coeffs, const in augmented_matrix:
            c = {k: v for k, v in coeffs.items() if v != 0}
            if c or const != 0:
                rows.append((c, const))

        pivots = {}

        for row_idx, (coeffs, const) in enumerate(rows):
            while True:
                if not coeffs:
                    break

                pivot_col = min(coeffs.keys())

                if pivot_col in pivots:
                    pivot_row_coeffs, pivot_row_const = rows[pivots[pivot_col]]
                    factor = coeffs[pivot_col]

                    for k, v in pivot_row_coeffs.items():
                        coeffs[k] = coeffs.get(k, Fraction(0)) - factor * v
                        if coeffs[k] == 0:
                            del coeffs[k]
                    const -= factor * pivot_row_const
                else:
                    val = coeffs[pivot_col]
                    for k in coeffs:
                        coeffs[k] /= val
                    const /= val
                    pivots[pivot_col] = row_idx
                    rows[row_idx] = (coeffs, const)
                    break

        solution = {}
        for col in sorted(pivots.keys(), reverse=True):
            row_idx = pivots[col]
            coeffs, const = rows[row_idx]
            val = const
            for k, v in coeffs.items():
                if k != col:
                    val -= v * solution.get(k, Fraction(0))
            solution[col] = val

        return solution

    sol_x = solve_gauss(A_x)
    sol_y = solve_gauss(A_y)

    idx_s = name_to_idx['SHOVEL']
    idx_X = name_to_idx['X']

    print(f"Part 1 (SHOVEL): {int(sol_x.get(idx_s))},{int(sol_y.get(idx_s))}")
    print(f"Part 2 (X):      {int(sol_x.get(idx_X))},{int(sol_y.get(idx_X))}")


if __name__ == "__main__":
    solve()