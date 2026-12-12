#!/usr/bin/env python3
import puzzle

def one(INPUT):
  keys = 'roygbv'
  dists = {}
  for i, fr in enumerate(keys):
    for j, to in enumerate(keys):
      if i == j: dist = 6
      elif i < j: dist = j-i
      elif i > j: dist = 6+ j - i 
      dists[(fr, to)] = dist

  out = dists[('r', INPUT[0][0])]
  for a, b in zip(INPUT[0], INPUT[0][1:]):
    out += dists[(a, b)]
  return out

def two(INPUT):
  order = 'rvbgyo'
  mut_input = list(INPUT[0])
  mut_input.sort(key=lambda c: order.index(c))
  return one([''.join(mut_input)])


if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "2")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
