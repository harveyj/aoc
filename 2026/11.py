#!/usr/bin/env python3
import puzzle, re

def python(INPUT):
  for i, l in enumerate(INPUT):
    if 'if' in l: INPUT[i] += ' else acc'

def evaluate(INPUT, val):
  namespace = {"acc": val}
  for l in INPUT: exec(l, namespace)
  return namespace["acc"]

def one(INPUT):
  python(INPUT)
  return evaluate(INPUT, 2026)

def two(INPUT):
  parsed = []
  codes = range(4); SUBIF, ADDIF, SUB, ADD = codes
  patterns = [r"acc = (\d+) - acc if acc (.) (-?\d+)",
              r"acc = acc \+ (-?\d+) if acc (.) (-?\d+)", 
              r"acc = (-?\d+) - acc",
              r"acc = acc \+ (-?\d+)"]
  for l in INPUT:
    for code, pat in zip(codes, patterns):
      if match := re.match(pat, l):
        parsed.append((code, match.groups()))
        break
    else: print("ERROR", l)
  parsed.reverse()
  # the set of vals that will yield 2026 if you run the rest of the program
  possible = [2026]
  for op, vals in parsed: 
    print(op, vals)
    new_possible = []
    for p_val in possible:
      if op == ADD: new_possible.append(p_val - int(vals[0]))
      elif op == SUB: new_possible.append(int(vals[0]) - p_val)
      elif op == SUBIF:
          # if p_val doesn't trigger the if, pass it through
          # print(p_val, vals[2])
          if (vals[1] == "<" and p_val >= int(vals[2]) or
            vals[1] == ">" and p_val <= int(vals[2])): 
            new_possible.append(p_val)
          #... if the unwound value triggers the if, pass that through 
          unwound = int(vals[0]) - p_val
          # print('unwound', unwound)
          if (vals[1] == "<" and unwound < int(vals[2]) or
              vals[1] == ">" and unwound > int(vals[2])):
            new_possible.append(unwound)
      elif op == ADDIF:
          # if p_val doesn't trigger the if, pass it through
          if (vals[1] == "<" and p_val >= int(vals[2]) or
            vals[1] == ">" and p_val <= int(vals[2])): 
            new_possible.append(p_val)
          #... if the unwound value triggers the if, pass that through 
          unwound = p_val - int(vals[0])
          if (vals[1] == "<" and unwound < int(vals[2]) or
              vals[1] == ">" and unwound > int(vals[2])):
            new_possible.append(unwound)
    possible = new_possible
    print(len(possible))
  return len(possible)
 
if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "11")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
