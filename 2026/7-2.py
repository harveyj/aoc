#!/usr/bin/env python3
import puzzle, re, library
from z3 import Ints, Solver, sat

AT, BW, FR, = range(3)

def parse_input(INPUT):
  def parse_line(l, s, vars):
    fr_mat = re.match(r"(\w+) is (.(?:\d+)),(.(?:\d+)) from (\w+)", l)
    if fr_mat:
      x, y = library.ints(l)
      print(x, y, fr_mat.group(2), fr_mat.group(3))
      assert int(fr_mat.group(2)) == x
      assert int(fr_mat.group(3)) == y
      a_x = vars.get(fr_mat.group(1) + "x", Ints(fr_mat.group(1) + "x")[0])
      a_y = vars.get(fr_mat.group(1) + "y", Ints(fr_mat.group(1) + "y")[0])
      b_x = vars.get(fr_mat.group(4) + "x", Ints(fr_mat.group(4) + "x")[0])
      b_y = vars.get(fr_mat.group(4) + "y", Ints(fr_mat.group(4) + "y")[0])
      s.add(a_x == b_x + int(fr_mat.group(2)))
      s.add(a_y == b_y + int(fr_mat.group(3)))
      vars[fr_mat.group(1) + "x"] = a_x
      vars[fr_mat.group(1) + "y"] = a_y
      vars[fr_mat.group(4) + "x"] = b_x
      vars[fr_mat.group(4) + "y"] = b_y

    bw_mat = re.match(r"(\w+) is between (\w+) and (\w+)", l)
    if bw_mat:
      a_x = vars.get(bw_mat.group(1) + "x", Ints(bw_mat.group(1) + "x")[0])
      a_y = vars.get(bw_mat.group(1) + "y", Ints(bw_mat.group(1) + "y")[0])
      b_x = vars.get(bw_mat.group(2) + "x", Ints(bw_mat.group(2) + "x")[0])
      b_y = vars.get(bw_mat.group(2) + "y", Ints(bw_mat.group(2) + "y")[0])
      c_x = vars.get(bw_mat.group(3) + "x", Ints(bw_mat.group(3) + "x")[0])
      c_y = vars.get(bw_mat.group(3) + "y", Ints(bw_mat.group(3) + "y")[0])
      s.add(a_x == (b_x + c_x)/2)
      s.add(a_y == (b_y + c_y)/2)
      vars[bw_mat.group(1) + "x"] = a_x
      vars[bw_mat.group(1) + "y"] = a_y
      vars[bw_mat.group(2) + "x"] = b_x
      vars[bw_mat.group(2) + "y"] = b_y
      vars[bw_mat.group(3) + "x"] = c_x
      vars[bw_mat.group(3) + "y"] = c_y

    at_mat = re.match(r"(\w+) is at (\d+),(\d+)", l)
    if at_mat:
      x, y = library.ints(l)
      print(x, y, at_mat.group(2), at_mat.group(3))
      assert int(at_mat.group(2)) == x
      assert int(at_mat.group(3)) == y

      a_x = vars.get(at_mat.group(1) + "x", Ints(at_mat.group(1) + "x")[0])
      a_y = vars.get(at_mat.group(1) + "y", Ints(at_mat.group(1) + "y")[0])
      s.add(a_x == int(at_mat.group(2)))
      s.add(a_y == int(at_mat.group(3)))
      vars[at_mat.group(1) + "x"] = a_x
      vars[at_mat.group(1) + "y"] = a_y

    return None
  s = Solver()
  vars = {}
  for l in INPUT: parse_line(l, s, vars)
  return s, vars

def one(INPUT):
  s, vars = parse_input(INPUT)
  if s.check() == sat:
    print(s.model())
    return s.model()[vars['SHOVELx']], s.model()[vars['SHOVELy']]
  # not (11866, 13526)

def two(INPUT):
  # invals = parse_input(INPUT)
  out = 0
  return out

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "7")
  print(f'ANSWER: {p.run(one, 1)}')
  print(f'ANSWER: {p.run(two, 0)}')
