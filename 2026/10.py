#!/usr/bin/env python3
import puzzle, library
import functools
import operator
import networkx as nx
from functools import partial

def parse_input(INPUT):
  def parse_chunk(chunk):
    return library.Grid(raw=chunk)
  raw = '\n'.join(INPUT)
  chunks = raw.split('\n\n')
  return [parse_chunk(c) for c in chunks]

def reachable(G, start):
  queue = [start]
  seen = set()
  while queue:
    node = queue.pop()
    if node in seen: continue
    seen.add(node)
    for new_node, val in G.neighbors_kv(node):
      if val in '.S@' and not new_node in seen:
        queue.append(new_node)
  return seen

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
      if val in '.S@' and not loc in seen:
        fr[loc] = (node, dir)
        queue.append(loc)

def one(INPUT):
  totals = []
  for G in parse_input(INPUT):
    subtot = 0
    for start in G.detect('@'):
      path = dfs(G, start, 'S')
      subtot += len(path)
    totals.append(subtot)
  return functools.reduce(operator.mul, totals, 1)

def two(INPUT):
  totals = []
  for G in parse_input(INPUT):
    reachable_cells = {}
    min_cost = {}
    for start in G.detect('S'):
      reachable_cells[start] = reachable(G, start)
    # print("rc", reachable_cells)
    for rc in reachable_cells.values():
      for cell in rc: 
        min_cost[cell] = len(dfs(G, cell, 'S'))
    def h(state):
      # goals are always fixed and baked into min_cost, don't need them
      return max([min_cost[loc] for loc in state])
    def neighbors(G, state):
      for dir in library.DIRS_CARDINAL:
        new_state = list(state)
        for i, loc in enumerate(state):
          new_loc = library.pt_add(loc, dir)
          if G.get(new_loc) in '.S@':
            new_state[i] = new_loc
        yield tuple(new_state)

    start = tuple(G.detect('@'))
    # print(f"start {start}")
    # for res in neighbors(G, start):
    #   print(f"step {res}")
    # return
    goals = tuple(G.detect('S'))
    res = library.a_star_lazy(start, goals, h, partial(neighbors, G),
                               debug=False)
    totals.append(len(res)-1)
    print(totals)
  print(totals)
  return functools.reduce(operator.mul, totals, 1)

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "10")
  # print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
