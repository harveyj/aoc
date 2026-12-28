#!/usr/bin/env python3.15
import puzzle, re, library
from functools import lru_cache, partial
import math
import networkx as nx
from pprint import pp
from dataclasses import make_dataclass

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

from dataclasses import dataclass

@dataclass(frozen=True)
class State():
  """State for traversing a graph."""
  depth: int 
  code: str
  loc: tuple[int, int]
  dir: str

@dataclass(frozen=True)
class CostKey():
  """Key for looking up cost of traversing recurse graph $code at $depth."""
  depth: int 
  code: str
  src_dir: str
  dst_dir: str

def one(INPUT):
  room_dict = parse_input(INPUT)
  start_node = "T"
  target_depth = 8

  # stores all connections
  connection_cost: dict[tuple[CostKey, CostKey], int] = {}

  # build the dict of mundane connectivity
  depth = -1
  for code in room_dict:
    G = room_dict[code][BASE]
    for dir_1 in "WENS":
      for dir_2 in "WENS":
        if dir_1 == dir_2: continue
        if (cost := base_cost(G, dir_1, dir_2)) != -1:
          connection_cost[CostKey(depth, code, dir_1, dir_2)] = cost

  # connection_cost at $depth is the ways to traverse a given cell at that depth. 
  # -1 is mundane, 0 is recurse deployment, 1 is recurse with one recursion...
  graph = nx.Graph()
  pp(connection_cost)
  target_depth = 1
  for depth in range(0, target_depth):
    for code in room_dict:
      G = room_dict[code][RECURSE]
      # use connections at $depth-1 to create the graph for $depth
      for x in range(G.max_x()):
        for y in range(G.max_y()):
          lower_code = G.get((x, y))
          for dir_1 in "WENS":
            opp = opposite(G, (depth, (x, y), dir_1))
            if opp:
              _, opp_pt, opp_dir = opp
              graph.add_edge(State(depth, code, (x, y), dir_1),
                            State(depth, code, opp_pt, opp_dir), weight=1)
            for dir_2 in "WENS":
              cost_key = CostKey(depth-1, lower_code, dir_1, dir_2)
              if cost_key in connection_cost:
                graph.add_edge(State(depth, code, (x, y), dir_1),
                              State(depth, code, (x, y), dir_2),
                              weight=connection_cost[cost_key])
                if code == 'T':
                  print(f"edge {State(depth, code, (x, y), dir_1), State(depth, code, (x, y), dir_2)=}")
                  print(f"{cost_key, connection_cost[cost_key]=}")
      # at this point graph has the edges not the costs
      # you have the full connectivity graph for d=depth
      # now you can generate the cost of traversing the whole recurse grid at d=depth
      # this is the same as the cost of traversing *one cell* at d=depth+1
      # if there is a path, add to connection_cost at $depth
      for start_loc, start_dir in zip(wens(G), "WENS"):
        prior_start_code = G.get(start_loc)
        for end_loc, end_dir in zip(wens(G), "WENS"):
          prior_end_code = G.get(end_loc)
          start = State(depth, prior_start_code, start_loc, start_dir)
          end = State(depth, prior_end_code, end_loc, end_dir)
          if start == end: continue
          try: 
            dist, path = nx.single_source_dijkstra(graph, start, target=end, weight="weight")
            # print(f"{lower_start, lower_end, dist=}")
            print(f"{CostKey(depth, code, start_dir, end_dir), dist=}")
            connection_cost[CostKey(depth, code, start_dir, end_dir)] = dist
          except (nx.NetworkXNoPath, nx.NodeNotFound) as e: 
            print(e)
            pass
  

    print(f"cost after {depth=}")
    pp({(k, v) for k, v in connection_cost.items() if k.depth==depth})
    # print(f'{graph.edges([State(depth, "T", (0,2), "W")], data=True)=}')

  print("** reached end")
  # for node, attrs in graph.nodes(data=True):
    # print([(u, v, graph.get_edge_data(u, v)) for u, v in graph.edges(node)])
  # print(connection_cost[((0, 'T', 'W'), (0, 'T', 'E'))])
  # print(graph.get_edge_data(State(0, 'T', (0, 2), 'W'), State(0, 'T', (4, 2), 'E')))
  return connection_cost[(CostKey(target_depth-1, start_node, 'W', 'E'))]


# def two(INPUT):
#   return 20261225

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "12")
  print(f'ANSWER: {p.run(one, 0)}')
  # print(f'ANSWER: {p.run(two, 0)}')


