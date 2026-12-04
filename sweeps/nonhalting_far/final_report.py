#!/usr/bin/env python3
import os,json,glob,collections,gzip,time
RUN='nrun'
stages=json.load(open('stages.json'))
def rows(s):
    for f in sorted(glob.glob('%s/%s/out_*.tsv'%(RUN,s))):
        for l in open(f):
            p=l.rstrip('\n').split('\t')
            if len(p)>=4: yield p
def exp_table(fn,title):
    R=collections.defaultdict(lambda:[0,0,0.0])
    if not os.path.exists(fn): return []
    for l in open(fn):
        s,n,r,t=json.loads(l);x=R[n];x[0]+=1;x[1]+= r=='PROVED_NONHALT';x[2]+=t
    out=[title,'  %-14s %7s %7s %8s %10s %14s'%('config','tested','proved','yield','s/machine','proofs/1000 core-s')]
    for n,x in sorted(R.items()): out.append('  %-14s %7d %7d %7.2f%% %10.3f %14.1f'%(n,x[0],x[1],100.0*x[1]/x[0],x[2]/x[0],1000.0*x[1]/max(x[2],1e-9)))
    return out
L=[]
A=L.append
proved={}
for l in open(RUN+'/proved_all.tsv').read().splitlines()[1:]:
    i,c,s,v=l.split('\t'); proved[int(i)]=(c,s,v)
