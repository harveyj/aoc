#!/usr/bin/env python3
import puzzle

def python(INPUT):
  for i, l in enumerate(INPUT):
    if 'if' in l: INPUT[i] += ' else acc'

def evaluate(INPUT, val):
  namespace = {"acc": val}
  for l in INPUT: exec(l, namespace)
  return namespace["acc"]

def one(INPUT):
  python(INPUT)
  return evaluate(INPUT, 2026)

def two(INPUT):
  python(INPUT)
  seeds = []
  for i in range(-100000, 100000):
    if evaluate(INPUT, i) == 2026: seeds.append(i)
  return len(seeds)


  # G = library.Grid(raw='\n'.join(INPUT))
  # for x in range(G.max_x()):
  #   for y in range(G.max_y()):
  #     c = G.get((x, y))

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "11")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 1)}')
