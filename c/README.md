# `search_7x9.c`: the randomised search for non-linear 7 x 9 PRBAs

This C program fills a 7 x 9 grid cell by cell (row order, wrap-around) and backtracks
whenever a 3 x 2 window repeats or is all zero. Each grid it completes is a PRBA with
3 x 2 windows. It prints each one as 7 lines of 9 bits, then a blank line.

The 40 arrays used in the paper (Check 06, Table 1 row "7 x 9") are saved in
[`data/found_7x9.txt`](../data/found_7x9.txt). They were made with seed 7:

```bash
gcc -O2 -o search_7x9 c/search_7x9.c
./search_7x9 7 40 > data/found_7x9.txt     # about 45 seconds
```

The program uses the C library's `rand()`, so the exact arrays depend on the C library.
On Linux with glibc the command above reproduces `data/found_7x9.txt` byte for byte
(`pytest --full` checks this). On macOS or Windows you will get 40 *different* valid
arrays; Check 06 still works on them, but its numbers will differ from the paper.
