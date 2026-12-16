#!/usr/bin/env python3
import puzzle, re, library
from z3 import Ints, Solver, sat, Real

AT, BW, FR, = range(3)

def parse_input(INPUT):
  def parse_line(l, s, vars):
    fr_mat = re.match(r"(\w+) is (.(?:\d+)),(.(?:\d+)) from (\w+)", l)
    if fr_mat:
      x, y = library.ints(l)
      print(x, y, fr_mat.group(2), fr_mat.group(3))
      assert int(fr_mat.group(2)) == x
      assert int(fr_mat.group(3)) == y
      a_x = vars.get(fr_mat.group(1) + "x", Real(fr_mat.group(1) + "x"))
      a_y = vars.get(fr_mat.group(1) + "y", Real(fr_mat.group(1) + "y"))
      b_x = vars.get(fr_mat.group(4) + "x", Real(fr_mat.group(4) + "x"))
      b_y = vars.get(fr_mat.group(4) + "y", Real(fr_mat.group(4) + "y"))
      s.add(a_x == b_x + int(fr_mat.group(2)))
      s.add(a_y == b_y + int(fr_mat.group(3)))
      vars[fr_mat.group(1) + "x"] = a_x
      vars[fr_mat.group(1) + "y"] = a_y
      vars[fr_mat.group(4) + "x"] = b_x
      vars[fr_mat.group(4) + "y"] = b_y

    bw_mat = re.match(r"(\w+) is between (\w+) and (\w+)", l)
    if bw_mat:
      a_x = vars.get(bw_mat.group(1) + "x", Real(bw_mat.group(1) + "x"))
      a_y = vars.get(bw_mat.group(1) + "y", Real(bw_mat.group(1) + "y"))
      b_x = vars.get(bw_mat.group(2) + "x", Real(bw_mat.group(2) + "x"))
      b_y = vars.get(bw_mat.group(2) + "y", Real(bw_mat.group(2) + "y"))
      c_x = vars.get(bw_mat.group(3) + "x", Real(bw_mat.group(3) + "x"))
      c_y = vars.get(bw_mat.group(3) + "y", Real(bw_mat.group(3) + "y"))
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

      a_x = vars.get(at_mat.group(1) + "x", Real(at_mat.group(1) + "x"))
      a_y = vars.get(at_mat.group(1) + "y", Real(at_mat.group(1) + "y"))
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
    # print(s.model())
    return s.model()[vars['SHOVELx']], s.model()[vars['SHOVELy']]

def two(INPUT):
  s, vars = parse_input(INPUT)
  if s.check() == sat:
    # print(s.model())
    return s.model()[vars['Xx']], s.model()[vars['Xy']]
# (14331,14972) is wrong?

if __name__ == '__main__':
  p = puzzle.Puzzle("2026", "7")
  print(f'ANSWER: {p.run(one, 0)}')
  print(f'ANSWER: {p.run(two, 0)}')
