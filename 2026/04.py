#!/usr/bin/python3.12

from pyaoc import Env

e = Env(4)
e.T("""rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""", 16, None)
e.T("""rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""", None, 16)

def shortest_instructions(line):
    for size in range(1, len(line)+1):
        pat = {}
        for i, c in enumerate(line):
            idx = i % size
            if idx in pat:
                if c != '?' and pat[idx] != c:
                    # mismatch
                    break
                # match with the pattern so far
            elif c != '?':
                pat[idx] = c
        else:
            # no mismatches
            return size
        # try next size
    # unreachable; the biggest size must fit
    assert False


def part1(input):
    return sum([shortest_instructions(line) for line in input.get_valid_lines()])


e.run_tests(1, part1)
e.run_main(1, part1)


def part2(input):
    lines = input.get_valid_lines()
    one_long_barcode = ''.join(lines)
    return shortest_instructions(one_long_barcode)


e.run_tests(2, part2)
e.run_main(2, part2)
