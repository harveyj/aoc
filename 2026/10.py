#!/usr/bin/env python3
import puzzle, library
import functools
import operator

def parse_input(INPUT):
  def parse_chunk(chunk):
    return library.Grid(raw=chunk)
  raw = '\n'.join(INPUT)
  chunks = raw.split('\n\n')
  return [parse_chunk(c) for c in chunks]

def dfs(G, start, goal):
  queue = [start]
  seen = set()
  fr = {}
  dirs = 'EWSN'
  while queue:
    node = queue.pop()
    if G.get(node) == goal:
      path = []
      # print(fr)
      while node != start:
        prev, dir = fr[node]
        path.append((node, dir))
        node = prev
      return path
    if node in seen: continue
    seen.add(node)
    for dir, loc_kv in zip(dirs, G.neighbors_kv(node)):
      loc, val = loc_kv
      if val in '.S' and not loc in seen:
        fr[loc] = (node, dir)
        queue.append(loc)

def one(INPUT):
  chunks = parse_input(INPUT)
  totals = []
  for G in chunks:
    subtot = 0
    for start in G.detect('@'):
      path = dfs(G, start, 'S')
      subtot += len(path)
    totals.append(subtot)
  print(functools.reduce(operator.mul, totals, 1))

def two(INPUT):
  invals = parse_input(INPUT)
  out = 0
  return out

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "10")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
