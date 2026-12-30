# Advent of Code 2026
## Overview
Another pure Python year. Capen year 4!

Started 12/12/2025, finished ??.

## Day 1
Amuse bouche

Difficulty: 1/10

Done 12/12/26 on the plane to Charlotte to see Martha
"new york or nowhere" socks

## Day 2
This was fun! Elegant little reuse of my code for part 1 in part 2. I feel good about my solution being compact and thought through.

Difficulty: 3/10

Done 12/12/26 on the plane to Charlotte to see Martha
"new york or nowhere" socks

## Day 3
A toughie for day 3! Fun rotational algebra. 

Naive solution for part 2 takes too long.
Difficulty: 5/10

Done 12/12/26 on the plane back from Charlotte 
"new york or nowhere" socks

## Day 4
Boom! Fun one

Difficulty: 3/10

Done 12/12/26 on the plane back from Charlotte 
"new york or nowhere" socks


## Day 5
Let's go! Some fiddly parsing, but other than that good. Fun use of graph creation.

Difficulty: 4/10

Done 12/13/26 in front of the fire and Mr. Willie Nelson

## Day 6
A lot of code but I worked it through methodically and kept good pace.

Difficulty: 4/10

Done 12/13/26 in front of the fire and Mr. Willie Nelson (start) and then home stretch 12/15/26 with some xmas guitar and a figgy pudding shirt. First day of break!

## Day 7
OK, did a fun topo-sort version of #1. Then it was wrong (??). Then I did a z3 version. Thanks reddit for reminding me that z3 existed. That was wrong (????). Then I pulled Capen's code and it was wrong (?!?!?!??!). All three with idential wrong answers. 

Then I pasted it in again and it works. Huh. Then part 2 gave inconsistent answers (?!?!) and reddit hinted to change int to real in my z3 and it worked in less than a second.

Difficulty: 6/10

Done 12/15/26 with some xmas guitar and a figgy pudding shirt. First day of break!


## Day 8
Find someone who loves you like Eric loves modular arithmetic. 

This was a fun one with an obvious twist in #2, the modular version unspooled itself quite nicely in my notebook. A lot of debugging and fiddly off-by-one but ultimately rewarding.

Difficulty: 7/10

Done 12/16/26 at Neat on the second day of break!

## Day 9
OK here we f***ing go. Did this discussing with Capen. Naive answer worked fine for examples, but an absolute MF beast to get working at scale. 

Proud of my solution here! I think I used the structure of the problem nicely.

Difficulty: 9/10

Done 12/16-12/17 literally everywhere because it took so long. Finished off with Thomas and Bluey.

## Day 10
LFG!!! favorite solve experience this year.

Predicted the twist :D

insights:

1. like Capen said, the tuple of positions is the board state which makes it a graph search
2. a* is the best way to search the graph
3. eric loves puzzles like this, and precomputing the graph can be prohibitive. in my bag of tricks i have a lazy a* that only expands just-in-time


the above three got through the test output

the final unlock was to really tune my a* heuristic. i did DFS through each individual segment to find the shortest path from each cell. using this as admissibility heuristic trimmed runtime down to about a minute

Difficulty: 8/10 but I nailed it

Done 12/17-12/18 soundracked to "Mrs. Claus" by the grapes


## Day 11
The brutal interval puzzle

<harveyj> ok yeah this can work for part 2 if i have time to run *checks notes* 4.3473144e+13 individual python programs

omg someone on reddit did this

reddit hint: use intervals, go top down

heavily indebted to https://gist.github.com/HexTree/0ef74b329cb6ab9ef0e17d176a41cc36

Difficulty: 10/10. so fiddly. so many off by ones. oy.

# Day 12
The recursive maze expansion.

oh my god

12/19 [8:54 PM] harveyj #12: lol
12/21 [8:55 AM] harveyj yeah 12 is a beast
12/22 [10:21 PM]harveyj fucking shit my 12 solves the test and not the real time for a hint
12/27 [10:41 PM]harveyj #12 :star:
12/27 [10:42 PM]#12: :star2: :star2: :christmas_tree: :christmas_tree: :elf:
12/27 [10:48 PM]harveyj ultimately gotten with one small-ish hint from reddit

reddit hint: there is only ever one entrance and exit, the middles always connect
Difficulty: 9.995/10

Done - literally everywhere. three-ish day break for christmas and such.