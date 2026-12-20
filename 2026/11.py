#!/usr/bin/env python3
import puzzle, re
import math
from collections import Counter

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

class Range:
  def __init__(self, left, right):
    self.left = left
    self.right = right
  def __repr__(self):
    return f"[{self.left} {self.right})"
  def __hash__(self):
    return hash((self.left, self.right))
  def __eq__(self, other):
    if not other: return False
    return self.left == other.left and self.right == other.right
  def add_oper(self, x):
    return Range(self.left + x, self.right + x)
  def sub_oper(self, x): # gotta swap values
    return Range(x - self.right, x - self.left)
  def contains(self, x):
    return self.left <= x <= self.right

def parse(INPUT):
  parsed = []
  patterns = [r"acc = (-?\d+) - acc if acc (.) (-?\d+)",
              r"acc = acc \+ (-?\d+) if acc (.) (-?\d+)", 
              r"acc = (-?\d+) - acc",
              r"acc = acc \+ (-?\d+)"]
  codes = range(4);
  for l in INPUT:
    for code, pat in zip(codes, patterns):
      if match := re.match(pat, l):
        parsed.append((code, match.groups()))
        break
    else: print("ERROR parsing - do you have a newline", l)
  return parsed

def two(INPUT):
  parsed = parse(INPUT)
  codes = range(4); SUBIF, ADDIF, SUB, ADD = codes 
  
  counter = Counter()
  counter[Range(-math.inf, math.inf)] = 1
  for op, vals in parsed:
    print(op, vals)
    const = int(vals[0])
    new_counter = Counter()
    for rng, count in counter.items():
      # print(rng, count)
      if op == ADD: 
        new_counter[rng.add_oper(const)] += count
      elif op == SUB: 
        new_counter[rng.sub_oper(const)] += count
      elif op in [ADDIF, SUBIF]: 
        split_val = int(vals[2])
        true_range, false_range = None, None
        if vals[1] == '>':
          if rng.right > split_val:
            true_range = Range(max(rng.left, split_val+1), rng.right)
          if rng.left <= split_val:
            false_range = Range(rng.left, min(rng.right, split_val))
        elif vals[1] == '<':
          if rng.left < split_val:
            true_range = Range(rng.left, min(rng.right, split_val-1))
          if rng.right >= split_val:
            false_range = Range(max(rng.left, split_val), rng.right)
        else: print("ERROR")

        if true_range != None and op == ADDIF:
          new_counter[true_range.add_oper(const)] += count
        elif true_range != None and op == SUBIF:
          new_counter[true_range.sub_oper(const)] += count
        if false_range != None: 
           new_counter[false_range] += count
        # print("post shift", true_range, false_range)
    counter = new_counter
  print("final", counter)
  return sum([c for r, c in counter.items() if r.contains(2026)])

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "11")
  # print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
