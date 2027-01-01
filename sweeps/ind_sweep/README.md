# ind sweep: inductive rule and round-map accelerator (2027-01-01)

Decides halting **and** non-halting. One setting over all 271,042 undecided machines: **148 halt, 1,066 never halt** (1,214 decided),
9.2 core-h (about 130 decided per core-hour). All 1,214 certificates are accepted by `tools/deciders/ind_check.py`. None of this is a Lean proof.

## Method (`tools/ind/ind.cpp`)

1. Block macro machine, run-length tape, chain steps.
2. Loop rules (`x -> x + delta` on several exponents, rules may use earlier rules), found from the run and proved by symbolic simulation, then applied in bulk.
3. Round map: at an anchor with one large exponent `n`, prove `n = D*y+r -> A*y+C` (with the next tape word) for every residue met.
   A closed set of (word, residue) with no halting entry proves non-halting. Otherwise the map is iterated by divide and conquer
   on `n` modulo powers of `D`, which reaches tens of millions of rounds on numbers of tens of millions of bits.

The checker shares no code with the search; its docstring states the soundness argument.

## Setting

`ind batch -b 1,2,3,4 -m 30000 -e 200000000 -t 0.25 -d 20`: block sizes 1-4, 30,000 accelerated steps and 0.25 s per block size,
at most 2e8 rounds, 20 s of long iteration per machine. The time limits make borderline machines depend on load; certificates do not.

## Input and run

The 271,042 machines of `data/undecided_current.txt.gz` after bdfa6 (status table rows with `UNDECIDED`), shuffled with
`random.Random(20270101).shuffle`. `python3 run.py input.txt out <setting>` (2 processes, chunks of 500, resumable). No machine crashed or was killed.

## Results

| | halting | non-halting |
|---|---:|---:|
| total | 148 | 1,066 |
| by how | 139 round map, 9 direct | 783 closed round map, 283 infinite rule |
| growth class cbrt / log / sqrt | 41 / 7 / 100 | 421 / 7 / 638 |

* **Long halters:** 97 have a final exponent of at least 10^100, 72 at least 10^100,000, 35 at least 10^1,000,000.
  The step count is not computed; for a quadratic-cost round it is roughly the square of the final exponent.
* Exact step counts for 2 halters (confirmed by a rule-free run-length simulation, which agrees on the halting cell) are in `data/halters.txt`.
  The other 146 are in `data/halters_certified.tsv`: they rest on the certificate and its checker only (no second engine reached them).
* Machine 360502 (reported to halt near 10^41,830,359 steps) halts at round 93,491,749.

| machine | code | halting round | log10 of final exponent | halting cell |
|---|---|---:|---:|---|
| 89856 | `1RB3RB5LA---0RA4LB_2LA4LA4LB2LA2RB2RA` | 128,921,896 | 22,702,030 | A3 |
| 360502 | `1RB3RB---4LA5LB4RB_2LA3RA4LA1LB1LA1RB` | 93,491,749 | 20,915,179 | A2 |
| 30703 | `1RB2LA1RA2LB5RA0RB_0LA4RB3RB1RA2RB---` | 182,240,507 | 19,107,436 | B5 |
| 190560 | `1RB3LB4RA0RA3LA3LB_2LA2RA1RB0RB5RB---` | 186,716,500 | 15,678,778 | B5 |
| 69352 | `1RB3RA0LB0RB1LB---_2LA4RB0RA1LB5RA1LA` | 129,002,550 | 11,809,625 | A5 |
| 214173 | `1RB2RB5LB0RB2RB---_2LA3LA3LB4LA0RB3RA` | 18,443,484 | 7,339,403 | A5 |
| 295600 | `1RB3RA3RB4RB0LA3LB_2LA5RA1LA0LA1LA---` | 17,845,808 | 7,101,564 | B5 |
| 60067 | `1RB0LA5RA1LA5LA1LA_2LB3RB3LA4LB2RA---` | 18,829,915 | 5,739,705 | B5 |
| 135168 | `1RB0LA3RA1LA5LA1LA_2LB3RB3LA4LB2RA---` | 18,829,915 | 5,739,705 | B5 |
| 119746 | `1RB2LA0LA4LA1LB---_1LA3RB3RA1LB5LB4RA` | 22,586,219 | 4,906,562 | A5 |

Files: `results/decided.tsv.gz` (run lines), `results/certs.jsonl.gz`, `results/verify.jsonl.gz` (checker output), `results/run_stats.txt`.

## Limits

Only one large exponent in the round map; rules are linear; round maps with an unbounded set of tape words (binary-counter-like
tapes) are not closed. Pilot: 7x more time per machine found nothing more on 2,000 random machines.
