#!/usr/bin/python3.14

from pyaoc import Env, Grid
from collections import deque
from enum import Enum

def e_T(*a): pass

e = Env(9)
e.T("""...#..
......
F...F.
L..7..
......
...#..""", 290521, 662985)

e.T("""F-7
|#|
L-J""", 50104, 50104)

e.T("""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""", 1853455, 2663193)


"""
| takes 2 microseconds to print.
- takes 3 microseconds to print.
F takes 5 microseconds to print.
7 takes 7 microseconds to print.
L takes 11 microseconds to print.
J takes 13 microseconds to print.
"""

BASE_COSTS = {
    '.': 0,
    '#': 0,
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

class Dir(Enum):
    UP = 0
    LEFT = 1
    RIGHT = 2
    DOWN = 3
    def __lt__(self, other):
        return self.value < other.value

CONNECTORS = {
    (Dir.UP, Dir.LEFT): 'J',
    (Dir.UP, Dir.RIGHT): 'L',
    (Dir.UP, Dir.DOWN): '|',
    (Dir.LEFT, Dir.RIGHT): '-',
    (Dir.LEFT, Dir.DOWN): '7',
    (Dir.RIGHT, Dir.DOWN): 'F',
}

def add_border(g):
    """Put # all around the grid to simplify filling"""
    rows = ['#' * (g.w + 2)]
    for row in g.grid:
        rows.append(''.join(['#'] + row + ['#']))
    rows.append('#' * (g.w + 2))
    return Grid(rows)


def remove_border(g):
    """Remove border of # for printing time calculation"""
    rows = []
    for i, row in enumerate(g.grid):
        if i == 0 or i == g.h - 1:
            continue
        rows.append(''.join(row[1:-1]))
    return Grid(rows)


def print_grid(g):
    for row in g.grid:
        print(''.join(row))
    print("")


def fill_grid(g):
    check = deque()
    for row in range(1, g.h-1):
        for col in range(1, g.w-1):
            check.append((row, col))
    while check:
        row, col = check.popleft()
        c = g.get(row, col)
        if c != '.':
            continue
        up = g.get(row-1, col)
        left = g.get(row, col-1)
        right = g.get(row, col+1)
        down = g.get(row+1, col)
        must_connect = set()
        if up in '|F7':
            must_connect.add(Dir.UP)
        if left in '-FL':
            must_connect.add(Dir.LEFT)
        if right in '-7J':
            must_connect.add(Dir.RIGHT)
        if down in '|LJ':
            must_connect.add(Dir.DOWN)
        cant_connect = set()
        if up in '#-LJ':
            cant_connect.add(Dir.UP)
        if left in '#|7J':
            cant_connect.add(Dir.LEFT)
        if right in '#|FL':
            cant_connect.add(Dir.RIGHT)
        if down in '#-F7':
            cant_connect.add(Dir.DOWN)
        """
        if up == '#':
            if left == '#':
                must_connect.add(Dir.RIGHT)
                must_connect.add(Dir.DOWN)
            if right == '#':
                must_connect.add(Dir.LEFT)
                must_connect.add(Dir.DOWN)
            if down == '#':
                must_connect.add(Dir.LEFT)
                must_connect.add(Dir.RIGHT)
        if left == '#':
            if right == '#':
                must_connect.add(Dir.UP)
                must_connect.add(Dir.DOWN)
            if down == '#':
                must_connect.add(Dir.UP)
                must_connect.add(Dir.RIGHT)
        if right == '#':
            if down == '#':
                must_connect.add(Dir.UP)
                must_connect.add(Dir.LEFT)
        """
        assert len(must_connect) <= 2, f"Unsatisfiable tile {row}, {col}, {up}, {left}, {right}, {down}"
        key = None
        if len(must_connect) == 2:
            key = (min(must_connect), max(must_connect))
        elif len(cant_connect) == 2:
            # TODO: key
            key = tuple(
                ([Dir.UP] if Dir.UP not in cant_connect else [])
                + ([Dir.LEFT] if Dir.LEFT not in cant_connect else [])
                + ([Dir.RIGHT] if Dir.RIGHT not in cant_connect else [])
                + ([Dir.DOWN] if Dir.DOWN not in cant_connect else [])
            )
        if key is not None:
            g.grid[row][col] = CONNECTORS[key]
            if up == '.':
                check.append((row-1, col))
            if left == '.':
                check.append((row, col-1))
            if right == '.':
                check.append((row, col+1))
            if down == '.':
                check.append((row+1, col))


def compute_print_time(g):
    total = 0
    for row in range(g.h):
        for col in range(g.w):
            c = g.get(row, col)
            base = BASE_COSTS[c]
            pos_factor = 1 + row + 1000 * col
            total += base * pos_factor
    return total
            

def part1(input):
    g = Grid(input.get_valid_lines())
    g = add_border(g)
    fill_grid(g)
    g = remove_border(g)
    #print_grid(g)
    return compute_print_time(g)


e.run_tests(1, part1)
e.run_main(1, part1)


def part2(input):
    pass


# e.run_tests(2, part2)
# e.run_main(2, part2)
