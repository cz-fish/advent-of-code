#!/usr/bin/python3.14

from pyaoc import Env, Grid
from collections import deque
import heapq

def eT(*a):
    pass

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

e.T("""#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################""", None, 16)


def find_things(grid, what):
    for row in range(grid.h):
        for col in range(grid.w):
            if grid.get(row, col) == what:
                yield row, col


def find_robots(grid):
    return find_things(grid, '@')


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


def min_distances_to_shelter(grid):
    min_dist = {}
    for shelter in find_things(grid, 'S'):
        q = deque([(shelter, 0)])
        while q:
            pos, dist = q.popleft()
            if pos in min_dist:
                continue
            min_dist[pos] = dist
            for npos in grid.neighbors4(pos[0], pos[1]):
                if npos in min_dist:
                    continue
                c = grid.get(npos[0], npos[1])
                assert c != 'S', f"Two shelters reachable from each other {shelter}, {npos}"
                if c != '#':
                    q.append((npos, dist+1))

    """
    for r in range(grid.h):
        for c in range(grid.w):
            v = grid.get(r, c)
            if v == '#':
                print("## ", end='')
            else:
                assert (r, c) in min_dist
                print(f"{min_dist[(r, c)]:02} ", end='')
        print("")
    print("")
    """
    return min_dist


def move_robots_simultaneously_to_shelter_astar(grid):
    robots = tuple(find_robots(grid))
    min_dist = min_distances_to_shelter(grid)
    def heuristic(robots):
        return max([min_dist[pos] for pos in robots])
    q = [(heuristic(robots), 0, robots)]
    visited = set()
    while q:
        h, steps, robots = heapq.heappop(q)
        #print(h, steps, robots)
        if robots in visited:
            continue
        visited.add(robots)
        if all([grid.get(r, c) == 'S' for r, c in robots]):
            #print(f"min steps: {steps}")
            return steps
        for dr, dc in [(1, 0), (0, 1), (0, -1), (-1, 0)]:
            v = []
            for r, c in robots:
                if grid.get(r + dr, c + dc) == '#':
                    v.append((r, c))
                else:
                    v.append((r + dr, c + dc))
            w = tuple(v)
            if w not in visited:
                heapq.heappush(q, (heuristic(w) + steps, steps + 1, w))
    assert False, "not found"


def part2(input):
    total = 1
    groups = input.get_groups()
    for group in groups:
        grid = Grid(group)
        total *= move_robots_simultaneously_to_shelter_astar(grid)
    return total


e.run_tests(2, part2)
e.run_main(2, part2)
