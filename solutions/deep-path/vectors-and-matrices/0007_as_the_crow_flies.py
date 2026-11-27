"""
track: deep-path
id: 7
title: As the crow flies
category: vectors-and-matrices

Problem:
    Write distance(a, b): the straight-line distance between two points
    given as lists of coordinates, e.g. [0, 0] and [3, 4].

Approach:
    For each coordinate, take the gap between the two points and square it.
    Add up the squares and take the square root (Pythagoras). Going 3 across
    and 4 up gives sqrt(9 + 16) = 5. The loop works for any number of
    dimensions, not just 2.

Complexity:
    Time O(n), space O(1), where n is the number of coordinates.
"""

from math import isclose, sqrt


def distance(a, b):
    d = 0
    for i in range(len(a)):
        x = abs(a[i] - b[i])
        d = d + pow(x, 2)
    return sqrt(d)


if __name__ == "__main__":
    assert isclose(distance([0, 0], [3, 4]), 5)
    assert isclose(distance([0, 0], [3, 0]), 3)
    print("ok")
