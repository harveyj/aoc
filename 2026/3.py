#!/usr/bin/env python3
import puzzle, re, library, itertools
from collections import defaultdict
import networkx as nx

def parse_input(INPUT):
  def locs(l):
    return set([i for i, c in enumerate(l) if c == '#'])
  return [locs(l) for l in INPUT]

def parse_input2(INPUT):
  def locs(l, y):
    return [(i, y) for i, c in enumerate(l) if c == '#']
  return [locs(l, y) for y, l in enumerate(INPUT)]

def one(INPUT):
  invals = parse_input(INPUT)
  sq_intersects = []
  for i in range(len(INPUT)):
    for j in range(i+1, len(INPUT)):
      intersects = list(invals[i].intersection(invals[j]))
      for item in itertools.product(intersects, repeat=2):
        print(item)
        a, b = item
        if b - a == j - i: sq_intersects.append((i, j, a, b))
  return len(sq_intersects)

def two(INPUT):
  G = library.Grid(raw='\n'.join(INPUT))
  invals = parse_input2(INPUT)
  all = list(itertools.accumulate(invals))[-1]
  all.sort()
  squares = set()
  for i, pt1 in enumerate(all):
    for j, pt2 in enumerate(all[i+1:]):
      vec = pt2[0] - pt1[0], pt2[1] - pt1[1]
      vec_rot = vec[1], -vec[0]
      a = pt1
      b = pt2
      c = library.pt_add(pt1, vec_rot)
      d = library.pt_add(pt2, vec_rot)
      if c in all and d in all and frozenset([a, b, c, d]) not in squares:
        G.overlays = {a: 'A', b: 'B', c: 'C', d: 'D'}
        # print(G)
        # print(pt1, pt2, c, d)
        squares.add(frozenset([a, b, c, d]))
  return len(squares)

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "3")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
