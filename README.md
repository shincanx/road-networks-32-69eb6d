# 32 Road Networks: Fastest Python Shortest Paths

![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)
![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/shincanx/road-networks-32-69eb6d/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/shincanx/road-networks-32-69eb6d/reward.svg)

Entry for the make.fun bounty [32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5).

`main.py` reads T weighted directed road networks (from `/input/*.in`
when present, otherwise stdin), and for each prints the count of
reachable nodes and the sum of shortest distances from the nearest hub.

Approach: one-pass integer parsing with the C JSON scanner, packed
adjacency `(v << 20) | w`, Dial's circular buckets for small weights,
and a packed-integer heap Dijkstra otherwise. Python standard library only.
