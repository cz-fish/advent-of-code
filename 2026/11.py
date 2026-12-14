#!/usr/bin/python3.14

from pyaoc import Env
import re
from dataclasses import dataclass
from typing import Literal
from collections import deque

e = Env(11)
e.T("""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""", 3545, 40)

SEED = 2026
PLUS = re.compile(r'^acc = acc \+ (?P<num>-?\d+)')
MINUS = re.compile(r'^acc = (?P<num>-?\d+) - acc')
IF = re.compile(r' if acc (?P<lg>[<>]) (?P<cond>-?\d+)')


@dataclass
class Cond:
    rel: Literal["<", ">"]
    x: int

@dataclass
class Instr:
    op: Literal["+", "-"]
    val: int
    cond: Cond | None


def parse_input(input):
    instr = []
    for ln in input.get_valid_lines():
        m = PLUS.match(ln)
        if m:
            op = '+'
        else:
            m = MINUS.match(ln)
            assert m is not None, f"Neither plus nor minus line '{ln}'"
            op = '-'
        val = int(m.group('num'))
        m = IF.search(ln)
        condition = None
        if m is not None:
            condition = Cond(rel=m.group('lg'), x=int(m.group('cond')))
        instr.append(Instr(op=op, val=val, cond=condition))
    return instr


def check_cond(cond: Cond, acc:int) -> bool:
    return (
        (cond.rel == '<' and acc < cond.x)
        or (cond.rel == '>' and acc > cond.x)
    )


def evaluate(instr, seed):
    acc = seed
    for i in instr:
        if i.cond is not None and not check_cond(i.cond, acc):
            continue
        if i.op == '+':
            acc += i.val
        else:
            acc = i.val - acc
    return acc


def part1(input):
    instr = parse_input(input)
    return evaluate(instr, SEED)


e.run_tests(1, part1)
e.run_main(1, part1)


def evaluate_backwards(instr):
    # instructions are already reversed, so start from 0 (the last one)
    q = deque([(0, SEED)])
    results = set()
    seen = set()
    while q:
        i_index, acc = q.popleft()
        if (i_index, acc) in seen:
            continue
        seen.add((i_index, acc))
        if i_index == len(instr):
            # reached beginning; this must be a new unique solution
            assert acc not in results, f"Duplicate result {acc}"
            results.add(acc)
            continue
        i = instr[i_index]
        # calculate nacc from acc by applying the instruction backwards
        if i.op == '+':
            nacc = acc - i.val
        else:
            nacc = i.val - acc
        # if this wasn't a conditional instruction then there's nothing to decide.
        if i.cond is None:
            q.append((i_index + 1, nacc))
            continue
        # There is a condition. If nacc satisfies it then that branch is legal.
        # If old acc satisfies the inverse of the condition then that branch is legal.
        # Both options are possible at the same time.
        if check_cond(i.cond, nacc):
            q.append((i_index + 1, nacc))
        if not check_cond(i.cond, acc):
            q.append((i_index + 1, acc))
    return len(results)


def part2(input):
    instr = parse_input(input)[::-1]
    return evaluate_backwards(instr)


e.run_tests(2, part2)
e.run_main(2, part2)
