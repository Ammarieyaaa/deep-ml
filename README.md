# deep-ml

My solutions to the machine learning problems on [Deep-ML](https://www.deep-ml.com/), written from scratch in Python and NumPy.

The goal is to understand every algorithm by building it myself. Each solution explains the idea in my own words and checks itself against the problem's examples.

![checks](https://github.com/Ammarieyaaa/deep-ml/actions/workflows/check.yml/badge.svg)

## Progress

<!-- PROGRESS:START -->
_No problems solved yet. The first one is coming soon._
<!-- PROGRESS:END -->

## Repo layout

```
solutions/
  linear-algebra/
    0001_matrix_vector_dot_product.py
  machine-learning/
  deep-learning/
  ...
tools/progress.py   # makes new solution files, updates this README, runs the checks
```

Every solution file starts with a short header (id, title, difficulty, category, link), then my approach and its complexity, then the code. At the bottom it runs the problem's examples as `assert` checks.

## Workflow

```bash
pip install numpy

# 1. Start a problem (makes the file from a template and adds it to the table above)
python tools/progress.py new 1 "Matrix-Vector Dot Product" -c linear-algebra -d easy

# 2. Solve it, paste the examples at the bottom as asserts, then run it
python solutions/linear-algebra/0001_matrix_vector_dot_product.py

# 3. Check everything and push
python tools/progress.py check
git add . && git commit -m "Solve #1 Matrix-Vector Dot Product" && git push
```

On every push, GitHub Actions runs all the solutions and checks that this README is up to date.

## Rules I follow

- I solve it myself first. If I needed a hint, I say so in the approach.
- I explain the idea in plain words, not just the code.
- I only use NumPy unless the problem asks for something else.
