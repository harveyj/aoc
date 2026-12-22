#!/usr/bin/env python3.15
import puzzle, re, library
from collections import defaultdict
import networkx as nx
from functools import lru_cache, partial

def parse_input(INPUT):
  raw = "\n".join(INPUT)
  chunks = raw.split('Room')[1:]
  room_dict = {}
  for chunk in chunks:
    chunk = chunk.strip()
    code = re.search(r"\"(.)\":", chunk).group(1)
    _, recurse, base = chunk.split("\n\n")
    room_dict[code] = (library.Grid(raw=recurse), library.Grid(raw=base))
  return frozendict(room_dict)

@lru_cache(maxsize=None)
def base_cost(G, src_dir, tgt_dir):
  def neighbors(G, state):
    # print(state)
    return [loc for loc, val in G.neighbors_kv(state, '#') if val != '#']

  # print(G.max_x() // 2)
  W = (0, G.max_y() // 2)
  E = (G.max_x() - 1, G.max_y() // 2)
  N = (G.max_x() // 2, 0)
  S = (G.max_x() // 2, G.max_y() - 1)
  G.overlays = {E: 'E', W: "W", N: "N", S: "S"
                }
  G.set(E, 'E'); G.set(N, 'N'); G.set(W, 'W'); G.set(S, 'S')
  src_loc = G.detect(src_dir)[0]
  tgt_loc = G.detect(tgt_dir)[0]
  # override h to do simple dfs
  res = library.a_star_lazy(src_loc, tgt_loc, lambda a: 0, partial(neighbors, G),
                            debug=False)
  if res != None: return len(res)
  else: return -1

# today's goal: one-level BFS, solve the example prob

opposite_dict = dict(zip('WENS', zip('EWSN', [(-1, 0), (1, 0), (0, -1), (0, 1)])))

# input is a start state, return all reachable points
def opposite(room, state):
  src_pt, src_dir = state
  tgt_dir, delta = opposite_dict[src_dir]
  tgt_pt = library.pt_add(src_pt, delta)
  if room.get(tgt_pt, default="#") == "#": return None
  return tgt_pt, tgt_dir

@lru_cache(maxsize=None)
def all_outlets(room_dict, room_code):
  recurse_map = room_dict[room_code][0]
  def get_edges(recurse_map):
    W = [((0, y), "W") for y in range(0, recurse_map.max_y())]
    E = [((recurse_map.max_x()-1, y), "E") for y in range(0, recurse_map.max_y())]
    S = [((x, recurse_map.max_y()-1), "S") for x in range(0, recurse_map.max_x())]
    N = [(((x, 0), "N")) for x in range(0, recurse_map.max_x())]
    return W + E + S + N


  def bfs_from_pt(room_dict, room_code, start_state):
    queue = [start_state]; map = room_dict[room_code][0]
    from_edges = {}
    seen = set()
    while queue:
      # print(f"start_state q {start_state} {queue}")
      state = (src_loc, src_dir) = queue.pop()
      seen.add((src_loc, src_dir))
      oppo_state = opposite(map, state)
      if oppo_state and not oppo_state in seen: 
        print(f'enqueueing {oppo_state}')
        from_edges[oppo_state] = (state, 1)
        queue.append(oppo_state)
      if state != start_state and state in get_edges(recurse_map):
        full_path = [(state, 0)] 
        while full_path[0] and full_path[0][0] != start_state:
          prev_state = full_path[0][0]
          print('building', prev_state, from_edges[prev_state])
          full_path.insert(0, from_edges[prev_state])
        yield full_path
      dirs = 'NSEW'
      for tgt_dir in [dir for dir in dirs if dir != src_dir]:
        if (src_loc, tgt_dir) in seen: continue
        # print(f"state, room_code, target_dir", state, room_code, tgt_dir)
        if (c := base_cost(room_dict[recurse_map.get(src_loc)][1],
                           src_dir, tgt_dir)) != -1:
          # enqueue the new state
          queue.append((src_loc, tgt_dir))
          print(f'inserting into from', (src_loc, tgt_dir), ((src_loc, src_dir), c))
          from_edges[(src_loc, tgt_dir)] = ((src_loc, src_dir), c)

  paths = {}

  # tmp for debugging
  for start in get_edges(recurse_map):
    if start[1] != 'W': continue
    if path_from := list(bfs_from_pt(room_dict, room_code, start)):
      print(f"found {list(path_from)[0]}")
      print(f"score {sum([item[1] for item in list(path_from)[0]])}")
      paths[start] = list(path_from)

  return
  # bfs from all starts in src_dir
  # state = (dir, x, y)
  for start in get_edges(recurse_map):
    if path_from := bfs_from_pt(room_dict, room_code, start):
      paths[start] = list(path_from)
  for start in paths:
    print(f"paths {start}")
    print(f"  ", paths[start])

def one(INPUT, simple=True):
  room_dict = parse_input(INPUT)
  # graph = nx.Graph()
  start_node = "T"
  depth = 1

  print('all outlets', all_outlets(room_dict, "T"))

  return
    
  if simple:
    c = cost(room_dict, "T", 1, "W", "E")

  out = 0
  return out

# def two(INPUT):
#   return 20261225




  # generate the connectivity graph for one level of recursion first
  # (W, N, E, S edge)
  # base grids always connect at the edges, so don't worry. strongly connect those. 
  # it is the internal connectivity to worry about

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "12")
  print(f'ANSWER: {p.run(one, 1)}')
  # print(f'ANSWER: {p.run(two, 0)}')


