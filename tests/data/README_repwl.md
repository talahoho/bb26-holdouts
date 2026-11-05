`bbchallenge_repwl_params_sample.txt`: 140 lines (120 seeded random lines plus the 20 with the largest block size) from `Coq-BB5_RWL_parameters_bbchallenge_format.txt` in
https://github.com/bbchallenge/bbchallenge-deciders (decider-repeated-word-list-reproduction, commit abcf5375c06b9706a3a8e4752c5fd834dd9c47af), data derived from
mxdys' Coq-BB5 (CC-BY, see `CC-BY_bbchallenge-deciders.txt`).  Format: `<BB(5) machine> <block size> <exponent threshold>`; every machine is decided non-halting by RepWL with those
parameters.  Used as EXTERNAL test data for `tools/deciders/repwl3.py` and `repwl3_check.py` (`tests/repwl3_test.py`).  The full list (6,576 lines) is fetched on demand, not vendored.
