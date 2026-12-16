#!/usr/bin/env python3
import puzzle, library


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
def one(INPUT):
  G = library.Grid(raw='\n'.join(INPUT))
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
        print((x, y), outs)
        if sum(outs) == 2:
          G.set((x, y), outs_table[tuple(outs)])
          tainted = True
  print(G)
  return score(G)

def two(INPUT):
  out = 0
  return out



if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "9")
  print(f'ANSWER: {p.run(one, 3)}')
  print(f'ANSWER: {p.run(two, 0)}')
