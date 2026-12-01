#!/usr/bin/python3.12

from pyaoc import Env
from collections import Counter

e = Env(1)
e.T("""57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76""", 186276, 193050)


def part1(input):
    ids = input.get_all_ints()
    counts = Counter(ids)
    crates = list(sorted(counts.items(), reverse=True, key=lambda x: x[1]))
    assert len(crates) >= 3
    return crates[0][0] * crates[1][0] * crates[2][0]


e.run_tests(1, part1)
e.run_main(1, part1)


def part2(input):
    ids = input.get_all_ints()
    counts = Counter(ids)
    crates = list(sorted(counts.items(), reverse=False, key=lambda x: x[1]))
    assert len(crates) >= 3
    return crates[0][0] * crates[1][0] * crates[2][0]


e.run_tests(2, part2)
e.run_main(2, part2)
