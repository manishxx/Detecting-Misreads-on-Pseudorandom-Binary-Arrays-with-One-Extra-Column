# One More Column: detecting misreads on pseudorandom binary arrays

Code for the paper **"One More Column"**. It checks every claim, table and figure in the
paper by brute force.

**The question.** A robot finds its position on a floor printed with a pseudorandom binary
array (PRBA) or a de Bruijn torus by reading a small window of bits. Every window appears
exactly once, so the window tells the robot where it is. But if one bit is misread, the
robot almost never notices: on the 63 x 65 floor, **99.98%** of single-bit misreads land on
another real window. Does reading **one extra column** fix this?

**The answer the code confirms.**

| Floor | One extra column | Where |
|---|---|---|
| Shift-register (folded) PRBA, 2-column windows | **always catches every misread** (proved; 0 misses on every register tested) | Checks 02, 03, 09 |
| Folded PRBA, 3 or more columns | depends on the register (e.g. 12 of 48 miss 24.95% on 7 x 73); exact formula given | Checks 03, 07, 09, 11, 15 |
| PRBA not from a shift register | fails on every one tested (3 x 5 and 7 x 9) | Checks 04, 06 |
| de Bruijn torus | not guaranteed: only 96 of 20,736 (4,16;2,3) tori pass | Checks 05, 08, 14 |

---

## Quick start (under a minute)

You need Python 3.10 or newer (Google Colab works too).

```bash
git clone https://github.com/manishxx/Detecting-Misreads-on-Pseudorandom-Binary-Arrays-with-One-Extra-Column.git
cd Detecting-Misreads-on-Pseudorandom-Binary-Arrays-with-One-Extra-Column
pip install -r requirements.txt          # just numpy
python run_all.py                        # quick mode: every check, small sizes
```

You should see one line per check ending in `PASS`, then:

```
15/15 checks passed in 25 s.
Every output matches the expected results (quick mode).
```

## Reproduce every number in the paper

```bash
python run_all.py --full          # one check at a time
python run_all.py --full -j 4     # four at a time (faster on a multi-core machine)
```

