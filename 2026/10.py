#!/usr/bin/python3.14

from pyaoc import Env, Grid
from collections import deque

e = Env(10)
e.T("""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""", 48384, 21*16*34)


def find_robots(grid):
    for row in range(grid.h):
        for col in range(grid.w):
            if grid.get(row, col) == '@':
                yield row, col


def count_steps(grid, robot):
    q = deque([(0, robot[0], robot[1])])
    visited = set()
    while q:
        steps, row, col = q.popleft()
        if (row, col) in visited:
            continue
        visited.add((row, col))
        if grid.get(row, col) == 'S':
            return steps
        for rr, cc in grid.neighbors4(row, col):
            if (rr, cc) in visited:
                continue
            if grid.get(rr, cc) == '#':
                continue
            q.append((steps + 1, rr, cc))
    assert False, f"Shelter not found for robot starting at {robot}"


def move_robots_to_shelter(grid):
    total = 0
    for robot in find_robots(grid):
        total += count_steps(grid, robot)
    return total


def part1(input):
    total = 1
    groups = input.get_groups()
    for group in groups:
        grid = Grid(group)
        total *= move_robots_to_shelter(grid)
    return total


e.run_tests(1, part1)
e.run_main(1, part1)


def move_robots_simultaneously_to_shelter(grid):
    # TODO: needs A*
    robots = tuple(find_robots(grid))
    visited = set()
    q = deque([(0, robots)])
    while q:
        steps, state = q.popleft()
        if state in visited:
            continue
        visited.add(state)
        if all([grid.get(r, c) == 'S' for r, c in state]):
            return steps
        for dr, dc in [(1, 0), (0, 1), (0, -1), (-1, 0)]:
            v = []
            for r, c in state:
                if grid.get(r + dr, c + dc) == '#':
                    v.append((r, c))
                else:
                    v.append((r + dr, c + dc))
            w = tuple(v)
            if w not in visited:
                q.append((steps + 1, w))
    assert False, "Not found"


def part2(input):
    total = 1
    groups = input.get_groups()
    for group in groups:
        grid = Grid(group)
        total *= move_robots_simultaneously_to_shelter(grid)
    return total


e.run_tests(2, part2)
e.run_main(2, part2)