NTOT=389503;NHAL=313;NREM=NTOT-NHAL
A('='*100)
A('NON-HALTING DECIDER SWEEP OVER THE BB(2,6) HOLDOUT LIST (389,503 machines)')
A('Full report. Run 2026-11-22 to 2026-12-04 UTC on 2 cores (first sweep ~30 h; the extension stages S5/S5b/S3b ran ~9 further days of wall time, resumed after about a dozen sandbox restarts). Separate from the project; nothing saved to the project.')
A('='*100)
A('')
A('1. HEADLINE')
A('-'*100)
okc=sum(1 for v in proved.values() if v[2]=='OK')
A('* {:,} of the {:,} non-halter machines on the list were PROVED NON-HALTING ({:.2f}%), each with a certificate accepted by the project\'s independent checker (far_check.py): {:,} accepted, {} rejected/unchecked.'.format(len(proved),NREM,100.0*len(proved)/NREM,okc,len(proved)-okc))
A('* The list therefore leaves {:,} machines undecided (389,503 minus 313 known halters from the earlier hashlife sweeps minus the proved ones).'.format(NTOT-NHAL-len(proved)))
A('* The decider is FAR (Finite Automata Reduction, separate left/right NFAs, SAT search) from the project repo (tools/deciders/far.py). It was chosen because the project\'s own FAR runs proved 4 of the 224 current-list machines of its slice in < 0.2 s, and because the wiki page (as extracted) lists FAR CPS_LRU / RWL_mod, MitM_CTL, Enumerate and Inductive_inf runs but no Boolean-matrix NFA FAR run found by SAT.')
A('* Soundness: 0 of the 313 known halters is proved (they would be unsound); every certificate is a pair of Boolean-matrix automata checked by a separate program that shares no code with the search.')
A('* Strongest finding: FAR success is concentrated in machines that ran far under hashlife. Cumulatively over all stages, 10.2% (reach 1e10-1e11), 18.6% (1e11-1e12) and 31.6% (1e12-1e14) of such machines were proved, against 1.5-2.4% below 1e10 and 1.1% above 1e14. Every undecided machine has now been run at d=5 / 100,000 conflicts or deeper.')
A('')
A('2. WHAT WAS ALREADY DONE TO THIS LIST (and so what was not worth repeating)')
A('-'*100)
A('Wiki (BB(2,6) page, holdout stages): Ligocki enumeration to 22.3M, lr_enum_continue (10M, 100M steps), ~50 variants of mxdys main.exe deciders (MitM_CTL with RWL_mod / NG / CPS_LRU simulators), Enumerate.py with many block-mult / loops settings, CPS_Filter block sizes 1-3, FAR CPS_LRU (LRUH, H, tH, n; maxT up to 1e6), FAR RWL_mod, Inductive_inf.v (arith-seq, exploop), final row 391,055 -> 389,503 by MitM_CTL RWL_mod. Cyclers / translated cyclers / simple deciders are therefore long gone (and the project guide says they do not occur in the holdouts).')
A('Project repo (talahoho/bb26-holdouts): FAR (NFA, separate/shared), block CPS with history (bcps_h), blockdfa, repwl3, backward reasoning, ctl, wfar, bouncer, ruleset, rwlacc, with independent checkers. On the 501-machine slice 128 are Proved, 122 of them by deciders whose machines are no longer in the 389,503 list (the community removed them): only 6 proved machines of the project remain in the list, 4 of them FAR d=3/d=5, 1 ruleset, 1 blockdfa. backward reasoning proves 9.5% of random 2x6 machines but none of the list, i.e. it is exhausted.')
A('')
A('3. EXPERIMENTS BEFORE THE SWEEP (all on random samples of the current list; seeds in the scripts)')
A('-'*100)
A('3.1 Block CPS with history (bcps_h): C++ port written for this run (ns/bcps.cpp)')
A('   Exact port of tools/deciders/bcps_h.py: reproduces the project\'s context counts exactly (500270 b9 n3 LRU12: 47,103; 500480 b13 n3 LRU12: 6,345; 500053 b3 n4 h1: 92,444) at ~0.03 s instead of ~20 s, and its certificates are accepted by bcps_h_check.py. Those machines are no longer in the list.')
A('   Result on the current list: 0 proofs. 300 random machines at (b3 n2 h0), (b4 n3 h1), (b6 n3 h0), (b2 n3 LRU2); 150 random machines at (b8,b9,b10,b12,b14,b16) n3 with LRU 12/6 or h1, and (b3,b5) n4: all 0 proved, 30-60% hit the context/time limit, the rest reach a halting context in the abstraction. Conclusion: block CPS with history is exhausted on this list by the community CPS runs; it was dropped.')
A('3.2 FAR grid on a random 2,000-machine sample (python-sat Glucose4, conflicts = SAT conflict budget):')
for l in exp_table('exp/far1.jsonl','')[1:]: A(l)
for l in exp_table('exp/far2.jsonl','   (second run, first 1,000 of the same sample; d4_c100000 on 500)')[1:]: A(l)
A('   Shared automaton (classic FAR shape) and DFA variants: 0 proofs in 2,000 machines for d3s, d4s, d4D(1500), d6D, d8D. Independent L/R NFAs (the generalised form) are the only productive shape. d=2: NO_AUTOMATON (UNSAT) on all 100 machines tried. d=7 / 24k conflicts: 0 of 100 on the high-reach pocket.')
A('   Decision: stage 1 = d=4, 6000 conflicts (best yield per CPU-second: 0.8% at 0.12 s/machine; 24k conflicts gave 7 vs 5 proofs on the same 800 machines for 5x the time).')
A('3.3 Pilots on survivors (to choose later stages):')
for l in exp_table('exp/pilot2.jsonl','   on 1,500 random stage-1 survivors:')[0:]: A(l)
for l in exp_table('exp/pilot3.jsonl','   on 300 random machines of the high-reach pocket (reach 1e10-1e14, stage-2 survivors):')[0:]: A(l)
A('')
A('4. THE SWEEP: STAGES, PARAMETERS, COVERAGE, COST')
A('-'*100)
A('Driver: ns/nsweep.py (chunked, resumable, atomic outputs, journal; kill and re-run to resume), certificates per chunk, ns/verify_certs.py runs the project checker on every certificate, ns/ns_report.py gives intermediate reports at any time (python3 nsweep.py status | ns_report.py).')
A('%-4s %-34s %-30s %9s %8s %8s %9s %10s'%('Stage','FAR parameters','Input','machines','proved','yield','s/machine','core-s'))
tot_core=0
for s in stages:
    if s=='T': continue
    mp='%s/%s/meta.json'%(RUN,s)
    if not os.path.exists(mp): continue
    m=json.load(open(mp));sp=m['spec'];n=0;pr=0;secs=0.0
    for p in rows(s): n+=1;pr+=p[2]=='PROVED_NONHALT';secs+=float(p[3])
    tot_core+=secs
    inp=(s=='S5b' and 'all other undecided (reach desc.)') or (s=='S3b' and 'untried remainder') or sp.get('input_file') and 'pocket (reach 1e10-1e14)' or ('all non-halters' if sp.get('input','all')=='all' else 'survivors of '+sp['input'])
    if sp.get('shuffle'): inp+=' (random order)'
    par='d=%d NFA L/R, %d conflicts'%(sp['d'],sp['conflicts'])
    A('%-4s %-34s %-30s %9s %8d %7.2f%% %9.3f %10.0f'%(s,par,inp,'%d/%d'%(n,m['machines']),pr,100.0*pr/max(n,1),secs/max(n,1),secs))
