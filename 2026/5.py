#!/usr/bin/env python3
import puzzle
from itertools import product
import networkx as nx


def parse_input(INPUT):
  def parse_instr(instr):
    if instr[1] == '*':
      return lambda a: a * int(instr[2])
    elif instr[1] == '/':
      return lambda a: a // int(instr[2])
    elif instr[1:4] == 'oct':
      return lambda a: int(oct(a)[2:])
    elif instr[1:5] == 'bksp':
      return lambda a: a // 10
    elif instr[2] == '-':
      return lambda a: int(str(a).replace(str(instr[1]), str(instr[4])))
    elif instr[1] in '0123456789':
      return lambda a: a *10 + int(instr[1])
    print(f"ERROR: {instr}")

  return [parse_instr(inst) for inst in INPUT[0].split()] 

def find_literals(INPUT):
  return [int(inst[1]) for inst in INPUT[0].split() if inst[1] in '0123456789'] 

def one(INPUT):
  instrs = parse_input(INPUT) + [lambda a: a]
  # descs = INPUT[0].split() + ['nop']
  vals = set()
  for prog in product(range(len(instrs)), repeat=3):
    a = 0
    for inst in [instrs[p] for p in prog]:
      a = inst(a)
    vals.add(a)
  return sum(list(vals))

def two(INPUT):
  instrs = parse_input(INPUT)
  # descs = INPUT[0].split()
  vals = set()
  unseen_vals = find_literals(INPUT)
  while unseen_vals:
    src = unseen_vals.pop()
    for inst in instrs:
      dst = inst(src)
      if dst > 9999: continue
      if not dst in vals:
        unseen_vals.append(dst)
      vals.add(dst)
  return sum([v for v in list(vals) if v < 10000])


if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "5")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')