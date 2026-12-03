#!/usr/bin/python3.12

from pyaoc import Env, Grid

e = Env(3)
e.T("""#...#
.....
.....
.....
#...#""", 1, 1)
e.T(""".#..#
.....
.....
.#..#
.....""", 1, 1)
e.T(""".....
.....
.##..
.##..
.....""", 1, 1)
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
#.#.#""", 5, 6)
e.T("""#####
#####
#####
#####
#####""", 30, None)
e.T(""".#...
....#
.....
#....
...#.""", 0, 1)
e.T("""..#..
.....
#...#
.....
..#..""", 0, 1)
e.T("""....#..
.......
#......
.......
......#
.......
..#....""", 0, 1)
e.T("""..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""", 0, 6)
e.T("""#.###
.##.#
##.##
.#.#.
.##.#""", None, 5)
e.T("""#######
#######
#######
#######
#######
#######
#######""", None, 196)


def is_tree(gr, row, col):
    return gr.get(row, col) == '#'

def part1(input):
    gr = Grid(input.get_valid_lines())
    squares = 0
    for row in range(gr.h - 1):
        trees = [i for i in range(gr.w) if is_tree(gr, row, i)]
        for i, left in enumerate(trees[:-1]):
            for right in trees[i+1:]:
                size = right - left
                bottom = row + size
                if bottom >= gr.h:
                    continue
                if is_tree(gr, bottom, left) and is_tree(gr, bottom, right):
                    squares += 1
    return squares


e.run_tests(1, part1)
e.run_main(1, part1)


def is_square(gr, first_row, first_col, second_row, second_col):
    d1 = second_row - first_row
    d2 = second_col - first_col
    third_row = second_row + d2
    third_col = second_col - d1
    if not gr.is_in(third_row, third_col) or not is_tree(gr, third_row, third_col):
        return False
    fourth_row = first_row + d2
    fourth_col = first_col - d1
    if not gr.is_in(fourth_row, fourth_col) or not is_tree(gr, fourth_row, fourth_col):
        return False
    return True


def part2(input):
    gr = Grid(input.get_valid_lines())
    """
    trees = set()
    for row in range(gr.h):
        for col in range(gr.w):
            if gr.get(row, col) == '#':
                trees.add((row, col))
    """

    # pick first
    #  let this be the point on the topmost row of the square
    #  and leftmost if there are two points on this row
    squares = 0
    for first_row in range(gr.h - 1):
        for first_col in range(gr.w - 1):
            if not is_tree(gr, first_row, first_col):
                continue
            # pick second
            #  has to be in the bottom right quadrant from first
            for second_row in range(first_row, gr.h - 1):
                for second_col in range(first_col + 1, gr.w):
                    if not is_tree(gr, second_row, second_col):
                        continue
                    if is_square(gr, first_row, first_col, second_row, second_col):
                        squares += 1
    return squares


e.run_tests(2, part2)
e.run_main(2, part2)
