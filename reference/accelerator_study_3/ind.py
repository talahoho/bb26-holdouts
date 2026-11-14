#!/usr/bin/env python3
"""ind.py CODE variant:secs [variant:secs ...]  - inductive-proof accelerators (Ligocki-style rule prover) with different heuristics.
 ind_base : block 1, windows K=1..5 ascending, families on
 ind_desc : windows tried LARGEST first (K=5..1)
 ind_nofam: no fitted-family induction claims (loops/translation rules only)
 ind_b2 / ind_b4 : uniform block macro machine (2 / 4 cells) underneath the prover
 ind_eager: windows K=1..3, short proof budget (0.15 s), promotion to translation rules after 2/20/200.. hits
 ligocki  : Quick_Sim-style reproduction: fixed-size macro machine (size chosen by compression trial) + tape compression + shift(translation) rules + inductive rules
Prints one 'RES' line per variant."""
import sys, os, time, math, types
sys.setrecursionlimit(1_000_000); sys.set_int_max_str_digits(0)
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=open(os.path.join(HERE,"ruleprover.py")).read()
def load(patch=None):
    s=SRC
    if patch:
        for a,b in patch: assert a in s,a; s=s.replace(a,b)
    m=types.ModuleType("rp"); m.__dict__["__name__"]="rp_mod"; exec(compile(s,"rp","exec"),m.__dict__); return m
BASE=load(); EAGER=load([("budget=0.4","budget=0.15"),("(12, 150, 2000, 30000, 400000)","(2, 20, 200, 3000, 40000)")])
def run(code,var,secs):
    t0=time.time(); note=""
    try:
        if var=="ind_base": A=BASE.Accel(code)
        elif var=="ind_desc": A=BASE.Accel(code,Ks=(5,4,3,2,1))
        elif var=="ind_nofam": A=BASE.Accel(code,families=False)
        elif var=="ind_b2": A=BASE.Accel(code,block=2,uniform=True)
        elif var=="ind_b4": A=BASE.Accel(code,block=4,uniform=True)
        elif var=="ind_eager": A=EAGER.Accel(code,Ks=(1,2,3))
        elif var=="ligocki":
            best=(-1,1)
            for n in (1,2,3,4,5,6,8):
                try:
                    B=BASE.Accel(code,block=n,uniform=True); r=B.run(1500,0.012)
                    if r["status"] in("HALT","NONHALT_INDUCTIVE"): best=(10**9,n); break
                    sc=r["steps"]
                    if sc>best[0]: best=(sc,n)
                except Exception: pass
            A=BASE.Accel(code,block=best[1],uniform=True); note="block=%d "%best[1]
        else: raise SystemExit("bad variant")
        left=max(0.02,secs-(time.time()-t0))
        r=A.run(10**9,left)
    except BASE.BlockTooComplex: return dict(status=8,log=0.0,note="block too complex")
    except Exception as e: return dict(status=8,log=0.0,note="exc "+type(e).__name__)
    st=r["status"]; steps=r["steps"]
    code_={"HALT":1,"NONHALT_INDUCTIVE":2,"HUGE":5}.get(st,0)
    lg=math.log10(steps) if steps>0 else 0.0
    note+="macro=%s rules=%s claims=%s"%(r.get("macro"),r.get("rules"),r.get("claims"))+(" "+str(r.get("why","")) if r.get("why") else "")
    return dict(status=code_,log=lg,note=note)
if __name__=="__main__":
    code=sys.argv[1]
    for item in sys.argv[2:]:
        v,s=item.split(":"); d=run(code,v,float(s)); print("RES tool=%s status=%d log=%.3f note=%s"%(v,d["status"],d["log"],d["note"]),flush=True)

