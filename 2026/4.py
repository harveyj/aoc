#!/usr/bin/env python3
import puzzle, re, library
from collections import defaultdict

def one(INPUT):
  def valid_repeat(l, seq_len):
    vals = list('?' * seq_len)
    for i, c in enumerate(l):
      vals_i = vals[i % seq_len] 
      if vals_i != '?' and vals_i != c and c != '?':
        # print(seq_len, i, vals_i, c)
        return False
      if c != '?': vals[i % seq_len] = c
    return True

  out = 0
  for l in INPUT:
    for seq_len in range(1, 50):
      if valid_repeat(l, seq_len):
        print(l, seq_len)
        out += seq_len
        break
  return out

def two(INPUT):
  # invals = parse_input(INPUT)
  out = 0
  return out

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "4")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
