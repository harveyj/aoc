#!/usr/bin/env python3
import puzzle, library
from collections import defaultdict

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
  return sorted(list(vals))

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
    if val == "#": 
      print('bailing due to contradiction')
      return seen, None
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

def find_cycle(G, zone):
  for pt in zone:
    seen, ends = follow(G, pt)
    if not ends: 
      return len(seen)
  return False

def flood_fill(G, start):
  queue = [start]
  seen = set()
  while queue:
    loc = queue.pop(0)
    seen.add(loc)
    for new_loc, new_val in G.neighbors_kv(loc):
      if new_val == '.' and not new_loc in seen: queue.append(new_loc)
  return seen

def two(INPUT):
  G = library.Grid(raw='\n'.join(INPUT))
  G = iter(G)
  i = 0
  all_zones = {}
  for x in range(G.max_x()):
    for y in range(G.max_y()):
      if G.get((x, y)) == "." and not (x, y) in G.overlays:
        overlays = flood_fill(G, (x, y))
        G.overlays |= {loc: i for loc in overlays}
        all_zones[i] = overlays
        i += 1

  G.overlays={}
  MAX = G.max_x() * G.max_y() - len(G.detect("#"))

  # for the given zone, recursively DFS to find all valid solutions for the zone
  # yield a list of valid grids
  def gen_zone_solutions(G, zone):
    if G == None: print("ERROR grid")
    all_legal = [(legal(G, (x, y)), (x, y)) for (x, y) in zone
                 if G.get((x, y)) == '.']
    all_legal.sort()
    # print('vals', zone, [G.get(pt) for pt in zone])
    if len([pt for pt in zone if G.get(pt) == '.']) == 0: 
      # print(f'found')
      # print('vals', zone, [G.get(pt) for pt in zone])
      yield G
      return
    options, loc = all_legal[0]
    # print("opt loc", options, loc)
    G.overlays = {loc: '@'}

    for o in options:
      new_G = library.Grid(grid=G.grid)
      new_G.set(loc, o)
      new_G = iter(new_G)
      if new_G == None: continue # option leads to immediate contradiction
      yield from gen_zone_solutions(new_G, zone)
    return  # options exhausted

  key_to_solutions = defaultdict(list)
  # all_zones = {20: all_zones[20]}
  for zone_id, zone in all_zones.items():
    for solution in [s for s in gen_zone_solutions(G, zone) if s]:
      if not find_cycle(solution, zone):
        key_to_solutions[zone_id].append({loc: solution.get(loc) for loc in zone})
    if len(key_to_solutions[zone_id]) == 0: print("ERROR", zone_id)
    # print("zid, len", zone_id, len(key_to_solutions[zone_id]))

  # recursively iterate through key_to_solutions finding the combination with one loop

  def apply_solutions(G, ordered_solutions):
    if ordered_solutions == []:
      seen, _ = follow(G, (0,0))
      # print(f"seen {len(seen)} MAX {MAX}")
      # print(G)
      return G if len(seen) == MAX else None

    options = ordered_solutions[0]
    for set_cells in options:
      # print("considering", set_cells)
      new_G = library.Grid(grid=G.grid)
      for k, v in set_cells.items(): new_G.set(k, v)
      # print(new_G)
      # print()
      if full_soln := apply_solutions(new_G, ordered_solutions[1:]):
        return full_soln
    return  # options exhausted
  ordered_solutions = sorted(key_to_solutions.values(), key=lambda a: len(a))
  for os in ordered_solutions:
    print(f"len{len(os)}")

  return score(apply_solutions(G, ordered_solutions))

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "9")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
