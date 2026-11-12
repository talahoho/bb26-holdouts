#!/usr/bin/env python3
"""Run Ligocki's Enumerate-style pipeline (Macro_Simulator.run_options, options from Enumerate.get_options) on one machine.
usage: run_upstream.py CODE_DIR MACHINE CONFIG [time_s]   -> one JSON line.  Upstream is third-party: run with python3.14 -I-style isolation
and a subprocess timeout.  Result is a CLAIM (no certificate).  Configs mirror the knobs Ligocki's Enumerate/Macro_Simulator expose."""
import json, os, sys, time
CODE, M, CFG = sys.argv[1], sys.argv[2], sys.argv[3]
TL = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
sys.path.insert(0, CODE); sys.setrecursionlimit(20000)
import Enumerate, Macro_Simulator, TM_Enum, io_pb2
from IO.TM_Record import TM_Record, parse_tm
from Time_Limit import TimeLimit
CONFIGS = {  # name -> Enumerate.get_options kwargs  (defaults of the real tool: block search max 5, ctl on, reverse-engineer on, limited rules on)
  'default':  dict(),
  'rec':      dict(recursive=True),
  'rec_nolim': dict(recursive=True, limited_rules=False),
  'rec_exp':  dict(recursive=True, exp_linear_rules=True),
  'rec_b8':   dict(recursive=True, max_block_size=8, block_mult=1),
  'rec_exp_b8': dict(recursive=True, exp_linear_rules=True, max_block_size=8),
  'rec_big':  dict(recursive=True, max_loops=500_000_000, tape_limit=500),
  'rec_nosteps': dict(recursive=True, compute_steps=False),
}
kw = dict(CONFIGS[CFG]); kw.setdefault('max_loops', 50_000_000); kw['time'] = TL
o = Enumerate.get_options(2, 6, **kw)
tm = parse_tm(M); rec = TM_Record(tm_enum=TM_Enum.TM_Enum(tm, allow_no_halt=True))
t0 = time.time(); lim = TimeLimit(); lim.start(TL); out = {'machine': M, 'config': CFG}
try:
    Macro_Simulator.run_options(rec, o, lim)
    st = rec.proto.status; sr = rec.proto.filter.simulator.result; hs = st.halt_status
    out['decided'] = hs.is_decided
    out['halting'] = hs.is_halting if hs.is_decided else None
    out['inf_reason'] = io_pb2.InfReason.Name(hs.inf_reason) if hs.is_decided and not hs.is_halting else None
    out['block'] = rec.proto.filter.simulator.parameters.block_size
    out['loops'] = sr.num_loops; out['rules'] = sr.num_rules_proven
    out['rules_by_level'] = list(sr.num_rules_by_level); out['log10_steps'] = sr.log10_num_steps
    out['unknown'] = sr.unknown_info.WhichOneof('reason')
except BaseException as e:
    out['error'] = type(e).__name__ + ': ' + str(e)[:200]
finally:
    lim.cancel()
out['secs'] = round(time.time() - t0, 2)
print(json.dumps(out))
