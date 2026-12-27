#!/usr/bin/env python3.15
import puzzle, re, library
from functools import lru_cache, partial
import math
import networkx as nx

RECURSE, BASE = range(2)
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

# input is a start state, return all reachable points
def opposite(G, state):
  opposite_dict = dict(zip('WENS', zip('EWSN', [(-1, 0), (1, 0), (0, -1), (0, 1)])))
  depth, src_pt, src_dir = state
  tgt_dir, delta = opposite_dict[src_dir]
  tgt_pt = library.pt_add(src_pt, delta)
  if G.get(tgt_pt, default="#") == "#": return None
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

def wens(G):
  W = (0, G.max_y() // 2)
  E = (G.max_x() - 1, G.max_y() // 2)
  N = (G.max_x() // 2, 0)
  S = (G.max_x() // 2, G.max_y() - 1)
  return (W, E, N, S)

@lru_cache(maxsize=None)
def base_cost(G, src_dir, tgt_dir):
  def neighbors(G, state):
    return [loc for loc, val in G.neighbors_kv(state, '#') if val != '#']
  W, E, N, S = wens(G)
  G.overlays = {E: 'E', W: "W", N: "N", S: "S"}
  G.set(E, 'E'); G.set(N, 'N'); G.set(W, 'W'); G.set(S, 'S')
  src_loc = G.detect(src_dir)[0]
  tgt_loc = G.detect(tgt_dir)[0]
  # override h to do simple dfs
  res = library.a_star_lazy(src_loc, tgt_loc, lambda a: 0, partial(neighbors, G),
                            debug=False)
  # -1 because we want the hops, not the path - fencepost issue
  if res != None: return len(res) - 1
  else: return -1

def one(INPUT):
  room_dict = parse_input(INPUT)
  start_node = "T"
  depth = 8
  map_size = room_dict[start_node][0].max_x()

  # build the dict of mundane connectivity
  connection_cost = {}
  depth = -1
  for code in room_dict:
    G = room_dict[code][BASE]
    for dir_1 in "WENS":
      for dir_2 in "WENS":
        if dir_1 == dir_2: continue
        if (cost := base_cost(G, dir_1, dir_2)) != -1:
          connection_cost[(depth, code, dir_1), (depth, code, dir_2)] = cost

  print(connection_cost)
  # use the mundane graph to build the depth=0 cost graph
  graph = nx.Graph()
  depth = 0
  for code in room_dict:
    G = room_dict[code][RECURSE]
    for x in range(G.max_x()):
      for y in range(G.max_y()):
        lower_code = G.get((x, y))
        for dir_1 in "WENS":
          opp = opposite(G, (depth, (x, y), dir_1))
          if opp:
            _, opp_pt, opp_dir = opp
            graph.add_edge((depth, code, x, y, dir_1),
                          (depth, code, *opp_pt, opp_dir), weight=1)
          for dir_2 in "WENS":
            src_state, tgt_state = (depth-1, lower_code, dir_1), (depth-1, lower_code, dir_2)
            if (src_state, tgt_state) in connection_cost:
              graph.add_edge((depth, code, x, y, dir_1),
                             (depth, code, x, y, dir_2),
                              weight=connection_cost[(src_state, tgt_state)])
              # print(f"start, end, dist", src_state, tgt_state, connection_cost[(src_state, tgt_state)])
  print(graph)
  # search over the depth=1 cost graph to find the paths
  for depth in range(1, 2):
    next_level_graph = nx.Graph()
    depth = 1
    all_paths = {}
    for code in room_dict:
      G = room_dict[code][RECURSE]
      for start_loc, start_dir in zip(wens(G), "WENS"):
        prior_start_code = G.get(start_loc)
        for end_loc, end_dir in zip(wens(G), "WENS"):
          prior_end_code = G.get(end_loc)
          start_state = (depth - 1, prior_start_code, *start_loc, start_dir)
          end_state = (depth - 1, prior_end_code, *end_loc, end_dir)
          if start_state == end_state: continue
          try: 
            dist, path = nx.single_source_dijkstra(graph, start_state, target=end_state, weight="weight")
            # print('path', path)
            all_paths[(start_state, end_state)] = path
            # print(f"start, end, dist", start_state, end_state, dist)
            next_level_graph.add_edge(start_state, end_state, weight=dist)
          except (nx.NetworkXNoPath, nx.NodeNotFound): pass
    graph = next_level_graph
    graph = nx.Graph()
    for code in room_dict:
      G = room_dict[code][RECURSE]
      for x in range(G.max_x()):
        for y in range(G.max_y()):
          lower_code = G.get((x, y))
          for dir_1 in "WENS":
            opp = opposite(G, (depth, (x, y), dir_1))
            if opp:
              _, opp_pt, opp_dir = opp
              graph.add_edge((depth, code, x, y, dir_1),
                            (depth, code, *opp_pt, opp_dir), weight=1)
            for dir_2 in "WENS":
              src_state, tgt_state = (depth-1, lower_code, dir_1), (depth-1, lower_code, dir_2)
              if (src_state, tgt_state) in connection_cost:
                graph.add_edge((depth, code, x, y, dir_1),
                              (depth, code, x, y, dir_2),
                                weight=connection_cost[(src_state, tgt_state)])
                # print(f"start, end, dist", src_state, tgt_state, connection_cost[(src_state, tgt_state)])

  print("**")
  # for node in next_level_graph: print(node)
  print( all_paths[(0, 'T', 0, 2, 'W'), (0, 'T', 4, 2, 'E')])
  print(next_level_graph.get_edge_data((0, 'T', 0, 2, 'W'), (0, 'T', 4, 2, 'E')))
  return
  # calculate the "mundane" connectivity
  # dict has key: (-1, room_key, dir_1, dir_2)
  #   val {cost to get from dir_1 to dir_2 in room_key}
  # 
  # use mundane connectivity to determine n=1 expansions
  # next-dict has key (0, room_key, dir_1, dir_2)
  #   val is {cost to get from dir_1 to dir_2 in room_key}
  # 
  # 
  # 
  #     


# def two(INPUT):
#   return 20261225

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "12")
  print(f'ANSWER: {p.run(one, 1)}')
  # print(f'ANSWER: {p.run(two, 0)}')


