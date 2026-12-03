#!/usr/bin/python3.12

from pyaoc import Env, Grid

e = Env(3)
e.T("""#...#
.....
.....
.....
#...#""", 1, None)
e.T(""".#..#
.....
.....
.#..#
.....""", 1, None)
e.T(""".....
.....
.##..
.##..
.....""", 1, None)
e.T("""#.###
.##.#
##.##
.#.#.
.##.#""", 1, None)
e.T("""#..#
.##.
.##.
#..#""", 2, None)
e.T("""#...#
.....
..#.#
.....
#.#.#""", 2, None)
e.T("""#...#..
.......
..#...#
.......
#...#..
.......
..#...#""", 2, None)
e.T(""".##..
.##.#
.....
#.##.
..##.""", 2, None)
e.T("""#.#.#
.....
#.#.#
.....
#.#.#""", 5, None)
e.T("""#####
#####
#####
#####
#####""", 30, None)


def part1(input):
    gr = Grid(input.get_valid_lines())
    squares = 0
    for row in range(gr.h - 1):
        trees = [i for i in range(gr.w) if gr.get(row, i) == '#']
        for i, left in enumerate(trees[:-1]):
            for right in trees[i+1:]:
                size = right - left
                bottom = row + size
                if bottom >= gr.h:
                    continue
                if gr.get(bottom, left) == '#' and gr.get(bottom, right) == '#':
                    squares += 1
    return squares


e.run_tests(1, part1)
e.run_main(1, part1)


def part2(input):
    pass


# e.run_tests(2, part2)
# e.run_main(2, part2)
