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




## capen

# STAR TWO

from copy import deepcopy
import library

# Grid symbols
OBS = '#'
DMG = '.'
VER = '|'
HOR = '-'
SE = 'F'
SW = '7'
NW = 'J'
NE = 'L'

CONNECTED_TRACES = {VER, HOR, SE, SW, NW, NE}

DIFFS = {(0,1), (0,-1), (1,0), (-1,0)}

TRACE_TO_DIFFS = {
  OBS: {},
  VER: {(0,1), (0,-1)},
  HOR: {(1,0), (-1,0)},
  SE: {(1,0), (0,1)},
  SW: {(-1,0), (0,1)},
  NW: {(-1,0), (0,-1)},
  NE: {(1,0), (0,-1)},
}

TRACE_TO_SCORE = {
  VER: 2,
  HOR: 3,
  SE: 5,
  SW: 7,
  NE: 11,
  NW: 13,
}

# Overlay ids.
MUST_OVERLAY = "mustOverlay"  # Set of diffs that this position MUST connect to.
CANT_OVERLAY = "cantOverlay"  # Set of diffs that this position CANNOT connect to.


def mustConnect(grid, pos, diff):
  '''Returns true if the given pos must connect to pos+diff'''
  symbol = grid.get(pos)
  if symbol == None:
    return False

  # Check if diff is out of bounds.
  there = library.addPos(pos, diff)
  if grid.get(there) == None:
    return False

  if (diffs := TRACE_TO_DIFFS.get(symbol, {})):
    return diff in diffs


def cantConnect(grid, pos, diff):
  '''Returns true if the given pos cannot connect to pos+diff'''
  symbol = grid.get(pos)
  if symbol in (OBS, None):
    return True

  # Check if diff is out of bounds.
  there = library.addPos(pos, diff)
  if grid.get(there) == None:
    return True

  if (diffs := TRACE_TO_DIFFS.get(symbol, {})):
    return diff not in diffs


def determineTrace(musts, cants):
  '''Returns the trace that the given list of musts and cants force.'''
  if len(musts) == 2:
    for trace, diffs in TRACE_TO_DIFFS.items():
      if musts == diffs:
        return trace

  if len(cants) == 2:
    inferredDiffs = DIFFS - cants
    for trace, diffs in TRACE_TO_DIFFS.items():
      if inferredDiffs == diffs:
        return trace

  raise ValueError(f"Could not determine trace for musts {musts} and cants {cants}")


def logic(givenGrid):
  '''Returns a copy of the given grid with as many damaged traces updated to be
  their forced-by-connection-logic types as possible.  Resolves no ambiguities.
  '''
  grid = deepcopy(givenGrid)
  finalizedPositions = set()  # Remember positions that we can't learn more from.

  def finalize(pos):
    '''Finalizes grid and overlay impacts for the given position.  Assumes that
    given position has been determined.
    '''
    symbol = grid.get(pos)
    musts = TRACE_TO_DIFFS.get(symbol)
    grid.setOverlay(MUST_OVERLAY, pos, musts)
    grid.setOverlay(CANT_OVERLAY, pos, DIFFS.difference(musts))
    finalizedPositions.add(pos)

  madeAnyChanges = True
  while madeAnyChanges:
    madeAnyChanges = False

    for pos in grid.positions():
      if pos in finalizedPositions:
        continue

      symbol = grid.get(pos)
      if symbol is not DMG:
        finalize(pos)
        continue

      for diff in DIFFS:
        neighborPos = library.addPos(pos, diff)
        oppDiff = tuple(-1 * x for x in diff)

        if mustConnect(grid, neighborPos, oppDiff):
          if diff not in (musts := grid.getOverlay(MUST_OVERLAY).get(pos, set())):
            musts.add(diff)
            grid.setOverlay(MUST_OVERLAY, pos, musts)
            madeAnyChanges = True

        if cantConnect(grid, neighborPos, oppDiff):
          if diff not in (cants := grid.getOverlay(CANT_OVERLAY).get(pos, set())):
            cants.add(diff)
            grid.setOverlay(CANT_OVERLAY, pos, cants)
            madeAnyChanges = True

      musts = grid.getOverlay(MUST_OVERLAY).get(pos, set())
      cants = grid.getOverlay(CANT_OVERLAY).get(pos, set())
      if (len(musts) == 2 or len(cants) == 2):
        symbol = determineTrace(musts, cants)
        grid.set(pos, symbol)
        finalize(pos)
        madeAnyChanges = True

  return grid


def getCost(grid):
  '''Returns time required to print the given grid.'''
  score = 0
  for pos in grid.positions():
    x, y = pos
    symbol = grid.get(pos)
    if symbol in TRACE_TO_SCORE:
      symbolScore = TRACE_TO_SCORE[symbol]
      score += symbolScore * (1 + (1000*x) + y)
  return score


def getNextPositions(grid, pos, last):
  '''Returns the set of next positions to consider when following a trace from
  the last position to reach the current position. If last is None, no
  direction is specified, so we just select one of the connected areas.

  Returns an empty set if the current position doesn't point anywhere.
  '''
  sym = grid.get(pos)
  if sym not in CONNECTED_TRACES:
    return set()

  diffs = TRACE_TO_DIFFS.get(sym, set())
  lastDiff = set() if last == None else {library.posDiff(last, pos)}
  nextDiffs = diffs.difference(lastDiff)
  return [library.addPos(pos, nextDiff) for nextDiff in nextDiffs]


