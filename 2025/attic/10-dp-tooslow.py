#!/usr/bin/env python3
import puzzle, library
import networkx as nx
import itertools, functools

def parse_input(INPUT):
  for l in INPUT:
    chunks = tuple(l.split())
    tgt_lights, schematics_raw, joltage = chunks[0][1:-1], chunks[1:-1], library.ints(chunks[-1])
    buttons = tuple(tuple(library.ints(raw)) for raw in schematics_raw)
    yield tgt_lights, buttons, tuple(joltage)

def flip(c):
  return "#" if c == "." else "."

def one(INPUT):
  ans = 0
  for tgt_lights, buttons, _ in list(parse_input(INPUT)):
    G = nx.DiGraph()
    S = tuple('.'*len(tgt_lights))
    E = tuple(tgt_lights)
    for state in itertools.product('.#', repeat=len(tgt_lights)):
      for button in buttons:
        new_state = [flip(c) if i in button else c for i, c in enumerate(state)]
        G.add_edge(tuple(state), tuple(new_state))
    ans += (nx.shortest_path_length(G, S, E))
  return ans

def apply_button(button, joltage_left):
  return tuple(jolt - (1 if i in button else 0) for i, jolt in enumerate(joltage_left))

MAX = 10000000

@functools.lru_cache(maxsize=None)
def least_press(buttons, joltage_left):
  # print(joltage_left)
  if sum(joltage_left) == 0: return 0
  candidates = []
  for i, b in enumerate(buttons):
    new_jolt_left = apply_button(b, joltage_left)
    if -1 in new_jolt_left: candidates.append(MAX)
    else: candidates.append(least_press(buttons, new_jolt_left) + 1)
  return min(candidates)

# Functional but the search space is ~15B items per line of input
def two(INPUT):
  sequences = parse_input(INPUT)
  # for _, b, j in sequences:
  #   print(b, j, least_press(b, j))
  totals = [least_press(b, j) for _, b, j in sequences]
  return sum(totals)

if __name__ == '__main__':
  p = puzzle.Puzzle("2025", "10")
  # print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')