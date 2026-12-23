#!/usr/bin/env python3.15
import puzzle, re, library
from functools import lru_cache, partial
import math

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
  # -1 because we want the hops, not the path - fencepost issue
  if res != None: return len(res) - 1
  else: return -1

# input is a start state, return all reachable points
def opposite(room, state):
  opposite_dict = dict(zip('WENS', zip('EWSN', [(-1, 0), (1, 0), (0, -1), (0, 1)])))
  depth, src_pt, src_dir = state
  tgt_dir, delta = opposite_dict[src_dir]
  tgt_pt = library.pt_add(src_pt, delta)
  if room.get(tgt_pt, default="#") == "#": return None
  return depth, tgt_pt, tgt_dir

@lru_cache(maxsize=None)
def get_edges(recurse_map, depth):
  W = [(depth, (0, y), "W") for y in range(0, recurse_map.max_y())]
  E = [(depth, (recurse_map.max_x()-1, y), "E") for y in range(0, recurse_map.max_y())]
  S = [(depth, (x, recurse_map.max_y()-1), "S") for x in range(0, recurse_map.max_x())]
  N = [(depth, (x, 0), "N") for x in range(0, recurse_map.max_x())]
  return W + E + S + N

@lru_cache(maxsize=None)
def get_edges_filtered(recurse_map, dir, depth):
  return [e for e in get_edges(recurse_map, depth) if e[2] == dir]

@lru_cache(maxsize=None)
def find_path_cost(room_dict, room_code, start_dir, tgt_dir, map_size, depth = 1):
  recurse_map = room_dict[room_code][0]

  def h(tgt_x, map_width, depth, state):
    depth, src_loc, src_dir = state
    maps_away = tgt_x - src_loc[0]
    return maps_away * (map_width ** depth)
  def neighbors(map, depth, state):
    depth, src_loc, src_dir = state
    if opp := opposite(map, state): yield opp
    dirs = 'NSEW'
    for tgt_dir in [dir for dir in dirs if dir != src_dir]:
      yield (depth, src_loc, tgt_dir)
  def cost_fn(state, new_state):
    depth, loc_1, dir_1 = state; depth, loc_2, dir_2 = new_state
    if loc_1 != loc_2: return 1 # only happens with abutting grids, always a direct connection
    if depth == 0:
      if (c := base_cost(room_dict[recurse_map.get(loc_1)][1], dir_1, dir_2)) != -1:
        return c
    else:
      # print(f"fpc {state, new_state, room_code, room_dict[recurse_map.get(loc_1)][1], find_path_cost(room_dict, room_code, dir_1, dir_2, depth=depth-1)}")
      if path_cost := find_path_cost(room_dict, recurse_map.get(loc_1), dir_1, dir_2, map_size, depth=depth-1):
        return path_cost
    return math.inf

  # print("blah", recurse_map, depth)
  for start in get_edges_filtered(recurse_map, start_dir, depth):
    goal_fn = lambda state: state in get_edges_filtered(recurse_map, tgt_dir, depth)
    neighbors_bound = partial(neighbors, recurse_map, depth)
    h_bound = partial(h, recurse_map.max_x(), map_size, depth)
    res = library.a_star_lazy(start, None, h_bound, neighbors_bound, cost_fn=cost_fn, goal_fn=goal_fn, debug=False)
    if res: 
      return sum([cost_fn(p1, p2) for p1, p2 in zip(res, res[1:])])

def one(INPUT):
  room_dict = parse_input(INPUT)
  start_node = "T"
  depth = 8
  map_size = room_dict[start_node][0].max_x()
  return find_path_cost(room_dict, start_node, "W", "E", map_size, depth=depth)

# def two(INPUT):
#   return 20261225

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "12")
  print(f'ANSWER: {p.run(one, 0)}')
  # print(f'ANSWER: {p.run(two, 0)}')