def hasBadSubcircuit(givenGrid: library.Grid):
  '''Returns True if the given grid contains any completed circuit that doesn't
  also connect to every trace on the board.
  '''
  # This is about finding circumstances in which we return True.
  # If we find one, we return True and stop. Otherwise, end loop and say False.
  # A bad subcircuit is one where you can follow it all along itself and reach
  #   the position you started at without also hitting every trace on the board
  # The thing to look out for is a completed circuit that actually hits every
  #   position on the board, since that's actually a success.
  # So how do we tell these apart?
  # If we track the length of a given sub-circuit and find that it's equal to
  #   the number of non-obstructions on the grid, then that's a sign of success
  # We can also note that if the grid has _any_ damaged traces, then it cannot
  #   possibly be a subcircuit that hits the whole board.
  # 0) Determine a unique ID. (increment an int)
  # 1) Find a start position, and mark it as the ID.
  # 2) Get its next position(s).
  # 3) In a loop, follow the next positions and mark each one the ID.
  # 4) If the loop reaches a spot that is already this ID
  #       _and_ NOT `gridIsFilled`, then return True.
  # 5) If the loop reaches a damaged trace, stop considering it.

  # 6) If done considering things, one of two things happens:
  #   - First check where you would start next.
  #   - If you can't find somewhere to start next and id is still 0, then you win!
  #   - If you CAN find somewhere to start next, then increment the id and start over
  #     with that guy.

  grid = deepcopy(givenGrid)
  id = 0
  start = grid.findAny(CONNECTED_TRACES)
  while start:

    hereAndLastToConsider = [(start, None)]
    while hereAndLastToConsider:
      here, last = hereAndLastToConsider.pop(0)
      nextPositions = getNextPositions(grid, here, last)
      grid.set(here, id)

      for nextPosition in nextPositions:
        nextSym = grid.get(nextPosition)
        if nextSym in CONNECTED_TRACES:
          hereAndLastToConsider.append((nextPosition, here))
        elif nextSym is DMG:
          continue
        elif nextSym == id:
          print(f"Encountered my ID again while going {last}->{here}->{nextPosition}")
          # TODO: I should consider if symbol being '7' is going to bork this.
          if id > 0:
            return True
          elif id == 0 and grid.findAny(CONNECTED_TRACES):
            return True
          else:
            # Grid is fully accounted for and we're still on the first circuit.
            return False
        else:
          raise ValueError(f"Encountered very unexpected symbol {nextSym} while considering {last}->{here}->{nextPosition}")

    id += 1
    start = grid.findAny(CONNECTED_TRACES)

  return False


def getCandidateTraces(musts, cants):
  '''Returns all qualifiying traces that include every diff in the given musts
  and include none of the diffs in the given cants.
  '''
  candidates = []
  for trace, diffs in TRACE_TO_DIFFS.items():
    if all(must in diffs for must in musts) and not any(cant in diffs for cant in cants):
      candidates.append(trace)
  return candidates


def getUniqueGrid(grid: library.Grid, depth=0):
  '''Determines and returns the unique grid that matches the given grid but
  replaces all damaged traces and still forms one completed circuit.

  Returns None if there is no such possible grid given the constraints.
  '''
  indent = ''.join(" " for _ in range(depth))
  # Find the best (or just next) DMG candidate to consider possibilities for.
  dmgPositions = grid.findAll(DMG)

  # Consider the most-constrained spots first.
  sortedDmgPositions = sorted(dmgPositions,
                              key=lambda pos: len(grid.getOverlay(MUST_OVERLAY).get(pos, []))
                                            + len(grid.getOverlay(CANT_OVERLAY).get(pos, [])),
                              reverse=True)

  for dmgPos in sortedDmgPositions:
    musts = grid.getOverlay(MUST_OVERLAY).get(dmgPos, set())
    cants = grid.getOverlay(CANT_OVERLAY).get(dmgPos, set())
    for candidate in getCandidateTraces(musts, cants):
      print(f"{indent}Suggesting {candidate} at {dmgPos}")
      candidateGrid = deepcopy(grid)
      candidateGrid.set(dmgPos, candidate)
      logickedCandidateGrid = logic(candidateGrid)

      if hasBadSubcircuit(logickedCandidateGrid):
        print(f"{indent}Discarding for bad subscircuit.")
        continue
      elif not logickedCandidateGrid.find(DMG):
        print(f"{indent}Returning finished grid.")
        return logickedCandidateGrid
      else:
        print(f"{indent}It's possible...  Considering the next level.")
        nextGridDown = getUniqueGrid(logickedCandidateGrid, depth=depth+1)
        if nextGridDown == None:
          print(f"{indent}Next level was bad, I'm trying the next idea.")
          continue
        else:
          print(f"{indent}Eureka!?")
          return nextGridDown

    # No candidates worked!  That means this is impossible!
    print(f"{indent}Found no candidates for this grid!")
    return None

  # if you've reached this point, then no candidates work
  return None



def main():
  input = library.getInput(9)
  startGrid = library.Grid(fromInput=input)
  print(f"I'm starting with this grid:")
  startGrid.print()

  grid = logic(startGrid)
  print(f"Logicked it out to here before trying to find a unique answer:")
  grid.print()
  finalGrid = getUniqueGrid(grid)

  cost = getCost(finalGrid)
  print(f"Final grid costs {cost} to print.")


main()