A('Total CPU: %.0f core-seconds (%.1f core-hours); wall time ~30 h for S1-S4 plus ~9 further days for S5/S5b/S3b on 2 cores.'%(tot_core,tot_core/3600))
A('Coverage: S3 covers a random 66,000 of the 386,001 S2 survivors (it was paused for the pocket stages); S5 (pocket survivors, d5/100k) ran to completion; S5b (d5/100k on the 368,191 other machines still undecided after S1-S4) ran to completion; S3b (d5/24k on 302,591 untried machines) ran to completion. S3b proved 1,166 machines and every one of them is also proved by S5b (checked by script; a larger conflict budget is expected to find a superset), so S3b added 0 new machines (it serves as a completeness/consistency check). Result: all 378,909 machines still undecided were attempted at d=5 with 100,000 conflicts.')
A('')
A('5. RESULTS AND ANALYSIS')
A('-'*100)
A(open(RUN+'/analysis.txt').read())
A('')

A('5b. Proof rate per stage by prior hashlife reach (uniform effort per stage, so this is the clean comparison; the cumulative table above mixes effort because stages 4-5 only ran on the 1e10-1e14 pocket):')
reach=collections.defaultdict(float)
_SW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','machine_status_389503.tsv.gz')
import gzip as _gz
for l in list(_gz.open(_SW,'rt'))[1:]:
    p=l.rstrip('\n').split('\t')
    if len(p)>4 and p[4]:
        reach[p[1]]=float(p[4])
bins=[('<1e8',0,8),('1e8-1e9',8,9),('1e9-1e10',9,10),('1e10-1e11',10,11),('1e11-1e12',11,12),('1e12-1e14',12,14),('>=1e14',14,99)]
A('  %-10s'%'stage'+''.join('%-16s'%b[0] for b in bins))
for st in ('S1','S2','S3','S4','S5','S5b','S3b'):
    n=collections.Counter();pr=collections.Counter()
    for p in rows(st):
        r=reach.get(p[1],0.0)
        for nm,lo,hi in bins:
            if lo<=r<hi: n[nm]+=1;pr[nm]+=p[2]=='PROVED_NONHALT';break
    A('  %-10s'%st+''.join('%-16s'%('%d/%d %.1f%%'%(pr[b[0]],n[b[0]],100.0*pr[b[0]]/n[b[0]]) if n[b[0]] else '-') for b in bins))
