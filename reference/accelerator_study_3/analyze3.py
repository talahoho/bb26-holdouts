import json,collections,statistics as st,sys
sys.path.insert(0,'.')
FAM={}
for fam,ts in dict(direct="plain thread bits regc packed bitscan java node",compiled="jit jitscan win6 win10",cascade="cascade",sweep="sweep sweepx",block="mac6 macopt macbig multi ens var smart phase",hashlife="hl6 hl10 hlauto",ligocki="ligocki",inductive="ind_base ind_desc ind_nofam ind_b2 ind_b4 ind_eager",longitudinal="lgedge lgroll lgsync lgquad lgrec").items():
    for t in ts.split(): FAM[t]=fam
main={}
for l in open('results3/holdout_main3.jsonl'): d=json.loads(l); main[d['idx']]=d
main=list(main.values()); LG=['lgedge','lgroll','lgsync','lgquad']
print("machines",len(main),"mean wall %.2f max %.2f"%(st.mean(d['wall'] for d in main),max(d['wall'] for d in main)))
print("decided by exact/inductive tool:",[(d['idx'],d['decided']) for d in main if d['decided']])
und=[d for d in main if not d['decided']]
bt=collections.Counter(d['best_tool'] for d in und); print("\nFINAL best exact tool:",bt.most_common()); print("distinct tools best somewhere:",len(bt))
fb=collections.Counter(FAM[d['best_tool']] for d in und); print("by family:",fb.most_common())
lg=[d['best_log'] for d in und]; q=st.quantiles(lg,n=4); print("\nexact reach log10: median %.2f q1 %.2f q3 %.2f min %.2f max %.2f"%(st.median(lg),q[0],q[2],min(lg),max(lg)))
print("top reach:",[(d['idx'],d['best_tool'],round(d['best_log'],1)) for d in sorted(und,key=lambda d:-d['best_log'])[:8]])
p1w=collections.Counter(); near=collections.Counter(); nt=0
EXACT=[t for t in FAM if t not in LG and t!='lgrec']
for d in und:
    c={t:v[1] for t,v in d['p1'].items() if t in EXACT and v[0] in (0,3,5,8,9)}
    if not c: continue
    b=max(c.values()); nt+=1
    for t,v in c.items():
        if v>=b-0.005: p1w[t]+=1
        if v>=b-0.1: near[t]+=1
print("\n20ms-slice winners:",p1w.most_common()); print("20ms-slice within 0.1 log of best:",near.most_common(12))
pl=[d['p1']['plain'][1] for d in und]; print("plain @20ms median %.2f"%st.median(pl))
ext=[d for d in und if d['ext_log']>0]; sat=[d for d in ext if d['ext_log']>=28.9]
print("\nlongitudinal tools jumped on",len(ext),"machines; saturated (1e29) on",len(sat),"; ext tool counts",collections.Counter(d['ext_tool'] for d in ext).most_common())
ahead=[d for d in ext if d['ext_log']>d['best_log']+0.5]; print("ext reach beyond exact reach by >0.5 log10:",len(ahead))
# per-longitudinal-tool: machines jumped, saturated, rollbacks visible in notes not stored; use lg_status
for t in LG:
    j=[d for d in und if d['lg_status'].get(t,[0,0,0])[2]>0]; s=[d for d in j if d['lg_status'][t][2]>=28.9]
    print("  %-8s jumped %3d saturated %3d status7 %d"%(t,len(j),len(s),sum(1 for d in und if d['lg_status'].get(t,[0])[0]==7)))
print("record-time fits: recurrence",sum(1 for d in main if d.get('rec') and d['rec']['recurrence']),"poly",sum(1 for d in main if d.get('rec') and d['rec']['poly']))
# agreement between saturated sets
sets={t:{d['idx'] for d in und if d['lg_status'].get(t,[0,0,0])[2]>=28.9} for t in LG}
allsat=set().union(*sets.values()); print("union of saturated machines:",len(allsat),"intersection:",len(set.intersection(*sets.values())))
json.dump(dict(sat={t:sorted(v) for t,v in sets.items()}),open('results3/sat_sets.json','w'))

