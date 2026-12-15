#!/usr/bin/env python3
import puzzle, re, library
from collections import defaultdict
import networkx as nx

def parse_line(line):
  match = library.ints(line)
  match[1] = abs(match[1])
  return match[0], match[1:]

def one(INPUT):
  def all_dists(G, src):
    queue = [src]
    dists = {src: 0}
    while queue:
      next = queue.pop(0)
      dist = dists.get(next)
      for src, tgt in G.edges(next):
        if tgt not in dists:
          dists[tgt] = dist + 1
          queue.append(tgt)
    return dists

  invals = [parse_line(line) for line in INPUT]
  G = nx.Graph()
  for src, tgts in invals:
    for tgt in tgts: G.add_edge(src, tgt)
  corners = []
  for node in G: 
    if G.degree(node) == 2: corners.append(node)
  dists = [all_dists(G, c) for c in corners]
  min_dists = {}
  for node in G:
    min_dists[node] = min([dist[node] for dist in dists])
  return max(min_dists.items(), key=lambda a: a[1])

def two(INPUT):
  invals = [parse_line(line) for line in INPUT]
  G = nx.Graph()
  for src, tgts in invals:
    for tgt in tgts: G.add_edge(src, tgt)
  corners = []
  for node in G: 
    if G.degree(node) == 2: corners.append(node)
  seen = set([corners[0]])
  next = corners[0]
  coords = {(0, 0): next}
  x = 0
  while True:
    x += 1
    next_candidates = [node for node in G.neighbors(next) if G.degree(node) in [2, 3] and node not in seen]
    next = next_candidates[0]
    seen.add(next_candidates[0])
    coords[(x, 0)] = next
    if G.degree(next) == 2: break
  max_x = x
  found_end = False
  y = 0
  while not found_end:
    y += 1
    for x in range(0, max_x+1):
      above = coords[(x, y-1)]
      tgt = [node for node in G.neighbors(above) if node not in seen]
      if not tgt: print('ERROR', (x, y), above, list(G.neighbors(above)))
      tgt = tgt[0]
      if G.degree(tgt) == 2: found_end = True
      seen.add(tgt)
      coords[(x, y)] = tgt
  id_coord = {v:k for k, v in coords.items()}
  d_12_0 = id_coord[1][0] - id_coord[2][0]
  d_12_1 = id_coord[1][1] - id_coord[2][1]
  if d_12_1 == abs(18): flip_xy = True
  flip_0 = d_12_0 < 0
  flip_1 = d_12_1 > 0
  if flip_xy: 
    coords = {(k[1], k[0]): v for k, v in coords.items()}
    id_coord = {v:k for k, v in coords.items()}
  if flip_0:
    coords = {(k[0]*-1, k[1]): v for k, v in coords.items()}
    id_coord = {v:k for k, v in coords.items()}
  if flip_1:
    coords = {(k[0], k[1]*-1): v for k, v in coords.items()}
    id_coord = {v:k for k, v in coords.items()}

  d_12_0 = id_coord[1][0] - id_coord[2][0]
  d_12_1 = id_coord[1][1] - id_coord[2][1]
  offset = 47 - id_coord[1][0],  30 - id_coord[1][1], 
  coords = {library.pt_add(offset, k): v for k, v in coords.items()}
  id_coord = {v:k for k, v in coords.items()}

  return id_coord[2026]

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "6")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
