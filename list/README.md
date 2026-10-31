# list/

`holdouts_500000_500500.txt` is the slice of the BB(2,6) holdout list used for ids 500000 and up: id `500000 + k` is line `k + 1`.

Provenance: copied from the project document `2x6_holdouts_500000_500500.txt` (the project tool returned it as text, so it was re-entered into this repo by hand, which is exactly the kind of step that can go wrong). What has been checked:

* 501 lines, every line well-formed, no duplicates.
* Lines 1 to 24 equal an independent copy of the strings recorded in the earlier analyses (`tests/known.py`).
* All 501 machines run identically in three independent simulators for 2e6 steps (`python3 tests/run.py --list`), and none halts. This detects a typo that changes behaviour inside 2e6 steps; it does not prove the file equals the original.

* Re-read from the project on 2026-10-31 and transcribed a second time from scratch: the two copies are byte-identical (same SHA-256). Both copies were made by the same assistant from the same tool output, so this catches random copying slips, not a systematic one.

Not checked mechanically: equality with the original file (the project tool returns the text inline and cannot write it to disk). To check, compare on the original file:

```
wc -l 2x6_holdouts_500000_500500.txt
sha256sum 2x6_holdouts_500000_500500.txt
```

with the values recorded in `list/CHECKSUM` (the line count there is 501; the project notes call the slice "500 lines", which is probably loose wording for ids 500000 to 500500 inclusive, but that is unconfirmed).
