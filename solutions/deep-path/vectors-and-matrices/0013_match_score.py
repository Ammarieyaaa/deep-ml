"""
track: deep-path
id: 13
title: Match score
category: vectors-and-matrices

Problem:
    Write match(taste, movie): how much you'll enjoy a movie.
    taste = how much you like each genre [action, romance, horror, comedy]
    (negative = dislike), movie = how much of each genre the movie has.

Approach:
    Multiply each genre's liking by how much of that genre the movie has,
    then add everything up. A genre you don't care about (0) adds nothing,
    and one you dislike pulls the score down.
    It turns out this is the dot product: big when the two lists are large
    in the same places, negative when they disagree, 0 when they never overlap.

Complexity:
    Time O(n), space O(1), where n is the number of genres.

Notes:
    4 runs, 1 complaint, 0 hints.
"""


def match(taste, movie):
    s = 0
    for i in range(len(taste)):
        x = taste[i] * movie[i]
        s += x
    return s


if __name__ == "__main__":
    taste = [2, -1, 0, 1]  # love action, dislike romance, no care horror, like comedy

    # The example: lots of action, a bit of romance and comedy -> 6 - 1 + 0 + 1
    assert match(taste, [3, 1, 0, 1]) == 6
    # One unit of a genre scores your liking for it
    assert match(taste, [1, 0, 0, 0]) == 2
    assert match(taste, [0, 1, 0, 0]) == -1
    # More of a genre -> more of your liking
    assert match(taste, [2, 0, 0, 0]) == 4
    # Genres you don't care about add nothing
    assert match(taste, [0, 0, 5, 0]) == 0
    # A double feature scores both movies added
    m1, m2 = [3, 1, 0, 1], [0, 2, 4, 3]
    both = [x + y for x, y in zip(m1, m2)]
    assert match(taste, both) == match(taste, m1) + match(taste, m2)
    print("ok")
