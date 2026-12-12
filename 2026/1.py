#!/usr/bin/env python3
import puzzle
from collections import defaultdict

def parse_input(INPUT):
  return [int(l) for l in INPUT]

def one(INPUT, two=False):
  invals = parse_input(INPUT)
  vals = defaultdict(int)
  for v in invals: vals[v] += 1
  v_k = [(v, k) for k, v in vals.items()]
  v_k.sort()
  if two: out = v_k[0][1] * v_k[1][1] * v_k[2][1]
  else:  out = v_k[-1][1] * v_k[-2][1] * v_k[-3][1]
  return out

def two(INPUT):
  return one(INPUT, two=True)

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "1")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
