#!/usr/bin/python3.12

from pyaoc import Env
from collections import defaultdict
import math

e = Env(6, param={1: (47, 30), 2: (29, 59), 3: (56, 35), "tgt": 2026})
e.T("""7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""", 6, "12,22", param={"tgt": 7, 1: (11, 20), 2: (10, 22), 3: (12, 20)})


def parse_lights(input):
    lines = input.get_valid_lines()
    lights = defaultdict(set)
    for ln in lines:
        left, right = ln.split("-")
        light = int(left)
        conns = [int(x) for x in right.split(",")]
        for con in conns:
            lights[light].add(con)
            lights[con].add(light)
    return lights


def print_dot_file(lights):
    # dot -Tpng -Kneato -O 6.dot
    with open("6.dot", "wt") as f:
        print("graph {", file=f)
        for k,v in lights.items():
            for x in v:
                if k < x:
                    print(f"  {k} -- {x}", file=f)
        print("}", file=f)


def find_edge_sequence(lights):
    # Nodes with degree 2 are corners
    corners = [n for n, d in lights.items() if len(d) == 2]
    assert len(corners) == 4
    # Pick a corner
    start = corners[0]
    cur = list(lights[start])[0]
    edge = [start]
    while cur != start:
        edge.append(cur)
        # Pick next neighbour that is an edge or a corner.
        # There should be exactly one option (not counting
        # going back).
        for step in lights[cur]:
            d = len(lights[step])
            if d != 2 and d != 3:
                continue
            if step == edge[-2]:
                continue
            cur = step
            break
        else:
            assert False, f"Nowhere to continue from {cur}. Edge: {edge}"
    return edge


def build_grid(lights):
    n_lights = len(lights)
    side = int(math.sqrt(n_lights))
    assert side * side == n_lights, "Not a square"
    # Make edge
    edge_sequence = find_edge_sequence(lights)
    #print(edge_sequence)
    assert len(edge_sequence) == 4 * side - 4
    grid = [[0] * side for _ in range(side)]
    for i in range(side):
        grid[0][i] = edge_sequence[i]
    for i in range(1, side):
        grid[i][side - 1] = edge_sequence[side - 1 + i]
    for i in range(1, side):
        grid[side - 1][side - 1 - i] = edge_sequence[2 * side - 2 + i]
    for i in range(1, side - 1):
        grid[side - i - 1][0] = edge_sequence[3 * side - 3 + i]
    placed = set(edge_sequence)

    #for r in range(side):
    #    print(grid[r])

    # Fill in the middle
    for row in range(1, side - 1):
        for col in range(1, side - 1):
            assert grid[row][col] == 0
            left = grid[row][col - 1]
            above = grid[row - 1][col]
            assert left is not None
            assert above is not None
            candidates = lights[left].intersection(lights[above]) - placed
            assert len(candidates) == 1
            val = list(candidates)[0]
            grid[row][col] = val
            placed.add(val)

    #for r in range(side):
    #    print(grid[r])
    return grid


def part1(input):
    lights = parse_lights(input)
    #print(len(lights), max(lights.keys()), min(lights.keys()))
    #print_dot_file(lights)
    grid = build_grid(lights)
    size = len(grid)
    assert size % 2 == 1
    return grid[size // 2][size // 2]


e.run_tests(1, part1)
e.run_main(1, part1)


def find_node(grid, target):
    size = len(grid)
    for row in range(size):
        for col in range(size):
            if grid[row][col] == target:
                return row, col
    assert False, f"{target} not found in grid"


def part2(input):
    lights = parse_lights(input)
    grid = build_grid(lights)
    param = e.get_param()
    pos1 = find_node(grid, 1)
    pos2 = find_node(grid, 2)
    pos3 = find_node(grid, 3)
    pos_tgt = find_node(grid, param["tgt"])
    print(f"Pos 1: ({pos1}), 2: ({pos2}), 3: ({pos3}), {param['tgt']}: ({pos_tgt}")
    # Let point 1 be the reference zero point
    zero = (param[1][0] - pos1[0], param[1][1] - pos1[1])
    print(f"Zero {zero}")
    pos2 = (pos2[0] - pos1[0], pos2[1] - pos1[1])
    pos3 = (pos3[0] - pos1[0], pos3[1] - pos1[1])
    tgt = (pos_tgt[0] - pos1[0], pos_tgt[1] - pos1[1])
    # Relative differences from 0 in the spec
    d2 = (param[2][0] - param[1][0], param[2][1] - param[1][1])
    d3 = (param[3][0] - param[1][0], param[3][1] - param[1][1])
    print(f"Relative: 2: ({pos2}), 3: ({pos3}), tgt: ({tgt})")
    print(f"Spec: 2: ({d2}), 3:({d3})")

    for mult_r, mult_c in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        npos2 = (pos2[0] * mult_r, pos2[1] * mult_c)
        npos3 = (pos3[0] * mult_r, pos3[1] * mult_c)
        if npos2 == d2 and npos3 == d3:
            break
    else:
        assert False, "cannot find orientation"
    ntgt = (tgt[0] * mult_r, tgt[1] * mult_c)
    print(f"ntgt {ntgt}")
    row = ntgt[0] + param[1][0]
    col = ntgt[1] + param[1][1]
    return f"{row},{col}"


e.run_tests(2, part2)
e.run_main(2, part2)
