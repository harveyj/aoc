#!/usr/bin/env python3
import puzzle, re
from bisect import bisect_left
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

class Interval:
  def __init__(self, left, right):
    self.left = left
    self.right = right
  def __hash__(self):
    return hash(self.left, self.right)
  def add_oper(self, x):
    self.left += x
    self.y += x
  def sub_oper(self, x): # gotta swap values
    self.left = x - self.right
    self.right = x - self.left
    
def two(INPUT):
  parsed = []

  codes = range(4); SUBIF, ADDIF, SUB, ADD = codes 
  code_names = ["SUBIF", "ADDIF", "SUB", "ADD"]
  patterns = [r"acc = (\d+) - acc if acc (.) (-?\d+)",
              r"acc = acc \+ (-?\d+) if acc (.) (-?\d+)", 
              r"acc = (-?\d+) - acc",
              r"acc = acc \+ (-?\d+)"]
  for l in INPUT:
    for code, pat in zip(codes, patterns):
      if match := re.match(pat, l):
        parsed.append((code, match.groups()))
        break
    else: print("ERROR parsing - do you have a newline", l)
  
  ranges = [(-math.inf, math.inf, 1)] # start, end, num possible ways to reach 
  # INVARIANT: no overlapping ranges
  def apply_add(ranges, val):
    return [(item[0] + val, item[1] + val, item[2]) for item in ranges]
  def apply_flip_add(ranges, val):
    # tricky! need to swap range endpoints
    # +1 because of half-open intervals sigh
    return [(-item[1] + val + 1, -item[0] + val + 1, item[2]) for item in ranges]

  def split_at(ranges, val):
    overlap_idx = bisect_left([r[1] for r in ranges], val)
    # split that range
    target_range = ranges[overlap_idx]
    orig_end = target_range[1]
    ranges[overlap_idx] = (target_range[0], val, target_range[2])
    ranges.insert(overlap_idx+1, (val, orig_end, target_range[2]))
    return ranges, overlap_idx

  print(split_at([(1, 4, 1)], 3))
  print(split_at([(-71, 0, 1)], -35))
  return
  for op, vals in parsed:
    print(code_names[op], vals)
    if op == ADD: ranges = apply_add(ranges, int(vals[0]))
    elif op == SUB: ranges = apply_flip_add(ranges, int(vals[0]))
    else:
      # find the range insertion point is in
      insert_val = int(vals[2])
      # less than splits a range into two where (r_0 (closed), lt_value(open)), (lt value (closed), r_1)
      # greater than (r_0 (closed), lt_value(open)+1), (lt value (closed)+1, r_1)
      insert_val += (1 if vals[1] == '>' else 0)
      ranges, overlap_idx = split_at(ranges, insert_val)
      # take all ranges to the left (<) or right (>)
      if vals[1] == '>': 
        keepers = ranges[:overlap_idx+1]
        changers = ranges[overlap_idx+1:]
      else: 
        changers = ranges[:overlap_idx+1]
        keepers = ranges[overlap_idx+1:]
      # apply op to them
      changers = apply_add(changers, int(vals[0])) if op == ADDIF else apply_flip_add(changers, int(vals[0]))
      # merge all ranges, where there are overlaps, eliminate them and sum the values
      merged_ranges = sorted(keepers+changers)
      i = 0
      print(f"raw pre-merge {merged_ranges}")
      while i < len(merged_ranges) - 1:
        r_0 = merged_ranges[i]
        r_1 = merged_ranges[i+1]
        if r_0[0] == r_0[1]:
          del merged_ranges[i]
        elif r_0[0] == r_1[0] and r_0[1] == r_1[1]:
          merged_ranges[i] = (r_0[0], r_0[1], r_0[2] + r_1[2])
          print('baleeted')
          del merged_ranges[i+1]
        elif r_1[0] < r_0[1]: # overlap bc r_1 start is before r_0 end
          del merged_ranges[i+1]
          # take all four points, sort them
          pts = sorted([r_0[0], r_0[1], r_1[0], r_1[1]])
          merged_ranges[i] = (pts[0], pts[1], r_0[2])
          # emit 0_1, 1_2 with values r_0[2], r_0[2] + r_1[2]
          if pts[1] != pts[2]: merged_ranges.insert(i+1, (pts[1], pts[2], r_0[2] + r_1[2]))
          # emit 2_3 with r_0[2] or r_1[2] depending on which goes further
          if pts[2] != pts[3]:  merged_ranges.insert(i+2, (pts[2], pts[3], r_0[2] if r_0[1] > r_1[1] else r_1[2]))
          print("mr", merged_ranges)
        else:
          i += 1
      print(f"after merge {merged_ranges}")
      ranges = merged_ranges
    ranges.sort()
  print(f"ranges {ranges}")
  return [r[2] for r in ranges if r[0] <= 2026 < r[1]][0]

# 3219262496256 too low
if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "11")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 3)}')
