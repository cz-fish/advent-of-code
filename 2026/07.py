#!/usr/bin/python3.14

from pyaoc import Env
from enum import Enum
from collections import deque, defaultdict
import re
from dataclasses import dataclass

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


@dataclass
class Pos:
    x: int
    y: int
    def __repr__(self):
        return f"{self.x},{self.y}"


def parse_input2(input):
    # Split input into the 3 kinds of input lines
    at_pos = []
    from_ref = []
    between = []
    for ln in input.get_valid_lines():
        key, right = ln.split(" is ", 1)
        m = AtLine.match(right)
        if m is not None:
            at_pos.append((key, Pos(x=int(m.group(1)), y=int(m.group(2)))))
            continue
        m = FromLine.match(right)
        if m is not None:
            from_ref.append((key, m.group(3), Pos(x=int(m.group(1)), y=int(m.group(2)))))
            continue
        m = BetweenLine.match(right)
        if m is not None:
            # normalize "between" by putting the alphabetically first node first
            first = m.group(1)
            second = m.group(2)
            between.append((key, min(first, second), max(first, second)))
            continue
        assert False, f"Unknown line: {ln}"
    return at_pos, from_ref, between


def resolve_locations(at_pos, from_ref, between):
    resolved = {loc: pos for loc, pos in at_pos}
    q = deque(
        [(Ref.FROM, x) for x in from_ref]
        + [(Ref.BETWEEN, x) for x in between]
    )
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
        type, data = q.popleft()
        key = None
        pos = None
        if type == Ref.FROM:
            # one dependency
            first, second, diff = data
            if second in resolved:
                key = first
                ref = resolved[second]
                pos = Pos(x=ref.x + diff.x, y=ref.y + diff.y)
            elif first in resolved:
                # resolve dependency from key
                key = second
                ref = resolved[first]
                pos = Pos(x=ref.x - diff.x, y=ref.y - diff.y)
            else:
                # else - we cannot resolve yet, push back
                q.append((type, data))
                continue
        elif type == Ref.BETWEEN:
            # two dependencies
            mid, a, b = data
            if a in resolved and b in resolved:
                # both dependencies available, compute position of mid
                key = mid
                dx = resolved[a].x + resolved[b].x
                dy = resolved[a].y + resolved[b].y
                #assert dx % 2 == 0, f"Not clear X midpoint: {data}, {resolved[a]}, {resolved[b]}"
                #assert dy % 2 == 0, f"Not clear Y midpoint: {data}, {resolved[a]}, {resolved[b]}"
                pos = Pos(x=dx // 2, y=dy // 2)
            elif mid in resolved and a in resolved:
                # resolve b, mid is the midpoint
                key = b
                dx = resolved[mid].x - resolved[a].x
                dy = resolved[mid].y - resolved[a].y
                pos = Pos(x=resolved[mid].x + dx, y=resolved[mid].y + dy)
            elif mid in resolved and b in resolved:
                # resolve a, mid is the midpoint
                key = a
                dx = resolved[mid].x - resolved[b].x
                dy = resolved[mid].y - resolved[b].y
                pos = Pos(x=resolved[mid].x + dx, y=resolved[mid].y + dy)
            else:
                # else - cannot resolve yet, push back
                q.append((type, data))
                continue

        assert key is not None
        assert pos is not None

        if key in resolved:
            # we already knew position of this key, let's just check it
            assert pos == resolved[key], f"Position mismatch for {key}: {pos} vs {resolved[key]}"
        else:
            # new resolved key
            resolved[key] = pos
        if key == 'X':
            break
    return resolved


def plot_chart(at_pos, from_ref, between, resolved):
    # dot -Kneato -Goverlap=false -Gsplines=true -Tpng -O 7.dot
    with open("7.dot", "wt") as f:
        print("graph {", file=f)
        for k, pos in at_pos:
            print(f"  {k} [shape=doublecircle];", file=f)
        for k, other, pos in from_ref:
            print(f"  {k} -- {other}", file=f)
        for k, a, b in between:
            print(f"  {k} -- {a} [style=dotted]", file=f)
            print(f"  {k} -- {b} [style=dotted]", file=f)
        for k in resolved.keys():
            if k not in ['X', 'SHOVEL']:
                print(f"  {k} [style=filled, fillcolor=green];", file=f)
        print("  X [style=filled, fillcolor=red];", file=f)
        print("  SHOVEL [style=filled, fillcolor=red];", file=f)
        print("}", file=f)


def merge_chain(a, b):
    a1, a0, a2 = a
    b1, b0, b2 = b
    if a1 == b0 and a2 == b1:
        #       a0  a1  a2
        #           b0  b1  b2
        return [a0, a1, a2, b2]
    elif a1 == b2 and a2 == b1:
        #       a0  a1  a2
        #           b2  b1  b0
        return [a0, a1, a2, b0]
    elif a0 == b1 and a1 == b2:
        #           a0  a1  a2
        #       b0  b1  b2
        return [b0, a0, a1, a2]
    elif a0 == b1 and a1 == b0:
        #           a0  a1  a2
        #       b2  b1  b0
        return [b2, a0, a1, a2]
    assert False, f"chains don't link: {a}, {b}"
    

def build_between_chains(between):
    links = defaultdict(list)
    
    # A - B - C becomes two links A - B and B - C
    for index, bet in enumerate(between):
        mid, a, b = bet
        link = (min(a, mid), max(a, mid))
        links[link].append(index)
        link = (min(b, mid), max(b, mid))
        links[link].append(index)

    #print(f"end links: {len([k for k, v in links.items() if len(v) == 1])}")
    #print(f"middle links: {len([k for k, v in links.items() if len(v) == 2])}")

    ends = set()
    neighbors = []
    single_betweens = set(range(len(between)))
    for link, indexes in sorted(links.items()):
        #print(link, indexes)
        if len(indexes) == 1:
            ends.add(indexes[0])
        elif len(indexes) == 2:
            neighbors.append(indexes)
            single_betweens.remove(indexes[0])
            single_betweens.remove(indexes[1])
        else:
            assert False, f"Multi-Link {link}: {indexes}"
    #print(f"chain ends: {len(ends)} {sorted(ends)}")

    # Every between seems to be an end; that means
    # that no link is longer than two betweens joined together (4 points in row)
    assert len(ends) == len(between)

    print(f"betweens: {len(between)}, singles: {len(single_betweens)}, neighbors: {len(neighbors)}")
    # single_betweens are not joined with anything
    between_chains = []
    for idx in single_betweens:
        mid, a, b = between[idx]
        between_chains.append([a, mid, b])

    # neighbors are pairs that need joining
    for a, b in neighbors:
        between_chains.append(merge_chain(between[a], between[b]))

    return between_chains


def find_identities(betweens):
    middles = defaultdict(list)
    ends = {}
    same = defaultdict(set)

    def are_same(first, second):
        nonlocal same
        if first in same and second in same:
            # merge first mapping and second mapping
            change_from = same[first]
            change_to = same[second]
            for k, v in same.items():
                if v == change_from:
                    same[k] = change_to
        elif first in same:
            same[second] = same[first]
        elif second in same:
            same[first] = same[second]
        else:
            same[first] = second

    for middle, first, second in betweens:
        for x, y in middles[middle]:
            if first == x:
                are_same(second, y)
            elif first == y:
                are_same(second, x)
            elif second == y:
                are_same(first, x)
            elif second == x:
                are_same(first, y)
        middles[middle].append((first, second))
        if (first, second) in ends:
            are_same(middle, ends[(first, second)])
        else:
            ends[(first, second)] = middle

    return same


def apply_identity(at_pos, from_ref, between, same):
    new_at_pos = []
    for k, pos in at_pos:
        new_at_pos.append((same.get(k, k), pos))

    new_from_ref = []
    for k, r, pos in from_ref:
        new_from_ref.append((same.get(k, k), same.get(r, r), pos))

    new_between = []
    betweens = set()
    for middle, first, second in between:
        middle = same.get(middle, middle)
        a = same.get(first, first)
        b = same.get(second, second)
        first = min(a, b)
        second = max(a, b)
        bet = (middle, first, second)
        if bet not in betweens:
            betweens.add(bet)
            new_between.append(bet)

    return new_at_pos, new_from_ref, new_between



def linear_eq(at_pos, from_ref, between):
    import numpy as np
    keys = set()
    for key, _ in at_pos:
        keys.add(key)
    for key, ref, _ in from_ref:
        keys.add(key)
        keys.add(ref)
    for mid, a, b in between:
        keys.add(mid)
        keys.add(a)
        keys.add(b)
    indexes = {k: idx for idx, k in enumerate(keys)}
    eqs = 2 * (len(at_pos) + len(from_ref) + len(between))
    vars = len(keys) * 2
    rights = [0] * eqs
    lefts = [
        [0 for _ in range(vars)]
        for _ in range(eqs)
    ]
    print(f"eqs: {eqs}, vars: {vars}")
    eq = 0
    for key, pos in at_pos:
        idx = indexes[key]
        lefts[eq][2*idx] = 1
        rights[eq] = pos.x
        lefts[eq+1][2*idx+1] = 1
        rights[eq+1] = pos.y
        eq += 2
    for key, ref, off in from_ref:
        idx1 = indexes[key]
        idx2 = indexes[ref]
        lefts[eq][2*idx1] = 1
        lefts[eq][2*idx2] = -1
        rights[eq] = off.x
        lefts[eq+1][2*idx1+1] = 1
        lefts[eq+1][2*idx2+1] = -1
        rights[eq+1] = off.y
        eq += 2
    for mid, a, b in between:
        idx1 = indexes[mid]
        idx2 = indexes[a]
        idx3 = indexes[b]
        lefts[eq][2*idx1] = -2
        lefts[eq][2*idx2] = 1
        lefts[eq][2*idx3] = 1
        rights[eq] = 0
        lefts[eq+1][2*idx1+1] = -2
        lefts[eq+1][2*idx2+1] = 1
        lefts[eq+1][2*idx3+1] = 1
        rights[eq+1] = 0
        eq += 2
    A = np.array(lefts)
    B = np.array(rights)
    try:
        X = np.linalg.lstsq(A, B)[0]
        #print(len(X), X)
        resolved = {}
        for k, idx in indexes.items():
            resolved[k] = Pos(x=int(X[2*idx]+0.0001), y=int(X[2*idx+1]+0.0001))
        return resolved
    except np.linalg.LinAlgError as e:
        print(f"Linalg error: {e}")
        assert False    


def part2(input):
    at_pos, from_ref, between = parse_input2(input)

    #same = find_identities(between)
    #print(f"betweens before reduction {len(between)}")
    #at_pos, from_ref, between = apply_identity(at_pos, from_ref, between, same)
    #print(f"betweens after reductions {len(between)}")

    #between_chains = build_between_chains(between)
    #print(f"between chains: {len(between_chains)}")

    #resolved = resolve_locations(at_pos, from_ref, between)

    resolved = linear_eq(at_pos, from_ref, between)

    plot_chart(at_pos, from_ref, between, resolved)
    print(f"SHOVEL pos from part2: {resolved['SHOVEL']}")

    return str(resolved['X'])
    # 14911,13324 not right
    # 14911,13323 not right
    # rounding issue


e.run_main(2, part2)


def test_find_identities():
    b = [
        ("A", "B", "C"),
        ("A", "C", "D"),
    ]
    same = find_identities(b)
    assert same.get("B") == "D"
