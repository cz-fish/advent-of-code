#!/usr/bin/python3.14

from pyaoc import Env
import math

e = Env(8)
e.T("""Seed: abcde
Password start: 60
Password length: 8""", "dceacbed", "edebcaac")


def parse_input(input):
    ln = input.get_valid_lines()
    assert len(ln) == 3
    _, seed = ln[0].split(": ")
    _, sstart = ln[1].split(": ")
    _, slength = ln[2].split(": ")
    return seed, int(sstart), int(slength)


def expand(s, size):
    N = 1
    while len(s) < size:
        s = s + s[N-1:N-1+N][::-1]
        N += 1
    return s


def part1(input):
    seed, start, length = parse_input(input)
    long = expand(seed, start+length)
    return long[start-1:start-1+length]


e.run_tests(1, part1)
e.run_main(1, part1)

ADD = 100000000000000


class PwdGen:
    def __init__(self, seed):
        self._seed = seed
        self._len = len(self._seed)

    def char_at(self, pos):
        if pos < self._len:
            return self._seed[pos]
        # len(seed) + (1 + X) * X / 2 = pos
        # X^2 + X + 2 * len(seed) - 2 * pos = 0
        # x1,2 = (-a +- sqrt(4ac)) / 2a
        # -1 +- sqrt(4*(2*len(seed)-2*pos)) / 2
        # TODO:
        #d = 2 * self._len - 2 * pos
        #x = -1 + math.sqrt(4 * d)

        # N-th block starts at: self._len + (1 + N) * N / 2
        return 'a'

def part2(input):
    seed, start, length = parse_input(input)
    gen = PwdGen(seed)
    # No "ADD", should match part 1
    pwd = []
    for i in range(length):
        pwd.append(gen.char_at(start + i - 1))
    print(''.join(pwd))
    
    pass


e.run_tests(2, part2)
e.run_main(2, part2)
