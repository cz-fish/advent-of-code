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

def batch_number(L, pos):
    # len(seed) + (1 + X) * X / 2 = pos      |*2
    # 2 * len(seed) + (1 + X) * X = 2 * pos  |- 2*pos
    # X^2 + X + 2 * len(seed) - 2 * pos = 0
    # x1,2 = (-b +- sqrt(b^2 - 4ac)) / 2a
    #   a = 1
    #   b = 1
    #   c = 2*len(seed) - 2*pos
    # -1 +- sqrt(1-4*(2*len(seed)-2*pos)) / 2

    C = 2 * L - 2 * pos
    D = 1 - 4 * C
    d = math.sqrt(D)
    x1 = (-1 + d) / 2
    x2 = (-1 - d) / 2
    if x1 >= 0:
        return int(x1)
    else:
        assert x2 >= 0
        return int(x2)


def batch_start(L, n):
    return L + (n + 1) * n // 2


def pos_in_batch(L, n, pos):
    start = batch_start(L, n)
    return pos - start


def prev_pos(L, pos):
    n = batch_number(L, pos)

    # x-th batch
    #  - starts at position L + (X+1)*X/2
    #  - is X+1 characters long
    #  - taken from position X, reverted
        
    offset_in_batch = pos_in_batch(L, n, pos)
    batch_size = n + 1
    assert offset_in_batch < batch_size
    # n-th batch source starts at position n
    return n + (batch_size - offset_in_batch - 1)


class PwdGen:
    def __init__(self, seed):
        self._seed = seed
        self._len = len(self._seed)

    def char_at(self, pos):
        #print(pos, end='')
        if pos < self._len:
            #print('')
            return self._seed[pos]
        n_pos = prev_pos(self._len, pos)
        #print(" -> ", end='')
        return self.char_at(n_pos)

"""
Password starting at 60th letter, 8 letters long:
          1         2         3         4         5         6         7
01234567890123456789012345678901234567890123456789012345678901234567890123456789
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc
                                                           ^^^^^^^^
abcde
     a x=0
      cb x=1
        edc x=2
           caed x=3
               ebcae x=4
                    cdebca x=5
                          accdebc x=6
                                 deaccdeb x=7
                                         bedeaccde x=8
                                                  acbedeaccd x=9
                                                            ceacbedeacc x=10
"""

def get_password(seed, start, length):
    gen = PwdGen(seed)
    pwd = [gen.char_at(start + i - 1) for i in range(length)]
    return ''.join(pwd)


def part2(input):
    seed, start, length = parse_input(input)
    p1check = get_password(seed, start, length)
    print(f"Part 1 check: {p1check}")
    p2 = get_password(seed, start+ADD, length)
    return p2


e.run_tests(2, part2)
e.run_main(2, part2)


def test_batch_number():
    """
     : abcde
    0: abcdeA
    1: abcdeaCB
    2: abcdeacbEDC
    3: abcdeacbedcCAED
    
       012345678901234
    """
    L = 5
    assert batch_number(5, 5) == 0
    assert batch_number(5, 6) == 1
    assert batch_number(5, 7) == 1
    assert batch_number(5, 8) == 2
    assert batch_number(5, 9) == 2
    assert batch_number(5, 10) == 2
    assert batch_number(5, 11) == 3
    assert batch_number(5, 12) == 3
    assert batch_number(5, 13) == 3
    assert batch_number(5, 14) == 3

def test_batch_start():
    L = 5
    assert batch_start(L, 0) == 5
    assert batch_start(L, 1) == 6
    assert batch_start(L, 2) == 8
    assert batch_start(L, 3) == 11

def test_pos_in_batch():
    L = 5
    assert pos_in_batch(L, 0, 5) == 0
    assert pos_in_batch(L, 1, 6) == 0
    assert pos_in_batch(L, 1, 7) == 1
    assert pos_in_batch(L, 2, 8) == 0
    assert pos_in_batch(L, 2, 9) == 1
    assert pos_in_batch(L, 2, 10) == 2
    assert pos_in_batch(L, 3, 11) == 0
    assert pos_in_batch(L, 3, 12) == 1
    assert pos_in_batch(L, 3, 13) == 2
    assert pos_in_batch(L, 3, 14) == 3

def test_prev_pos():
    L = 5
    assert prev_pos(L, 5) == 0
    assert prev_pos(L, 6) == 2
    assert prev_pos(L, 7) == 1
    assert prev_pos(L, 8) == 4
    assert prev_pos(L, 9) == 3
    assert prev_pos(L, 10) == 2
