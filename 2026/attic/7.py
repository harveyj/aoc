#!/usr/bin/env python3
import puzzle, re, library
import networkx as nx

AT, BW, FR, = range(3)

def parse_input(INPUT):
  def parse_line(l):
    fr_mat = re.match(r"(\w+) is (.(?:\d+)),(.(?:\d+)) from (\w+)", l)
    if fr_mat:
      return (FR, fr_mat.group(1), fr_mat.group(4), (int(fr_mat.group(2)), int(fr_mat.group(3))))
    bw_mat = re.match(r"(\w+) is between (\w+) and (\w+)", l)
    if bw_mat:
      return (BW, bw_mat.group(1), bw_mat.group(2), bw_mat.group(3))
    at_mat = re.match(r"(\w+) is at (\d+),(\d+)", l)
    if at_mat:
      return (AT, at_mat.group(1), (int(at_mat.group(2)), int(at_mat.group(3))))
    return None
  return [parse_line(l) for l in INPUT]

def one(INPUT):
  invals = parse_input(INPUT)
  locs = {}
  dirs = {inst[1]: inst for inst in invals}
  G = nx.DiGraph()
  for inst in invals:
    print(inst)
    if inst[0] == AT:
      locs[inst[1]] = int(inst[2][0]), int(inst[2][1])
    if inst[0] == FR:
      G.add_edge(inst[2], inst[1])
    if inst[0] == BW:
      G.add_edge(inst[2], inst[1])
      G.add_edge(inst[3], inst[1])
  print('**topo')
  for node in nx.topological_sort(G):
    if not node in dirs: 
      print('SKIPPED', node)
      continue
    inst = dirs[node]
    if inst[0] == AT: continue # locs already set in the parser phase
    elif inst[0] == FR: 
      if inst[2] not in locs: continue # irrelevant instruction
      locs[inst[1]] = library.pt_add(inst[3], locs[inst[2]])
    elif inst[0] == BW: 
      if inst[2] not in locs or inst[3] not in locs: continue # irrelevant instruction
      added = library.pt_add(locs[inst[3]], locs[inst[2]])
      locs[inst[1]] = added[0] // 2, added[1] // 2
  print(locs)
  return locs['SHOVEL']
  # not (11866, 13526)

def two(INPUT):
  invals = parse_input(INPUT)
  out = 0
  return out

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "7")
  print(f'ANSWER: {p.run(one, 1)}')
  print(f'ANSWER: {p.run(two, 0)}')
