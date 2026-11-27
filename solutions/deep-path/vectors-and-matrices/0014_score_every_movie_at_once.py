"""
track: deep-path
id: 14
title: Score every movie at once
category: vectors-and-matrices

Problem:
    Write scores(movies, taste): one enjoyment score per movie.
    movies = table with one row per movie (how much of each genre it has),
    taste = how much you like each genre, same genres in the same order.

Approach:
    Each movie's score is just its match score from step 13 (the dot product
    of its row with my taste). So I reuse match() and run it on every row,
    keeping the scores in the same order as the movies.
    This is the matrix-vector product: in NumPy it's movies @ taste.
    It's also one layer of a neural network: each row = one neuron's weights,
    taste = the input, each score = one neuron's weighted sum.

Complexity:
    Time O(m * n), space O(m), for m movies and n genres.

Notes:
    2 runs, 1 complaint, 0 hints. Reused match() from step 13.
"""

import numpy as np


def match(taste, movie):  # from step 13
    s = 0
    for i in range(len(taste)):
        x = taste[i] * movie[i]
        s += x
    return s


def scores(movies, taste):
    l = []
    for i in range(len(movies)):
        l.append(match(taste, movies[i]))
    return l


if __name__ == "__main__":
    taste = np.array([2, -1, 0, 1])
    movies = np.array([[3, 0, 0, 1],
                       [0, 3, 0, 1],
                       [1, 2, 0, 3]])

    # The example: one score per movie, in the movies' order
    assert scores(movies, taste) == [7, -2, 3]
    # Same answer as NumPy's matrix-vector product
    assert np.array_equal(scores(movies, taste), movies @ taste)
    # Any shelf: a single movie...
    assert scores(np.array([[3, 0, 0, 1]]), taste) == [7]
    # ...or a fifth genre
    assert scores(np.array([[1, 1, 1, 1, 2]]), np.array([2, -1, 0, 1, 3])) == [8]
    print("ok")
