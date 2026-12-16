#!/usr/bin/env python3
from functools import lru_cache
import puzzle, library
import bisect

def parse_input(INPUT):
  return INPUT[0].split()[1], library.ints(INPUT[1])[0], library.ints(INPUT[2])[0]

def one_naive(INPUT):
  seed, loc, length = parse_input(INPUT)
  print(seed, loc, length)
  seed = list(seed)
  i = 1
  while len(seed) < loc + length:
    clip = seed[i-1:i+i-1]
    clip.reverse()
    seed += clip
    print(''.join(seed))
    i += 1
  print(f"{i-1} at {loc+length}")
  return ''.join(seed[loc-1:loc+length-1])

def one(INPUT, two=False):
  @lru_cache(maxsize=None)
  # n is the character we are trying to find. 
  # return value is the source index in the original string
  # ranges are "the ith iteration generates a string this long"
  def find_base(n, ranges):
    # base case, we know the index in the original string!
    if n <= ranges[0]: return n
    i = bisect.bisect_left(ranges, n)
    # print(f"found {n} at {i}th iter")
    n_offset = n - ranges[i-1] - 1 # todo why exactly this -1
    # print(f"found n_offset: {n_offset}")
    # -1 because this is the i of the *previous* iteration
    next_val = 2 * (i - 1) - n_offset
    # print(f"next val: {next_val}")
    return find_base(next_val, ranges)
        
  seed, loc, length = parse_input(INPUT)
  if two: loc += 100000000000000
  generated = len(seed) - 1
  ranges = [generated]
  i = 1
  while generated < loc + length:
    generated += i
    ranges.append(generated)
    i += 1

  out = []
  # ugh arbitrary -1 to shift between the 1-based and 0-based indexing
  for i in range(loc-1, loc+length-1):
    out.append(seed[find_base(i, tuple(ranges))])
  return "".join(out)

two = lambda INPUT: one(INPUT, two=True)
if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "8")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')

# dceacbed

# hnnrsmtrnbhrpsmh

# abcdeacbedccaed
# abcdeacbedccaed