A('  (S1: d4/6k on everything; S2: d5/6k on S1 survivors; S3: d5/24k random 17% of S2 survivors; S4: d5/24k pocket; S5: d5/100k pocket survivors; S5b: d5/100k on all other undecided machines; S3b: d5/24k completeness run, subsumed by S5b.)')
A('  Deep stage (d5/100k) on survivors, by reach: S5 pocket 4.8% / 9.2% / 14.5% at 1e10-1e11 / 1e11-1e12 / 1e12-1e14; S5b rest 1.6% (<1e8), 1.0% (1e8-1e9), 1.15% (1e9-1e10), 5.4% / 8.5% / 14.0% in the pocket bands still left, 0.6% at >=1e14. About 3.4-4.2 s per machine.')
A('  Reading: with identical effort (stage 1) the proof rate rises from 0.3-0.6% below 1e10 to 2.7%, 4.7% and 8.0% in 1e10-1e11, 1e11-1e12 and 1e12-1e14, then falls to 0.6% above 1e14; stage 2 shows the same shape. Machines that run long but not astronomically far are the ones FAR can close.')
A('')
A('6. WHAT REMAINS')
A('-'*100)
und=NTOT-NHAL-len(proved)
A('Undecided after this sweep: %d machines (389,503 list - 313 halters - %d proved non-halting). They are in undecided_machines.txt.gz. Every one of them was run at FAR d=5 with 100,000 conflicts (S5 or S5b) and ended LIMIT (budget exhausted) or NO_AUTOMATON; none was run at a larger budget.'%(und,len(proved)))
A('Measured returns at the deepest setting: roughly 0.6-1.6% per machine below 1e10 reach at ~4 s each, 5-15% in the 1e10-1e14 pocket. The marginal returns of further FAR runs at the same shape are therefore small except in the pocket. Not run (ideas, not results): (a) the pocket survivors at larger budgets (400k+ conflicts) or d=6/7; the earlier pilot showed d4/100k and d5/100k prove different subsets; (b) other deciders from the project (WFAR, CTL, RepWL, ruleset) on the pocket survivors; (c) analysis of what the proved long-running machines do (bouncers / counters), which would suggest a targeted decider for the remaining pocket.')
A('')
A('7. SOUNDNESS AND VERIFICATION')
A('-'*100)
A('* Search: far.py encodes "there are Boolean NFAs for the left half-tape and the right half-tape and weight matrices B[q,a] such that (i) the start configuration has weight 1, (ii) every halting cell has weight 0, (iii) a machine step never decreases weight" as one SAT instance (Glucose4 via python-sat, conflict-budget bounded so results do not depend on machine load).')
A('* Checker: far_check.py re-verifies the finite matrix inequalities from the certificate with no code shared with the search. Every proof counted here was accepted by it (%d accepted, 0 rejected). The checker is the project\'s own; I did not re-prove it. Nothing here is a Lean proof: status = Proved by certificate in the project\'s vocabulary, not Lean-formalised.'%okc)
A('* Negative control: FAR d=4 / 6000 conflicts on the 313 known halters: 313 LIMIT, 0 proved. No machine is both in the proved list and in the halter list (checked by script).')
A('* Duplicates: proved ids are unique; every proof is attributed to the first stage that found it.')
A('* The C++ bcps_h port (not used for proofs) was validated against the project\'s Python on context counts and via bcps_h_check.py.')
A('')
A('8. FILES (all in the delivered package)')
A('-'*100)
A('nonhalting_proved.tsv            machine_id, machine_code, stage, checker verdict for every proved machine')
A('undecided_machines.txt.gz        the machines still undecided (machine_id TAB code); input for any next stage')
A('far_certificates.zip             every certificate (one json per proof, matrices of the NFAs); re-check with verify_certs.py or far_check.py')
A('nonhalt_sweep_kit.zip            nsweep.py (resumable driver), stages.json, verify_certs.py, ns_report.py, analyze.py, farexp.py (grid experiments), bcps.cpp (C++ block CPS), final_report.py, run state (outputs/journal) to resume, experiment data')
A('')
A('9. CAVEATS')
A('-'*100)
A('* Stage 3 covers a random 66,000 of 386,001 survivors (its role was taken over by S5b/S3b); all other stages ran to completion. Time per machine is measured on 2 cores sharing a sandbox that was recycled repeatedly; results are budget-limited (conflicts), not wall-clock-limited, so restarts do not change them.')
A('* "Reach" comes from the earlier hashlife sweeps (different configs per machine); it is a rough activity measure, not a class label.')
A('* The wiki page was read through a text extraction that truncated at 118,008 characters; the stage list used above is from that page as extracted. I did not verify claims against the community spreadsheets.')
A('* A proof by FAR says nothing about HOW a machine behaves (counter, bouncer, ...). The reach correlation suggests many proved pocket machines are long-running but regular (consistent with FAR capturing regular tape languages), which is a hypothesis, not tested here.')
open('report_body.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(L)[:200])
