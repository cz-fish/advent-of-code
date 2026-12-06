#!/usr/bin/python3.12

from pyaoc import Env
from enum import Enum
from collections import deque

e = Env(5)
e.T("[9] [*9] [/2] [1->9] [oct] [bksp]", 4268, 35332647)


class OpType(Enum):
    VAL = 1
    MULT = 2
    DIV = 3
    CHANGE = 4
    OCT = 5
    BKSP = 6


def parse_buttons(input):
    lines = input.get_valid_lines()
    assert len(lines) == 1
    tokens = lines[0].split(' ')
    buttons = []
    for token in tokens:
        assert token[0] == '[' and token[-1] == ']'
        token = token[1:-1]
        if token[0] == '*':
            buttons.append((OpType.MULT, int(token[1:])))
        elif token[0] == '/':
            buttons.append((OpType.DIV, int(token[1:])))
        elif token == "oct":
            buttons.append((OpType.OCT, 0))
        elif token == "bksp":
            buttons.append((OpType.BKSP, 0))
        elif "->" in token:
            parts = token.split("->")
            assert len(parts) == 2
            buttons.append((OpType.CHANGE, parts[0], parts[1]))
        else:
            buttons.append((OpType.VAL, int(token)))
    return buttons


def apply_button(val, button):
    op = button[0]
    if op == OpType.VAL:
        if val == 0:
            return button[1]
        return val * 10 + button[1]
    elif op == OpType.MULT:
        return val * button[1]
    elif op == OpType.DIV:
        return val // button[1]
    elif op == OpType.CHANGE:
        x = str(val)
        x = x.replace(button[1], button[2])
        return int(x)
    elif op == OpType.OCT:
        x = oct(val)[2:]
        return int(x)
    elif op == OpType.BKSP:
        return val // 10
    assert False, "wrong op"


def sum_values_after_3_presses(buttons):
    vals = set()
    q = deque([(0, 0)])
    while q:
        presses, val = q.popleft()
        if val in vals:
            continue
        vals.add(val)
        if presses == 3:
            continue
        for button in buttons:
            nval = apply_button(val, button)
            q.append((presses + 1, nval))
    #for v in sorted(vals):
    #    print(v)
    return sum(vals)
    

def part1(input):
    buttons = parse_buttons(input)
    return sum_values_after_3_presses(buttons)


e.run_tests(1, part1)
e.run_main(1, part1)


def sum_all_possible_values(buttons):
    vals = set()
    q = deque([(0, 0)])
    while q:
        presses, val = q.popleft()
        if val in vals:
            continue
        vals.add(val)
        for button in buttons:
            nval = apply_button(val, button)
            if nval <= 9999 and nval not in vals:
                q.append((presses + 1, nval))
    return sum(vals)


def part2(input):
    buttons = parse_buttons(input)
    return sum_all_possible_values(buttons)


e.run_tests(2, part2)
e.run_main(2, part2)