Full mode uses every register (or the paper's random samples) and compares each output
with [`expected/full/`](expected/full/), which holds the numbers quoted in the paper.
It takes **about 10 minutes on one core, or about 4 minutes with `-j 4`** (the table below
gives each check's time). The same run checks that every output matches the paper.

Other useful commands:

```bash
python run_all.py --list               # what each check proves
python run_all.py --only 2 15          # just checks 02 and 15
python checks/check02_main_theorem.py  # run one check and read its output (add --full for paper scale)
```

Outputs are written to `results/quick/` or `results/full/` so you can read or diff them.

---

## Which check proves which claim

Lemmas and theorems are named as in the paper.

| Check | Paper claims it verifies | Quick | Full |
|---|---|---|---|
| [`check01_basics`](checks/check01_basics.py) | Register counts (144 for n = 12); Example 1 and Figure 1 (the 3 x 5 floor); Example 2 (three missed flips, six caught with 2 x 3); **Window theorem** for every primitive polynomial on every foldable size, n <= 16 | n <= 12 | ~2.5 min |
| [`check02_main_theorem`](checks/check02_main_theorem.py) | **Main theorem**: r x 3 windows catch every misread on every folded PRBA with r x 2 windows (r = 1..7 all registers, r = 8..10 sampled); **Window-code lemma**; **Zero-columns lemma** | r <= 5 | ~1.5 min |
| [`check03_petriu_and_wider`](checks/check03_petriu_and_wider.py) | 63 x 65 floor, all 144 registers: 6 x 2 misses 99.98%, 6 x 3 misses 0%; 7 x 2 and 8 x 2 rates; **Distance corollary** (6 x 3 distance 2, 6 x 4 distance 3-5); wider windows fail for some registers, and every count matches the **Exact-test lemma** | 12 registers | ~2.5 min |
| [`check04_exhaustive_small`](checks/check04_exhaustive_small.py) | All 2^15 arrays of size 3 x 5: 90 PRBAs (30 folded, 60 not; the 60 miss 4.44%); all 2^16 of size 4 x 4: 32 tori (2 up to shifts), all pass; **Edge-columns lemma** | same as full | ~10 s |
| [`check05_column_rotation_tori`](checks/check05_column_rotation_tori.py) | Lexicographic tori miss 7.81%, 2.96%, 15.94%; the 8 x 64 torus printed in the FFMS notes; random tori (seed 2026): none of the larger ones pass | 1/10 of the tori | ~5 s |
| [`check06_nonlinear_7x9`](checks/check06_nonlinear_7x9.py) | Table 1 row 7 x 9: 40 non-linear PRBAs miss 1.06 / 3.70 / 8.11% (+1 column) and 8.73 / 16.27 / 24.60% (+1 row) | same | <1 s |
| [`check07_counterexample_7x73`](checks/check07_counterexample_7x73.py) | 12 of the 48 registers on the 7 x 73 floor miss 24.95%, each with a concrete missed misread. **Pure Python, does not use the package**, so it is an independent re-check | same | <1 s |
| [`check08_zero_columns_and_a_passing_torus`](checks/check08_zero_columns_and_a_passing_torus.py) | **Zero-columns lemma** for c >= 3; a concrete (4,16;2,3) torus that catches every misread | same | ~1 s |
| [`check09_rows_vs_columns`](checks/check09_rows_vs_columns.py) | **Table 1** folded rows (min / median / max, registers at 0%) and **Figure 2** (12 to 18 bits on 63 x 65) | 63 x 65 skipped | ~3 s |
| [`check10_torus_xor`](checks/check10_torus_xor.py) | Section 5: the windows of a torus are never closed under XOR, so the Window-code lemma does not apply to tori | same | ~7 s |
| [`check11_miss_rate_formula`](checks/check11_miss_rate_formula.py) | **Miss-rate proposition** b/(c+1)(1 - 1/N) matches brute force on every register; full-height windows catch everything; **Distance corollary** bound c' - 1; non-zero columns have weight 2^(r-1) | n <= 10 | ~6 s |
| [`check12_extra_rows_formula`](checks/check12_extra_rows_formula.py) | **Extra-rows proposition** matches brute force on every register; 10 x 2 still misses up to 10% on 63 x 65 | n <= 10 | ~3 s |
| [`check13_63x65_details`](checks/check13_63x65_details.py) | Transposed 65 x 63 fold fails on 24 of 68 registers (example x^12 + x^8 + x^2 + x + 1 -> (6,23)); **Tall-windows proposition** (11 x 2 catches all); 6 x 4 distances 44 / 68 / 32; Figure 2 counts 0 / 48 / 96 / 96 / 144 | 13 registers | ~6 s |
| [`check14_torus_families`](checks/check14_torus_families.py) | Table 1 row 4 x 16: 20,736 tori, only 96 pass, 0 / 12.5 / 25%; 40 (8,8;3,2) tori miss 1.39-15.28% | 3 tori in (b) | ~3.5 min |
| [`check15_paper_example_7x73`](checks/check15_paper_example_7x73.py) | The worked example in Section 4.4: x^9 + x^8 + x^7 + x^6 + x^3 + x^2 + 1 on 7 x 73, flip (0,1) of the window at (0,0) -> window at (5,20); 24.95% | same | <1 s |

Every miss count comes from the same brute-force test, which does **not** use any lemma:
take the window at every position, flip each bit in turn, and look the result up on the
floor. So a check that agrees with a lemma's prediction is also a test of that lemma.

## How the code is organised

```
onemorecolumn/         the library (numpy only)
  gf2.py               primitive polynomials over GF(2), shift-register m-sequences
  arrays.py            folding, windows, the PRBA / torus property, linearity
  misreads.py          the brute-force misread test: miss counts, miss rate, distance
  tori.py              de Bruijn sequences and column-rotation de Bruijn tori
checks/                one script per group of paper claims (see the table above)
expected/quick/        expected output of every check in quick mode
expected/full/         expected output in full mode = the numbers in the paper
data/                  inputs that came from outside Python (see below)
c/search_7x9.c         the C search that produced data/found_7x9.txt
crosscheck/            a second, independently written program group (see its README)
figures/               the script that draws Figure 2
tests/                 pytest: library unit tests + every check against expected/
run_all.py             run every check and compare
```

Conventions used everywhere: arrays wrap around in both directions; the window at (i, j)
has its top-left cell at (i, j); rows and columns are numbered from 0; a polynomial
x^n + sum a_i x^i means the register rule s[p+n] = sum a_i s[p+i] (mod 2), started from
s = 0...01. These match the paper's Definitions section.

## Data files

| File | What it is | Where it came from |
|---|---|---|
| `data/ffms_fig1_rows.txt` | the 8 x 64 de Bruijn torus printed in Figure 1 of the FFMS notes | typed in from the figure; Check 05 confirms it is a valid torus |
| `data/found_7x9.txt` | 40 non-linear 7 x 9 PRBAs | `c/search_7x9.c`, seed 7 ([how to regenerate](c/README.md)) |

## Tests

```bash
pip install -r requirements-dev.txt
pytest                # library unit tests + every check in quick mode (~1 minute)
pytest --full         # also the paper-scale run and the C search (~12 minutes)
```

GitHub Actions runs the quick tests on every push (Python 3.10 and 3.13). The full run can
be started by hand from the Actions tab.

## Reproducibility notes

- **Deterministic.** Every random choice uses a fixed seed (2026 for the tori, 7 for the
  7 x 9 search, fixed seeds for sampled registers). No result depends on a timer or on the
  speed of the computer.
- **The 7 x 9 search uses C `rand()`**, so another C library (macOS, Windows) gives
  different arrays. The saved arrays in `data/` are the ones used in the paper.
- **Randomly sampled sizes** (255 x 257 and larger) only confirm results that are proved
  for all sizes; every size quoted in Table 1 uses all registers.
- Tested with Python 3.11 + numpy 1.26 and Python 3.13 + numpy 2.5; CI also runs Python 3.10.

## Also available as a Colab notebook

The same checks run in Google Colab, with no installation:
<https://colab.research.google.com/drive/1f42dpT4Qz6m96gPFHgNFvxq6zzLQ12qb>

## Citation

If you use this code, please cite the paper (see [`CITATION.cff`](CITATION.cff)).

## License

MIT, see [`LICENSE`](LICENSE).
