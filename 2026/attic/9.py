#!/usr/bin/env python3
import puzzle, library
import networkx as nx
import matplotlib.pyplot as plt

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

W, E, N, S = range(4)
outs_table = {(1,1,0,0) : '-',
              (1,0,1,0) : 'J',
              (1,0,0,1) : '7',
              (0,1,1,0) : 'L',
              (0,1,0,1) : 'F',
              (0,0,1,1) : '|',
              }

def one(INPUT, grid=None, ret_grid=False):
  G = grid if grid else library.Grid(raw='\n'.join(INPUT))
  tainted = True
  while tainted:
    tainted = False
    for x in range(G.max_x()):
      for y in range(G.max_y()):
        c = G.get((x, y))
        if c != '.': continue
        W_v, E_v, N_v, S_v = G.neighbors_default((x, y), "#")
        outs = [0] * 4
        # Neighboring values can directly imply specific values
        if W_v in '-LF': outs[W] = 1
        if E_v in '-J7': outs[E] = 1
        if N_v in '|7F': outs[N] = 1
        if S_v in '|LJ': outs[S] = 1
        # Process of elimination can imply specific values
        if W_v in '#7|J' and E_v in '#|LF': outs = (0, 0, 1, 1)
        if W_v in '#7|J' and N_v in '#-LJ': outs = (0, 1, 0, 1)
        if W_v in '#7|J' and S_v in '#-7F': outs = (0, 1, 1, 0)
        if E_v in '#|LF' and N_v in '#-LJ': outs = (1, 0, 0, 1)
        if E_v in '#|LF' and S_v in '#-7F': outs = (1, 0, 1, 0)
        if N_v in '#-LJ' and S_v in '#-7F': outs = (1, 1, 0, 0)
        if sum(outs) == 2:
          G.set((x, y), outs_table[tuple(outs)])
          tainted = True
  if ret_grid: return G
  return score(G)

def two_old(INPUT):
  def flood_fill(G, start):
    queue = [start]
    seen = set()
    while queue:
      loc = queue.pop(0)
      seen.add(loc)
      for new_loc, new_val in G.neighbors_kv(loc):
        if new_val == '.' and not new_loc in seen: queue.append(new_loc)
    return seen


  G = one(INPUT, ret_grid=True)
  i = 0
  all_zones = {}
  all_strands = {}
  all_ends = {}
  chars = list(range(0, 50000))
  for x in range(G.max_x()):
    for y in range(G.max_y()):
      if G.get((x, y)) == "." and not (x, y) in G.overlays:
        overlays = flood_fill(G, (x, y))
        G.overlays |= {loc: chars[i] for loc in overlays}
        all_zones[chars[i]] = overlays
        i += 1

  for x in range(G.max_x()):
    for y in range(G.max_y()):
      if G.get((x, y)) not in "#." and not (x, y) in G.overlays:
        overlays, ends = follow(G, (x, y))
        G.overlays |= {loc: chars[i] for loc in overlays}
        all_strands[chars[i]] = overlays
        all_ends[chars[i]] = ends
        i += 1

  graph = nx.Graph()
  for strand_key in all_strands:
    for end in all_ends[strand_key]:
      for dst_key, dst_val in all_zones.items():
        if end in dst_val:
          graph.add_edge(strand_key, dst_key)
  print(graph)
  nx.draw(graph, with_labels=True)

  plt.show()
  # print(G)
  # print(all_ends)
  return 0

# todo single-ended for now
# returns all seen and the next junction
def follow(G, start, seen=None):
  dE, dS, dW, dN = library.DIRS_CARDINAL
  queue = [start]
  if seen == None: seen = set()
  else: seen = set(frozenset(seen))
  while queue:
    loc = queue.pop(0)
    val = G.get(loc)
    if val == "#": return seen, None
    # todo single ended
    if val == ".": 
      return seen, loc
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
  # print(rules)
  for r in rules:
    vals &= legal_table.get(r, vals)
  # print('v', loc, vals)
  return vals

def two_slow(INPUT):
  G = one(INPUT, ret_grid=True)
  seen, loc = follow(G, (0,0))
  MAX = G.max_x() * G.max_y() - len(G.detect("#"))
  print(MAX)
  def trace(G, loc, seen, depth=0):
    print(depth)
    new_seen, next = follow(G, loc, seen)
    if len(G.detect('.')) == 0: 
      return G if len(new_seen) == MAX else None
    if next == None:  
      return None # nothing left to explore but still cells - ergo we found a loop
    if next in new_seen: return None
    choices = legal(G, next)
    # print(f"{next} {choices}")
    for val in choices:
      new_G = library.Grid(grid=G.grid)
      new_G.set(next, val)
      new_G = one(INPUT, grid=new_G, ret_grid=True)
      # print(f'implications of {val}')
      new_G.overlays = {next: '@'}
      # print(new_G)
      # input()

      if retval := trace(new_G, next, new_seen, depth = depth+1):
        return retval
    return None  # options exhausted

  correct_G = trace(G, loc, seen)
  print('***')
  correct_G.overlays = {}
  print(correct_G)
  return score(correct_G)

def two(INPUT):
  G = one(INPUT, ret_grid=True)
  seen, loc = follow(G, (0,0))
  MAX = G.max_x() * G.max_y() - len(G.detect("#"))
  print(MAX)

  def trace(G, loc, seen, depth=0):
    print(depth)
    new_seen, next = follow(G, loc, seen)
    if len(G.detect('.')) == 0: 
      return G if len(new_seen) == MAX else None
    if next == None:  
      return None # nothing left to explore but still cells - ergo we found a loop
    if next in new_seen: return None
    choices = legal(G, next)
    # print(f"{next} {choices}")
    for val in choices:
      new_G = library.Grid(grid=G.grid)
      new_G.set(next, val)
      new_G = one(INPUT, grid=new_G, ret_grid=True)
      # print(f'implications of {val}')
      new_G.overlays = {next: '@'}
      # print(new_G)
      # input()

      if retval := trace(new_G, next, new_seen, depth = depth+1):
        return retval
    return None  # options exhausted

  correct_G = trace(G, loc, seen)
  print('***')
  correct_G.overlays = {}
  print(correct_G)
  return score(correct_G)

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "9")
  print(f'ANSWER: {p.run(one, 1)}')
  print(f'ANSWER: {p.run(two, 0)}')
