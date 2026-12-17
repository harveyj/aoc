#!/usr/bin/env python3
import puzzle, library
import networkx as nx
import matplotlib.pyplot as plt

import sys

#lol
sys.setrecursionlimit(10000)

score_table = {"|" : 2, 
"-" : 3, 
"F" : 5, 
"7" : 7, 
"L" : 11, 
"J" : 13,
"#": 0,
".": 0}

def score(G):
  tot = 0
  for x in range(G.max_x()):
      for y in range(G.max_y()):
        base = score_table[G.get((x, y))]
        tot += base * ((1+y) + (1000 * x))
  return tot

legal_table = {'W|': set( '|LF'),
               'W-': set( '-J7'),
               'WF': set( '-J7'),
               'WJ': set( '|LF'),
               'W7': set( '|LF'),
               'WL': set( '-J7'),
               'E|': set( '|J7'),
               'E-': set( '-LF'),
               'EF': set( '|J7'),
               'EJ': set( '-LF'),
               'E7': set( '-LF'),
               'EL': set( '|J7'),
               'N|': set( '|JL'),
               'N-': set( '-7F'),
               'NF': set( '|JL'),
               'NJ': set( '-7F'),
               'N7': set( '|JL'),
               'NL': set( '-7F'),
               'S|': set( '|7F'),
               'S-': set( '-JL'),
               'SF': set( '-JL'),
               'SJ': set( '|7F'),
               'S7': set( '-JL'),
               'SL': set( '|7F'),
               'W#': set( '|FL'),
               'E#': set( '|7J'),
               'N#': set( '-F7'),
               'S#': set( '-JL'),
               }

def legal(G, loc):
  rules = [a + b for a, b in zip('WENS', G.neighbors_default(loc, '#'))]
  vals = set('-|FJL7')
  for r in rules:
    vals &= legal_table.get(r, vals)
  return list(vals)

def iter(G):
  tainted = True
  while tainted:
    tainted = False
    for x in range(G.max_x()):
      for y in range(G.max_y()):
        c = G.get((x, y))
        if c != '.': continue
        candidates = legal(G, (x, y))
        if len(candidates) == 1:
          tainted = True
          G.set((x, y), candidates[0])
        elif len(candidates) == 0: return None
  return G

def one(INPUT):
  G = library.Grid(raw='\n'.join(INPUT))
  G = iter(G)
  return score(G)

# follows both dirs until it exhausts candidates, hits uncertainty or loops
def follow(G, start, seen=None):
  dE, dS, dW, dN = library.DIRS_CARDINAL
  queue = [start]
  ends = []
  if seen == None: seen = set()
  else: seen = set(frozenset(seen))
  while queue:
    loc = queue.pop(0)
    val = G.get(loc)
    if val == "#": return seen, None
    if val == ".": 
      ends.append(loc)
      if len(ends) == 2: return seen, ends
      continue
    seen.add(loc)
    E = library.pt_add(loc, dE); S= library.pt_add(loc, dS); W = library.pt_add(loc, dW); N = library.pt_add(loc, dN); 
    if val == "-":
      if not E in seen: queue.append(E)
      if not W in seen: queue.append(W)
    elif val == "F":
      if not S in seen: queue.append(S)
      if not E in seen: queue.append(E)
    elif val == "J":
      if not N in seen: queue.append(N)
      if not W in seen: queue.append(W)
    elif val == "7":
      if not S in seen: queue.append(S)
      if not W in seen: queue.append(W)
    elif val == "L":
      if not N in seen: queue.append(N)
      if not E in seen: queue.append(E)
    elif val == "|":
      if not S in seen: queue.append(S)
      if not N in seen: queue.append(N)
  return seen, None

def two(INPUT):
  def flood_fill(G, start):
    queue = [start]
    seen = set()
    while queue:
      loc = queue.pop(0)
      seen.add(loc)
      for new_loc, new_val in G.neighbors_kv(loc):
        if new_val == '.' and not new_loc in seen: queue.append(new_loc)
    return seen

  G = library.Grid(raw='\n'.join(INPUT))
  G = iter(G)
  i = 0
  all_zones = {}
  all_strands = {}
  all_ends = {}
  loc_to_zone = {}
  for x in range(G.max_x()):
    for y in range(G.max_y()):
      if G.get((x, y)) == "." and not (x, y) in G.overlays:
        overlays = flood_fill(G, (x, y))
        G.overlays |= {loc: i for loc in overlays}
        all_zones[i] = overlays
        for pt in overlays: loc_to_zone[pt] = i
        i += 1
  zone_size = {i: len(all_zones[i]) for i in all_zones}

  for x in range(G.max_x()):
    for y in range(G.max_y()):
      if G.get((x, y)) not in "#." and not (x, y) in G.overlays:
        overlays, ends = follow(G, (x, y))
        G.overlays |= {loc: i for loc in overlays}
        all_strands[i] = overlays
        all_ends[i] = ends
        i += 1

  graph = nx.Graph()
  for strand_key in all_strands:
    for end in all_ends[strand_key]:
      for dst_key, dst_val in all_zones.items():
        if end in dst_val:
          graph.add_edge(strand_key, dst_key)

  MAX = G.max_x() * G.max_y() - len(G.detect("#"))
  G.overlays={}
  print(G)
  print(graph)
  for zone_key in all_zones: print(graph.edges(zone_key))
  return

  def search(G, depth=0):
    all_legal = [(zone_size[loc_to_zone[(x, y)]], len(legal(G, (x, y))), legal(G, (x, y)), (x, y)) for x in range(G.max_x()) for y in range(G.max_y()) 
                 if G.get((x, y)) == '.']
    all_legal.sort()
    if depth % 10 == 0: print(depth)
    print(all_legal)
    if len(G.detect('.')) == 0: 
      seen, _ = follow(G, (0,0), set())
      return G if len(seen) == MAX else None
    _, _, options, loc = all_legal[0]
    if options == []:  # found a contradiction
      return None
    for o in options:
      new_G = library.Grid(grid=G.grid)
      new_G.set(loc, o)
      new_G = iter(new_G)
      if not new_G: return None # option leads to immediate contradiction
      if retval := search(new_G, depth = depth+1):
        return retval
    return None  # options exhausted

  correct_G = search(G)
  if not correct_G: return None
  print('***')
  correct_G.overlays = {}
  print(correct_G)
  return score(correct_G)

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "9")
  # print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 1)}')
