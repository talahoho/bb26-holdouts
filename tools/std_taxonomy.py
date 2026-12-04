#!/usr/bin/env python3
"""Standard-taxonomy mapping for the analysed BB(2,6) machines.
Writes std_classes.json and prints a markdown table. Edit STD when a machine is added (basis: supported | hypothesis).
Vocabulary: bbchallenge wiki Zoology + BB(5) paper deciders + BB(6) sheet Classifications tab (see ZOOLOGY_REVIEW.md)."""
import json, sys
# id: (standard class, sub-label, basis, growth, next test)
STD = {
1: ("Unclassified", "width ~ n^0.4, no class fits", "hypothesis", "width ~ t^0.4", "loop/RepWL deciders, then snapshot study"),
188190: ("Fractal", "1D CA rule 90 rows (Pascal mod 2)", "supported", "CA rows", "LRU NGramCPS, FAR"),
500000: ("Counter", "nested Hanoi, doubly exponential", "supported", "log", "keep nested-counter template"),
500001: ("Counter", "powers of 3", "supported", "log", "Hanoi block lemma"),
500002: ("Counter", "Fibonacci base; sync bi-counter candidate", "hypothesis", "log", "fold tape, test two synchronous counters (Skelet 10 template)"),
500003: ("Counter", "base 4, self-similar restart", "supported", "log", "induction from `0 2^m 1 2` restart"),
500004: ("Counter", "binary Hanoi 2^a", "supported", "log", "five-excursion decomposition; 500019 induction pattern"),
500005: ("Counter", "spread binary 4^j", "supported", "log (spread digits)", "reuse 500019 counter-word algebra"),
500006: ("Bouncer+counter", "sync bouncer counter / SOBC candidate", "hypothesis", "~sqrt t", "adjacency test; bouncer decider high params; SBCv1 template"),
500007: ("Bell-like", "chaotic bell candidate; quadratic left, exponential right", "hypothesis", "mixed", "LRU NGramCPS, RepWL"),
500008: ("Bell-like", "bell / bell-eats-counter candidate", "hypothesis", "left grows, right fixed", "check BEC rule shape; RepWL"),
500009: ("Cubic bell", "3 levels with parity exits", "supported", "t^(1/3)", "optional decider cross-check"),
500010: ("Bouncer", "long repeater, quasi-period 222, frozen left", "hypothesis", "~sqrt t", "bouncer decider / RepWL l=111,222 / Enumerate.py --block-mult"),
500011: ("Counter", "exponential, nested recursion", "supported", "log", "two-branch recursion kit (with 500012, 500002)"),
500012: ("Counter", "Pell base, parity gate", "supported", "log", "two-branch recursion kit"),
500013: ("Halter", "transient bouncer/bell-like", "hypothesis", "drifting window", "verified accelerator for kernel check"),
500014: ("Cubic bell", "2 levels", "supported", "t^(1/3)", "optional decider cross-check"),
500015: ("Cubic bell", "walker vs marker", "supported", "t^(1/3)", "optional decider cross-check"),
500016: ("Bouncer+chaotic edge", "period-12 repeater, pseudo-random excursions", "hypothesis", "~sqrt t", "decode repeater; treat excursions as counter"),
500017: ("Shift-overflow counter", "dekaheptoid-like, cubic, doubling then overflow", "hypothesis", "t^(1/3) both edges", "find reset phase; Skelet 15/26/33/34/35 templates"),
500018: ("Ack-like chaotic bell", "nested counter with arithmetic gate; Collatz-like risk", "hypothesis", "narrow tape", "probabilistic gate model; inductive accelerator for phase 5"),
500019: ("Counter", "2-adic spread digits with self-replay", "supported", "~sqrt t (spread)", "optional: Lean time laws"),
500020: ("Counter", "base-4 counter, rounds are 4-fold block lifts (22 X, 11 X, 21 H(X), 10 F(X)); width log4 t", "supported", "log (width ~ log4 t, t x4 per extension)", "optional: Lean time laws; n-gram CPS (plain) fails, FAR/CTL cross-check"),
500021: ("Cubic bell", "nested doubling blocks 1 2^(2^i) + growing 4-run; left-edge return map k->k+2 with exact cost (k+2e+2)^2-2", "hypothesis", "t^(1/3) (width ~1.83 t^(1/3))", "prove the cycle lemma (nested sweeps, 500009/500015 templates); check against the wiki cubic-bell definition; RepWL/FAR cross-check"),
500022: ("Bouncer+counter", "sqrt-width bouncer with irregular sweep gaps and rare multi-million-step stalls; right t~1.59 n^2, left t~11.5 n^2 on average", "hypothesis", "~sqrt t (width 1.087 sqrt t)", "log tape word at long-sweep ends; look for a counter inside the bouncer; n-gram CPS with history / RepWL / bouncer decider"),
500023: ("Counter", "log-width counter candidate: unary 3^n left block + small 3/4/5 counter region, B0/B2/B4/B5 carries; left extension times ~x2 for 12 events then irregular", "hypothesis", "log (width ~3.4 log2 t - 13)", "word-level return map on the left-edge words `0 3^n S` (500020 template); prove 'no 1 right of head'; RepWL / FAR / n-gram CPS with history"),
}
out = [dict(idx=k, std_class=v[0], sub=v[1], basis=v[2], growth=v[3], next_test=v[4]) for k, v in sorted(STD.items())]
json.dump(dict(source="ZOOLOGY_REVIEW.md", machines=out), open("std_classes.json", "w"), indent=1)
if "--md" in sys.argv:
    print("| Id | Standard class | Sub-label | Basis | Growth | Next test |\n|---|---|---|---|---|---|")
    for o in out: print(f"| {o['idx']} | {o['std_class']} | {o['sub']} | {o['basis']} | {o['growth']} | {o['next_test']} |")
print(len(out), "machines;", sum(o['basis'] == 'supported' for o in out), "supported,", sum(o['basis'] == 'hypothesis' for o in out), "hypothesis", file=sys.stderr)
