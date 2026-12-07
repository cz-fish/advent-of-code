#!/usr/bin/python3.14

from pyaoc import Env
from enum import Enum
from collections import deque, defaultdict
import re

e = Env(7)
e.T("""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""", "10185,13797", None)


class Ref(Enum):
    AT_POS = 1
    FROM = 2
    BETWEEN = 3


AtLine = re.compile(r"at (\d+),(\d+)$")
FromLine = re.compile(r"([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BetweenLine = re.compile(r"between ([A-Z]+) and ([A-Z]+)$")


def parse_input(input):
    loc = []
    for ln in input.get_valid_lines():
        key, right = ln.split(" is ", 1)
        m = AtLine.match(right)
        if m is not None:
            loc.append((key, (Ref.AT_POS, int(m.group(1)), int(m.group(2)))))
            continue
        m = FromLine.match(right)
        if m is not None:
            loc.append((key, (Ref.FROM, int(m.group(1)), int(m.group(2)), m.group(3))))
            continue
        m = BetweenLine.match(right)
        if m is not None:
            loc.append((key, (Ref.BETWEEN, m.group(1), m.group(2))))
            continue
        assert False, f"Unknown line: {ln}"
    return loc


def find_pos(loc, key, cache):
    if key in cache:
        return cache[key]
    assert key in loc, f"Key {key} missing from loc"
    ref = loc[key]
    if ref[0] == Ref.AT_POS:
        pos = (ref[1], ref[2])
    elif ref[0] == Ref.FROM:
        reference_point = find_pos(loc, ref[3], cache)
        pos = (reference_point[0] + ref[1], reference_point[1] + ref[2])
    elif ref[0] == Ref.BETWEEN:
        pointA = find_pos(loc, ref[1], cache)
        pointB = find_pos(loc, ref[2], cache)
        dx = pointA[0] + pointB[0]
        dy = pointA[1] + pointB[1]
        assert dx % 2 == 0, f"Not clear X midpoint: {ref}, {pointA}, {pointB}"
        assert dy % 2 == 0, f"Not clear Y midpoint: {ref}, {pointA}, {pointB}"
        pos = (dx // 2, dy // 2)
    else:
        assert False, f"Wrong definition: {ref}"
    cache[key] = pos
    return pos


def part1(input):
    # There are some lines with the same key, but this doesn't
    # matter for part 1
    loc = {k: v for k, v in parse_input(input)}
    cache = {}
    pos = find_pos(loc, "SHOVEL", cache)
    return f"{pos[0]},{pos[1]}"


e.run_tests(1, part1)
e.run_main(1, part1)


"""
def normalize_betweens(loc):
    new_loc = []
    for key, ref in loc:
        if 
    return new_loc
"""


def resolve_locations(loc):
    resolved = {}
    q = deque(loc)
    counter = 0
    last = 0
    while q:
        counter += 1
        if counter % 1000 == 0:
            print(f"{counter}: q size {len(q)}, resolved {len(resolved)}")
            if last == len(q):
                # no change in the last 1000 iterations
                break
            last = len(q)
        key, ref = q.popleft()
        pos = None
        if ref[0] == Ref.AT_POS:
            # no dependencies
            pos = (ref[1], ref[2])
        elif ref[0] == Ref.FROM:
            # one dependency
            dep = ref[3]
            if dep in resolved:
                pos = (resolved[dep][0] + ref[1], resolved[dep][1] + ref[2])
            elif key in resolved:
                # resolve dependency from key
                pos = (resolved[key][0] - ref[1], resolved[key][1] - ref[2])
                key = dep
            # else - we cannot resolve yet, leave pos None
        elif ref[0] == Ref.BETWEEN:
            # two dependencies
            dep1 = ref[1]
            dep2 = ref[2]
            if dep1 in resolved and dep2 in resolved:
                # both dependencies available, compute position of key
                dx = resolved[dep1][0] + resolved[dep2][0]
                dy = resolved[dep1][1] + resolved[dep2][1]
                #assert dx % 2 == 0, f"Not clear X midpoint: {key}, {ref}, {resolved[dep1]}, {resolved[dep2]}"
                #assert dy % 2 == 0, f"Not clear Y midpoint: {key}, {ref}, {resolved[dep1]}, {resolved[dep2]}"
                pos = (dx // 2, dy // 2)
            elif key in resolved and dep1 in resolved:
                # resolve dep2, key is the midpoint
                dx = resolved[key][0] - resolved[dep1][0]
                dy = resolved[key][1] - resolved[dep1][1]
                pos = (resolved[key][0] + dx, resolved[key][1] + dy)
                key = dep2
            elif key in resolved and dep2 in resolved:
                # resolve dep1, key is the midpoint
                dx = resolved[key][0] - resolved[dep2][0]
                dy = resolved[key][1] - resolved[dep2][1]
                pos = (resolved[key][0] + dx, resolved[key][1] + dy)
                key = dep1
            # else - cannot resolve yet, leave pos None
        else:
            assert False, f"Wrong definition: {key}, {ref}"

        if pos is not None:
            # a position was determined
            if key in resolved:
                # we already knew position of this key, let's just check it
                assert pos == resolved[key], f"Position mismatch for {key}: {pos} vs {resolved[key]}"
            else:
                # new resolved key
                resolved[key] = pos
            if key == 'X':
                break
        else:
            # not resolved - push to back
            q.append((key, ref))
    return resolved


def plot_chart(loc, resolved):
    # dot -Kneato -Goverlap=false -Gsplines=true -Tpng -O 7.dot
    with open("7.dot", "wt") as f:
        print("graph {", file=f)
        for k, ref in loc:
            if ref[0] == Ref.AT_POS:
                print(f"  {k} [shape=doublecircle];", file=f)
            elif ref[0] == Ref.FROM:
                print(f"  {k} -- {ref[3]}", file=f)
            elif ref[0] == Ref.BETWEEN:
                print(f"  {k} -- {ref[1]} [style=dotted]", file=f)
                print(f"  {k} -- {ref[2]} [style=dotted]", file=f)
        for k in resolved.keys():
            if k not in ['X', 'SHOVEL']:
                print(f"  {k} [style=filled, fillcolor=green];", file=f)
        print("  X [style=filled, fillcolor=red];", file=f)
        print("  SHOVEL [style=filled, fillcolor=red];", file=f)
        print("}", file=f)


def merge_chain(chain, appendage):
    if chain[1] == appendage[0] and chain[0] == appendage[1]:
        return [appendage[2]] + chain
    elif chain[1] == appendage[2] and chain[0] == appendage[1]:
        return [appendage[0]] + chain
    elif chain[-2] == appendage[2] and chain[-1] == appendage[1]:
        return chain + [appendage[0]]
    elif chain[-2] == appendage[0] and chain[-1] == appendage[1]:
        return chain + [appendage[2]]
    assert False, f"chains don't link: {chain}, {appendage}"
    

def build_between_chains(loc):
    no_between = []
    raw_betweens = []
    links = defaultdict(list)
    
    for key, ref in loc:
        if ref[0] == Ref.BETWEEN:
            index = len(raw_betweens)
            raw_betweens.append([min(ref[1], ref[2]), key, max(ref[1], ref[2])])
            link = (min(ref[1], key), max(ref[1], key))
            links[link].append(index)
            link = (min(ref[2], key), max(ref[2], key))
            links[link].append(index)
        else:
            no_between.append((key, ref))
    part_counter = defaultdict(int)
    for k, v in links.items():
        if len(v) == 1:
            continue
        assert len(v) == 2, f"Multi-link: {k}: {v}"
        part_counter[v[0]] += 1
        part_counter[v[1]] += 1
    ends = set([idx for idx, c in part_counter.items() if c == 1])
    print(f"ends: {ends}")
    between_chains = []
    while ends:
        start = ends.pop()
        prev = None
        cur = start
        chain = raw_betweens[start]
        while True:
            link1 = (min(chain[0], chain[1]), max(chain[0], chain[1]))
            link2 = (min(chain[-1], chain[-2]), max(chain[-1], chain[-2]))
            conn = [l for l in links[link1] + links[link2] if l not in [cur, prev]]
            assert len(conn) < 2
            if not conn:
                # end of chain
                ends.remove(cur)
                break
            prev = cur
            cur = conn[0]
            chain = merge_chain(chain, raw_betweens[cur])
        # complete chain
        between_chains.append(chain)
    print(f"between chains: {between_chains}")
    return between_chains, no_between


def find_identities(loc):
    middles = defaultdict(list)
    same = {}
    def are_same(first, second):
        nonlocal same
        a = min(first, second)
        b = max(first, second)
        if b in same:
            b = same[b]
        same[b] = a
    for middle, ref in loc:
        if ref[0] != Ref.BETWEEN:
            continue
        for prev in middles[middle]:
            if ref[1] == prev[0]:
                are_same(ref[2], prev[1])
            elif ref[1] == prev[1]:
                are_same(ref[2], prev[0])
            elif ref[2] == prev[0]:
                are_same(ref[1], prev[1])
            elif ref[2] == prev[1]:
                are_same(ref[1], prev[0])
        middles[middle].append((ref[1], ref[2]))
    for k, v in sorted(same.items(), key=lambda x: x[1]):
        print(f"{k}\t{v}")
    return same


def apply_identity(loc, same):
    new_loc = []
    betweens = set()
    for key, ref in loc:
        key = same.get(key, key)
        if ref[0] == Ref.AT_POS:
            new_loc.append((key, ref))
        elif ref[0] == Ref.FROM:
            anchor = same.get(ref[3], ref[3])
            new_loc.append((key, (ref[0], ref[1], ref[2], anchor)))
        elif ref[0] == Ref.BETWEEN:
            p1 = same.get(ref[1], ref[1])
            p2 = same.get(ref[2], ref[2])
            first = min(p1, p2)
            second = max(p1, p2)
            if (key, first, second) not in betweens:
                betweens.add((key, first, second))
                new_loc.append((key, (ref[0], first, second)))
            else:
                print(f"Drop duplicate {key}, {ref}")
            # else duplicate BETWEEN clue
    return new_loc


def part2(input):
    loc = parse_input(input)
    #loc = normalize_betweens(loc)
    same = find_identities(loc)
    print(f"Before identity reduction: loc: {len(loc)}, same: {len(same)}")
    loc = apply_identity(loc, same)
    print(f"After identity reduction: loc: {len(loc)}")
    between_chains, loc_no_between = build_between_chains(loc)
    print(f"between chains: {len(between_chains)}")
    print(f"loc_no_between: {len(loc_no_between)}")
    resolved = resolve_locations(loc)
    plot_chart(loc, resolved)
    print(f"SHOVEL pos from part2: {resolved['SHOVEL']}")
    return resolved['X']


# e.run_tests(2, part2)
e.run_main(2, part2)
