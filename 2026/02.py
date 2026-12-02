#!/usr/bin/python3.12

from pyaoc import Env

e = Env(2)
e.T("obbvb", 16, None)
e.T("roygbv", 11, None)
e.T("vbgyor", 30, None)
e.T("vvvvvv", 35, None)
e.T("rybryb", None, 32)
e.T("vrvbvg", None, 33)
e.T("groovyyoyo", None, 55)
e.T("roygbvroygbvroygbv", None, 103)

order = "roygbv"
order2 = "rvbgyo"

def walk(instr):
    dist = 0
    pos = 0
    for c in instr:
        next_pos = order.index(c)
        assert 0 <= next_pos < 6
        if pos == next_pos:
            dist += 6
        else:
            dist += (next_pos - pos + 6) % 6
            pos = next_pos
    return dist


def part1(input):
    instr = input.get_valid_lines()
    assert len(instr) == 1
    return walk(instr[0])


e.run_tests(1, part1)
e.run_main(1, part1)


def part2(input):
    instr = input.get_valid_lines()
    assert len(instr) == 1
    long_program = sorted(instr[0], key=lambda x: order2.index(x))
    return walk(long_program)


e.run_tests(2, part2)
e.run_main(2, part2)
