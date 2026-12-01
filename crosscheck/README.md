# Independent cross-check (second program group)

These scripts were written separately from the main package (`onemorecolumn/`) and share
no code with it. They re-compute a subset of the paper's results in plain Python, with
no dependencies, so an error in the main package would show up as a disagreement here.
This is the "second, independently written group" described in the paper's Programs
appendix.

Run them from this folder:

```bash
cd crosscheck
python t1.py
```

| Script | What it re-checks | Matches |
|---|---|---|
| `lib.py` | shift register, fold, windows, miss rate, minimum distance (library) | |
| `t1.py` | the 3 x 5 running example; 4 of the 144 registers on the 63 x 65 floor (6x2, 7x2, 8x2, 6x3, 7x3) | Checks 01, 03 |
| `t2.py` | all 90 PRBAs of size 3 x 5 (30 linear, 60 not) and all 32 de Bruijn tori of size 4 x 4 | Check 04 |
| `t3.py` | the lexicographic column-rotation tori (4x16, 8x64, 4x64) with one extra column / row | Check 05 |
| `t4.py` | its own random search for non-linear 7 x 9 PRBAs (a few minutes; stops after 4 minutes) | Check 06 |
| `t5.py` | three registers at each wider size (c = 3, 4, 5) | Checks 03, 09 |
| `t6.py` | minimum distance for larger windows (correction needs distance >= 3) | Checks 03, 11 |

`t4.py` stops on a timer and uses its own sample, so its numbers are examples, not the
paper's exact figures. The other scripts are deterministic.
