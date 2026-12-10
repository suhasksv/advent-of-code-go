# import re
# from fractions import Fraction

# rules = {}

# with open("input.txt", encoding="utf-8") as file:
#     for raw_line in file:
#         line = raw_line.strip()
#         if not line:
#             continue

#         # Example: A is at 10606,13707
#         if match := re.fullmatch(
#             r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)", line
#         ):
#             name, x, y = match.groups()
#             rules[name] = ("at", int(x), int(y))

#         # Example: B is +17,-161 from A
#         elif match := re.fullmatch(
#             r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line
#         ):
#             name, dx, dy, source = match.groups()
#             rules[name] = ("offset", int(dx), int(dy), source)

#         # Example: SHOVEL is between F and C
#         elif match := re.fullmatch(
#             r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line
#         ):
#             name, first, second = match.groups()
#             rules[name] = ("between", first, second)

#         else:
#             raise ValueError(f"Could not parse instruction: {line}")


# cache = {}
# resolving = set()


# def locate(name):
#     """Return the exact (x, y) coordinates of name."""
#     if name in cache:
#         return cache[name]

#     if name not in rules:
#         raise ValueError(f"No instruction found for location {name}")

#     if name in resolving:
#         raise ValueError(f"Circular dependency involving {name}")

#     resolving.add(name)
#     rule = rules[name]

#     if rule[0] == "at":
#         _, x, y = rule
#         result = (Fraction(x), Fraction(y))

#     elif rule[0] == "offset":
#         _, dx, dy, source = rule
#         x, y = locate(source)
#         result = (x + dx, y + dy)

#     else:  # between
#         _, first, second = rule
#         x1, y1 = locate(first)
#         x2, y2 = locate(second)
#         result = ((x1 + x2) / 2, (y1 + y2) / 2)

#     resolving.remove(name)
#     cache[name] = result
#     return result


# x, y = locate("SHOVEL")
# print(f"{x},{y}")

import re
from collections import defaultdict
from fractions import Fraction

TARGET = "X"
ZERO = Fraction(0)
ONE = Fraction(1)
HALF = Fraction(1, 2)

equations = []


def add_equation(terms, rhs=(0, 0)):
    """Add sum(coefficient * location) = rhs."""
    coefficients = {}

    for name, coefficient in terms:
        coefficient = Fraction(coefficient)
        coefficients[name] = coefficients.get(name, ZERO) + coefficient

    # Remove zero coefficients.
    coefficients = {
        name: coefficient
        for name, coefficient in coefficients.items()
        if coefficient
    }

    equations.append(
        (coefficients, (Fraction(rhs[0]), Fraction(rhs[1])))
    )

with open("input.txt", encoding="utf-8") as file:
    for raw_line in file:
        line = raw_line.strip()
        if not line:
            continue

        if match := re.fullmatch(
            r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)", line
        ):
            name, x, y = match.groups()
            add_equation([(name, ONE)], (int(x), int(y)))

        elif match := re.fullmatch(
            r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)",
            line,
        ):
            name, dx, dy, source = match.groups()

            # name - source = offset
            add_equation(
                [(name, ONE), (source, -ONE)],
                (int(dx), int(dy)),
            )

        elif match := re.fullmatch(
            r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line
        ):
            name, first, second = match.groups()

            # name - first/2 - second/2 = 0
            add_equation(
                [
                    (name, ONE),
                    (first, -HALF),
                    (second, -HALF),
                ]
            )

        else:
            raise ValueError(f"Could not parse: {line}")


# Keep only the connected component that can affect TARGET.
# Unrelated instructions do not need to be solved.
uses = defaultdict(list)

for index, (coefficients, _) in enumerate(equations):
    for name in coefficients:
        uses[name].append(index)

if TARGET not in uses:
    raise ValueError(f"{TARGET} does not occur in any instruction")

needed_equations = set()
visited_names = {TARGET}
stack = [TARGET]

while stack:
    name = stack.pop()

    for index in uses[name]:
        if index in needed_equations:
            continue

        needed_equations.add(index)
        coefficients, _ = equations[index]

        for other_name in coefficients:
            if other_name not in visited_names:
                visited_names.add(other_name)
                stack.append(other_name)


# Sparse Gauss-Jordan elimination.
#
# pivots[p] = (terms, rhs) represents:
#
#     p + sum(terms[name] * name) = rhs
#
# Both coordinates are stored in rhs and solved simultaneously.
pivots = {}

relevant = [equations[index] for index in needed_equations]

# Processing direct coordinates first generally reduces the amount of work.
relevant.sort(key=lambda equation: len(equation[0]))

for original_coefficients, original_rhs in relevant:
    coefficients = original_coefficients.copy()
    rhs = original_rhs

    # Eliminate variables that already have pivot rows.
    while True:
        pivot = next(
            (name for name in coefficients if name in pivots),
            None,
        )

        if pivot is None:
            break

        factor = coefficients.pop(pivot)
        pivot_terms, pivot_rhs = pivots[pivot]

        # Current row -= factor * pivot row.
        rhs = (
            rhs[0] - factor * pivot_rhs[0],
            rhs[1] - factor * pivot_rhs[1],
        )

        for name, coefficient in pivot_terms.items():
            value = (
                coefficients.get(name, ZERO) - factor * coefficient
            )

            if value:
                coefficients[name] = value
            else:
                coefficients.pop(name, None)

    if not coefficients:
        if rhs != (ZERO, ZERO):
            raise ValueError("The location instructions are contradictory")
        continue  # Redundant equation.

    # Select a pivot and normalize its coefficient to 1.
    pivot = next(iter(coefficients))
    factor = coefficients.pop(pivot)

    normalized = {}
    for name, coefficient in coefficients.items():
        coefficient /= factor
        if coefficient:
            normalized[name] = coefficient

    coefficients = normalized
    rhs = (rhs[0] / factor, rhs[1] / factor)

    # Eliminate the new pivot from all existing rows.
    for old_pivot in list(pivots):
        old_terms, old_rhs = pivots[old_pivot]

        if pivot not in old_terms:
            continue

        old_factor = old_terms.pop(pivot)
        old_rhs = (
            old_rhs[0] - old_factor * rhs[0],
            old_rhs[1] - old_factor * rhs[1],
        )

        for name, coefficient in coefficients.items():
            value = (
                old_terms.get(name, ZERO) - old_factor * coefficient
            )

            if value:
                old_terms[name] = value
            else:
                old_terms.pop(name, None)

        pivots[old_pivot] = (old_terms, old_rhs)

    pivots[pivot] = (coefficients, rhs)


if TARGET not in pivots:
    raise RuntimeError(f"{TARGET} is not uniquely determined")

remaining_terms, (x, y) = pivots[TARGET]

if remaining_terms:
    raise RuntimeError(f"{TARGET} is not uniquely determined")

# Fraction prints integral values without a denominator.
print(f"{x},{y}")