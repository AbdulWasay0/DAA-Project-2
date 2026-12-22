# Squaring the Coin Triangle

A Python and Tkinter puzzle that turns a triangle of coins into a square by redistributing coins between rows. Play manually, request one animated hint or watch the solver finish the board.

## Run

Use Python 3 with Tkinter and a desktop display. Run `python -m tkinter` to check that Tk is available, then launch the [puzzle](DAA%20Game/DAA%20Game.py).

```bash
python "DAA Game/DAA Game.py"
```

Select **Easy** (3 rows), **Medium** (6), **Hard** (9), or enter a custom size from 2 to 25. Drag a coin from one row to another. **Reset Level** restores the initial arrangement.

## Why the solver works

For a board with `n` rows, the starting row counts are `1, 3, 5, …, 2n − 1`. Their sum is `n²`, exactly enough to place `n` coins in each row.

On Easy, two moves from the bottom row to the top solve the puzzle.

```text
[1, 3, 5]  →  [2, 3, 4]  →  [3, 3, 3]
```

**Next Move (Hint)** finds the first row with a deficit and the last row with a surplus. It transfers one coin between them. **Auto Solve (AI)** repeats this deterministic rule.

Each transfer reduces the total deficit by one. Since a single move can fill at most one missing position, this strategy uses the minimum number of transfers for the row-count objective.

## Project material

[Python source](DAA%20Game/DAA%20Game.py) · [Report 1](DAA%20Game/Report%201.pdf) · [Report 2](DAA%20Game/Report%202.pdf)
