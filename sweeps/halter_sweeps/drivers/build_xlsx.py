import json,collections
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as CL
exec(open('xl/prep.py').read().split('# config attribution')[0])
A=json.load(open('attrib.json')); CF=json.load(open('xl/cfgs.json'))
newS3={}
for l in open('s3/run/halters_new.tsv').read().splitlines()[1:]:
    p=l.split('\t'); newS3[p[1]]=p[3]
S5=set(l.split('\t')[1] for l in open('s3/run5/halters_new.tsv').read().splitlines()[1:])
h100=set(l.split()[1] for l in open('hashlife halters.txt').read().splitlines()[1:])
SN={'S1-P1':'S1 Pass 1','S1-P2':'S1 Pass 2','S1-P3':'S1 Pass 3','S1-SW2':'S1 Sweep 2','S2-A':'S2 Stage A','S2-B':'S2 Stage B','S2-Bp':"S2 Stage B'",'S2-D':'S2 Stage D',
    'S2c':'S3 S2c (hlz confined)','S3':'S3 hlz portfolio','S4':'S3 S4 deep','S5':'S5 fresh-parameter sweep'}
rows=[]
for c,(idx,st) in H.items():
    if c in A['first']:
        first=A['first'][c]; allf=A['allf'][c]; sess=1 if c in h100 else 2; cfg=''
    elif c in S5:
        first='S5'; allf=['S5']; sess=4; cfg=CF[c]['S5'][0]
    else:
        fb=newS3[c].split(','); first=fb[0]; allf=fb; sess=3
        cfg='; '.join(f"{s}: {CF[c][s][0]}" for s in fb if s in CF[c]) if len(fb)>1 else CF[c][fb[0]][0]
    rows.append(dict(c=c,idx=idx,st=st,sess=sess,first=first,allf=allf,cfg=cfg,cell=list(cell[c])[0]))
rows.sort(key=lambda r:r['st'])
assert len(rows)==313
F='Arial'
hf=Font(name=F,bold=True,color='FFFFFF'); hfill=PatternFill('solid',fgColor='1F3864')
nf=Font(name=F); bf=Font(name=F,bold=True); inp=Font(name=F,color='0000FF')
wrap=Alignment(wrap_text=True,vertical='top')
wb=Workbook()
def hdr(ws,r,cols,widths=None):
    for i,h in enumerate(cols,1):
        c=ws.cell(r,i,h); c.font=hf; c.fill=hfill; c.alignment=Alignment(wrap_text=True,vertical='center')
    if widths:
        for i,w in enumerate(widths,1): ws.column_dimensions[CL(i)].width=w
def font_all(ws):
    for row in ws.iter_rows():
        for c in row:
            if c.font==Font() or c.font.name!=F: 
                c.font=Font(name=F,bold=c.font.bold,color=c.font.color,size=c.font.size)
# ---- All_Halters
wa=wb.active; wa.title='All_Halters'
cols=['Machine ID (line in holdout list)','Machine code','Halt step (exact)','Halt step (numeric approx.)','log10 steps','Session','First-deciding sweep/stage','All stages that found it','First-halting hashlife config (level:phase/65536)','Halt cell (state+symbol read)','Halt state','Symbol read at halt','# undefined (---) transitions in machine','Multiple undefined?']
hdr(wa,1,cols,[14,40,26,20,10,9,26,34,30,14,9,10,16,12])
for i,r in enumerate(rows,2):
    wa.append([r['idx'],r['c'],str(r['st']),f'=VALUE(C{i})',f'=LOG10(D{i})',r['sess'],SN[r['first']],', '.join(SN[s] for s in r['allf']),r['cfg'] or 'n/a (hlb/hlx sweeps: config not recorded per machine)',r['cell'],f'=LEFT(J{i},1)',f'=VALUE(MID(J{i},2,1))',f'=(LEN(B{i})-LEN(SUBSTITUTE(B{i},"---","")))/3',f'=IF(M{i}>1,"YES","no")'])
    wa.cell(i,4).number_format='0.000E+00'; wa.cell(i,5).number_format='0.00'
    wa.cell(i,3).alignment=Alignment(horizontal='right')
    for j in range(1,15): wa.cell(i,j).font=nf
wa.freeze_panes='C2'; wa.auto_filter.ref=f'A1:N{len(rows)+1}'
for j in (2,): 
    for i in range(2,len(rows)+2): wa.cell(i,j).font=Font(name='Consolas')
last=len(rows)+1
# ---- Sweeps
ws=wb.create_sheet('Sweeps')
sc=['Session','Stage','Tool','Scope (machines run)','Parameters / configs (level:phase/65536)','Budget per config','Table sizes / notes','Cost (wall or core-s)','Halters it found (any)','Halters first found here (decided)','Type']
hdr(ws,1,sc,[8,16,10,40,60,22,34,22,13,14,16])
sw=[
(1,'S1 Pass 1','hlb','Full list, 389,503','(16,21845)','10 ms','2^18 nodes / 2^17 memo','1,953 s wall','S1-P1','Full sweep'),
(1,'S1 Pass 2','hlb','5,853 survivors (Pass 1 reach >=1e10, non-zero status, or reach <1e5)','(16,21845)(12,40000)(16,1000)(10,60001)(14,65000)(16,50000)','40 ms each','2^20 / 2^19','690 s wall','S1-P2','Narrow re-run'),
(1,'S1 Pass 3','hlb2','5,727 survivors (5,853 minus 104 level-cap machines and Pass 2 halters)','(8,30000)(18,12345)(20,50001)(14,8000)(12,2222)(16,33333)(10,47000)(18,55555)(13,17000)(20,3000)','60 ms each','2^21 / 2^20','1,714 s wall','S1-P3','Narrow re-run'),
(1,'S1 Sweep 2','hlb2','Full list, 389,503','(8,30000)+(18,12345)','8 ms each','2^18 / 2^17','3,121 s wall','S1-SW2','Full sweep'),
(2,'S2 Stage A','hlx','Full list, 389,503 (also tiering T1 18,564 / T2 370,822 / cap 76)','(16,33333)','4 ms','Profile-based tiering','~14 min wall','S2-A','Full sweep (profile)'),
(2,'S2 Stage B','hlx','Tier T1, 18,564 machines','(8,30000)+(18,12345)','40 ms each','2^20 / 2^19','2 cores','S2-B','Narrow (tiered)'),
(2,'S2 Stage C','hlx','Tier T2, 370,822 machines','(8,30000)','4 ms','','2 cores','S2-C','Full sweep (rest)'),
(2,"S2 Stage B'","hlx",'T1b: 8,687 promising from Stage C','(18,12345)+(16,33333)','40 ms each','','2 cores',"S2-Bp",'Narrow (tiered)'),
(2,'S2 Stage D','hlx','2,086 steep-growth machines (reach gain >=1 order from 50% to 100% of budget)','(16,21845)+(9,62000)','250 ms each','2^22 / 2^21','2 cores','S2-D','Narrow (targeted)'),
(3,'S3 S1 (screen)','hcasc','Full list minus known halters, 389,355','Cascade k=9/9','4 ms','2^14 table','~1,950 core-s',None,'Width screen (0 halters)'),
(3,'S3 S2a','hcasc','24,553 narrow-tape machines (width<=45, S1 reach>=1e8)','Cascade k=14/14','60 ms','','','S2a','Narrow (0 halters)'),
(3,'S3 S2b','hcasc','24,537 machines','Cascade k=20/20','0.1 s','Diagnostic only: 21,870 never leave 41-cell window within 2M-step cap','','S2b','Diagnostic (0 halters)'),
(3,'S3 S2c (hlz confined)','hlz','24,537 confined/bounded-width machines','(16,33333)','0.15 s, no extension','','','S2c','Narrow (targeted)'),
(3,'S3 hlz portfolio','hlz','Everything (tiered by prior reach): top 6% 23,361 x12 configs; next 24% 93,445 x6; rest 272,549 x3','18:12345, 9:62000, 15:26000, 16:33333, 16:21845, 8:30000, 10:47000, 13:17000, 12:2222, 14:8000, 20:50001, 18:55555 (in that order)','12 ms base, health extension up to 4','','~23,900 core-s','S3','Full sweep (tiered)'),
(3,'S3 S4 deep','hlz','Top 150 alive candidates','16:33333, 18:12345, 8:30000, 9:62000, 15:26000, 16:21845','4 s each, maxext 8','2^22 / 2^21','','S4','Narrow (deep)'),
(4,'S4 pilots','hlz','271 known halters (config-quality test)','72 fresh configs: levels 9,11,15,17,19,21 and 5,6,7,8,10,12 x offsets 7000,19000,28000,38000,51000,59000','20 ms, ext 2','','','Pilot','Parameter selection'),
(4,'S5 fresh-parameter sweep','hlz','389,232 machines; top 30% most-alive (116,769) up to 6 configs, rest 4 (reduced to 3 from chunk 234)','5:51000, 5:7000, 7:28000, 6:7000, 5:59000, 9:19000','15 ms base, ext 4','2^19 / 2^17','~36,000 core-s (~5.2 h)','S5','Full sweep (tiered)'),
]
cnt_any=collections.Counter(); cnt_first=collections.Counter()
for r in rows:
    for s in r['allf']: cnt_any[s]+=1
    cnt_first[r['first']]+=1
for i,s in enumerate(sw,2):
    key=s[8]
    ws.append([s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7],None,None,s[9]])
    if key and key!='Pilot':
        ws.cell(i,9,f'=SUMPRODUCT(--ISNUMBER(SEARCH(", "&B{i}&",",", "&All_Halters!$H$2:$H${last}&",")))')
        ws.cell(i,10,f'=COUNTIF(All_Halters!$G$2:$G${last},B{i})')
    else:
        ws.cell(i,9,0 if key is None or key=='Pilot' else None); ws.cell(i,10,0)
    for j in range(1,12): ws.cell(i,j).alignment=wrap
# fix: S2 stage C found 0, B vs Bp wildcard collisions handled below
n=len(sw)+1
ws.cell(n+1,8,'Total decided'); ws.cell(n+1,10,f'=SUM(J2:J{n})'); ws.cell(n+1,8).font=bf; ws.cell(n+1,10).font=bf
ws.cell(n+2,8,'Check vs All_Halters'); ws.cell(n+2,10,f'=COUNTA(All_Halters!B2:B{last})')
ws.cell(n+4,1,'Notes').font=bf
for k,t in enumerate([
 'Hashlife config = (initial root level, head start phase/65536). A configuration is one tape alignment; diversity of configs matters more than time per config (failures on known halters are alignment-driven GC thrash, not slowness).',
 'Halt step excludes the halting (undefined) transition itself.',
 '"Halters it found (any)" counts machines whose All_Halters stage list names the stage; "decided" counts machines for which it was the first stage to find them (decided column sums to 313).',
 'S2 Stage E (T1 plateau machines with 3 new configs) was started but killed by an interruption and never completed - no results from it.',
 'S3 S1 and S2a/S2b are Cascade (head-centred window memo) stages and found no halters; S2b is a width diagnostic (window never exits within the 2M-step cap).',
 'Per-stage found counts for S1 Pass 1/2/3 and Sweep 2 are first-found (new) counts as recorded in the session logs.'],n+5):
    ws.cell(k,1,t).alignment=Alignment(wrap_text=False)
ws.freeze_panes='C2'
# ---- Narrow_Searches
wn=wb.create_sheet('Narrow_Searches')
hdr(wn,1,['Narrow / targeted search','Selection rule','Machines searched','Configs','Halters found','Decided (new)','What it taught'],[26,60,16,40,12,12,60])
ns=[
('S1 Pass 2','Pass 1 survivors: reach >=1e10, non-zero status, or reach <1e5',5853,'6 configs x 40 ms','S1 Pass 2','Config diversity finds halters Pass 1 missed.'),
('S1 Pass 3','Pass 2 survivors minus 104 level-cap machines',5727,'10 configs x 60 ms','S1 Pass 3','Diminishing returns (5 new).'),
('S2 Stage B',"Profile tier T1 (reach>=1e8.5 or level>=24 or reach>=1e8 with hit>=0.6)",18564,'(8,30000)+(18,12345), 40 ms','S2 Stage B','Largest single yield of any narrow stage (38 new).'),
("S2 Stage B'",'T1b: promising machines from Stage C',8687,'(18,12345)+(16,33333), 40 ms',"S2 Stage B'",''),
('S2 Stage D','Steep-growth machines (>=1 order of reach gain between 50% and 100% of budget)',2086,'(16,21845)+(9,62000), 250 ms','S2 Stage D','Growth-rate targeting works (3 new of 2,086).'),
('S3 S2a/S2b (Cascade)','Narrow-tape machines (width<=45 and reach>=1e8)',24553,'Cascade k=14, k=20','S3 S2a',"Cascade can't resolve confined (counter-like) machines: 0 halters."),
('S3 S2c (hlz)','Same confined set',24537,'(16,33333), 0.15 s','S3 S2c (hlz confined)','Smart hashlife finds halters in confined machines (54, 53 unique).'),
('S3 S4 deep','Top 150 alive candidates after S3 portfolio',150,'6 configs x 4 s, ext 8','S3 S4 deep','4 halters, including 1.83e20 steps (largest of session 3).'),
]
for i,x in enumerate(ns,2):
    wn.append([x[0],x[1],x[2],x[3],f'=SUMPRODUCT(--ISNUMBER(SEARCH(", {x[4]},",", "&All_Halters!$H$2:$H${last}&",")))',f'=COUNTIF(All_Halters!$G$2:$G${last},"{x[4]}")',x[5]])
    for j in range(1,8): wn.cell(i,j).alignment=wrap; wn.cell(i,j).font=nf
    wn.cell(i,3).font=inp; wn.cell(i,3).number_format='#,##0'
# ---- Per_Sweep_Halters
wp=wb.create_sheet('Per_Sweep_Halters')
hdr(wp,1,['Stage','Machine ID','Machine code','Halt step (exact)','Role','Halting config (where recorded)','Halt cell'],[26,14,40,26,16,30,10])
rp=[]
for r in rows:
    for s in r['allf']:
        cf=''
        if s in CF.get(r['c'],{}): cf=CF[r['c']][s][0]
        rp.append((SN[s],r['idx'],r['c'],str(r['st']),'decided (first)' if s==r['first'] else 'also found',cf,r['cell']))
order={v:i for i,v in enumerate(SN.values())}
rp.sort(key=lambda x:(order[x[0]],x[4]!='decided (first)',float(x[3])))
for x in rp: wp.append(list(x))
for row in wp.iter_rows(min_row=2):
    for c in row: c.font=nf
    row[3].alignment=Alignment(horizontal='right')
wp.freeze_panes='A2'; wp.auto_filter.ref=f'A1:G{len(rp)+1}'
# ---- Halt_Cells
wh=wb.create_sheet('Halt_Cells')
hdr(wh,1,['Halt state','Symbol read']+[f'Sym {s}' for s in range(6)]+['Total'],[12,12]+[9]*7)
wh.cell(1,1).value='State \\ symbol read at halt'
for k,stt in enumerate('AB'):
    r=k+2; wh.cell(r,1,stt).font=bf
    for s in range(6):
        wh.cell(r,3+s,f'=COUNTIFS(All_Halters!$K$2:$K${last},$A{r},All_Halters!$L$2:$L${last},{s})')
    wh.cell(r,9,f'=SUM(C{r}:H{r})')
wh.cell(4,1,'Total').font=bf
for j in range(3,10): wh.cell(4,j,f'=SUM({CL(j)}2:{CL(j)}3)')
wh.cell(6,1,'Halt cell by session').font=bf
for j,h in enumerate(['Session','Halters','Halt in A','Halt in B','Min log10 steps','Max log10 steps'],1):
    c=wh.cell(7,j,h); c.font=hf; c.fill=hfill
for s in range(1,5):
    r=7+s
    wh.cell(r,1,s)
    wh.cell(r,2,f'=COUNTIF(All_Halters!$F$2:$F${last},A{r})')
    wh.cell(r,3,f'=COUNTIFS(All_Halters!$F$2:$F${last},A{r},All_Halters!$K$2:$K${last},"A")')
    wh.cell(r,4,f'=COUNTIFS(All_Halters!$F$2:$F${last},A{r},All_Halters!$K$2:$K${last},"B")')
    wh.cell(r,5,f'=_xlfn.MINIFS(All_Halters!$E$2:$E${last},All_Halters!$F$2:$F${last},A{r})'); wh.cell(r,5).number_format='0.00'
    wh.cell(r,6,f'=_xlfn.MAXIFS(All_Halters!$E$2:$E${last},All_Halters!$F$2:$F${last},A{r})'); wh.cell(r,6).number_format='0.00'
wh.cell(12,1,'Total'); wh.cell(12,2,'=SUM(B8:B11)'); wh.cell(12,3,'=SUM(C8:C11)'); wh.cell(12,4,'=SUM(D8:D11)')
wh.cell(14,1,'Halt cell = (state, symbol read) whose transition is undefined (---). Symbols 0-5 (6 symbols), states A-B (2 states).')
for row in wh.iter_rows():
    for c in row:
        if c.font.name!=F: c.font=Font(name=F,bold=c.font.bold,color=c.font.color)
# ---- Multi_Undefined
wm=wb.create_sheet('Multi_Undefined')
wm['A1']='Halts and machines with multiple undefined (---) transitions'; wm['A1'].font=Font(name=F,bold=True,size=13)
hdr(wm,3,['# undefined cells in machine','Machines in holdout list','Halters found (from All_Halters)','Note'],[30,24,30,70])
dist={1:380904,2:8046,3:542,4:11}
for i,(k,v) in enumerate(dist.items(),4):
    wm.cell(i,1,k); wm.cell(i,2,v).font=inp; wm.cell(i,2).number_format='#,##0'
    wm.cell(i,3,f'=COUNTIF(All_Halters!$M$2:$M${last},A{i})')
    wm.cell(i,4,'Count from awk scan of the full holdout list (hardcoded input).' if k==1 else '')
wm.cell(8,1,'Total'); wm.cell(8,2,'=SUM(B4:B7)'); wm.cell(8,3,'=SUM(C4:C7)')
wm.cell(8,2).number_format='#,##0'
wm['A10']='Result: none of the 313 halters has more than one undefined transition; every halter has exactly one ---, so the halt cell is unambiguous.'
wm['A11']='8,599 machines in the list do have 2-4 undefined cells (sheet Multi_Undef_Machines); the sweeps ran them like any other and they halt at the first undefined cell reached, but none halted in any sweep.'
wm['A12']='Halting state/symbol for every halter are on All_Halters (cols J-L) and summarised on Halt_Cells.'
# machines list
wl=wb.create_sheet('Multi_Undef_Machines')
hdr(wl,1,['Machine ID (line in holdout list)','Machine code','# undefined cells','Undefined cells (state+symbol)','Halted in any sweep?'],[16,40,12,34,14])
for i,l in enumerate(open('in/2x6_holdouts_389503.txt').read().splitlines(),1):
    c=l.split()[0] if l.strip() else ''
    u=undef(c)
    if len(u)>1: wl.append([i,c,len(u),', '.join(u),'no'])
for row in wl.iter_rows(min_row=2):
    for c in row: c.font=nf
wl.freeze_panes='A2'; wl.auto_filter.ref=f'A1:E{wl.max_row}'
for row in wm.iter_rows():
    for c in row:
        if c.font.name!=F: c.font=Font(name=F,bold=c.font.bold,color=c.font.color,size=c.font.size)
for r in range(1,13):
    pass
# ---- README
wr=wb.create_sheet('README',0)
lines=[
('Holdout 2x6 halter workbook',True),
('Source list: 2x6_holdouts_389503.txt (389,503 machines). Machine ID = 1-based line number in that file (not the project 5000xx numbering).',False),
('Scope: separate from the BB(2,6) project; nothing here was saved to the project.',False),
('',False),
('Sheets',True),
('All_Halters - the 313 halters: ID, code, exact halt step, session, first-deciding stage, all stages that found it, first-halting config, halt cell (state + symbol read), # undefined transitions.',False),
('Sweeps - every sweep/stage with tool, scope, parameter choices, budgets, cost, and halters found / decided per stage (counts are formulas over All_Halters).',False),
('Narrow_Searches - the targeted re-runs (survivor tiers, steep-growth, confined machines, deep top-150) and what each found.',False),
('Per_Sweep_Halters - long list: one row per (stage, halter), marking which stage decided (first) and which also found it.',False),
('Halt_Cells - counts of halting state/symbol, plus per-session summary.',False),
('Multi_Undefined - halts with multiple undefined transitions (answer: none; see sheet) and list-wide distribution. Multi_Undef_Machines lists the 8,599 multi-undefined machines.',False),
('',False),
('Definitions',True),
('Halt step: number of steps executed before reaching the undefined transition (the halting transition itself is not counted).',False),
('Halt cell: the (state, symbol read) cell of the machine code that is --- . Code layout: states separated by _, each state has 6 symbol entries of 3 characters (write, move, next state).',False),
('Hashlife config (level:phase): initial root level of the hash-consed tree tape and head start position (phase out of 65536). Different configs give different alignments; this was the main driver of success.',False),
('Exact steps are stored as text because the largest (182,718,516,355,685,560,650) exceeds Excel 15-digit numeric precision; the approx. numeric column is VALUE() of the text.',False),
('',False),
('Headline numbers',True),
('Total halters',False),('Session 1 (hashlife, 4 passes)',False),('Session 2 (adaptive stages)',False),('Session 3 (Cascade + smart hashlife)',False),('Session 4 (fresh-parameter sweep)',False),
('Largest halt step (approx.)',False),('Largest halt machine',False),
('',False),
('Verification',True),
('Every halter was confirmed by multiple hashlife configurations agreeing (hlz, hlx, cfgchk) with 0 step-count mismatches; all halters under 5e10 steps that were tested were also matched by a plain C simulator. Halt cells here were re-derived by re-running all 313 with hlz (all configs agree; the cell is an undefined --- in the code for every machine).',False),
('Machine 1RB2RB5RA4LA2LA2LB_2LA---3RB3RA2RB3LA (826,106,395,176 steps) halted under 14 of 70+ configs, all agreeing.',False),
('Not decided: the sweeps are bounded-time heuristics. A machine not listed here is simply not shown to halt by these configs; it is not proven non-halting.',False),
('',False),
('Parameter choices - rationale',True),
('Config order was chosen from pilot results on known halters: fresh-only greedy union covered 200 of 271 halters vs 160 for the old configs; (5,51000) alone halted 130/271.',False),
('Tiering by prior reach (how far a machine got in earlier cheap runs) spends the budget on machines still "alive" and growing; confined bounded-width machines needed the smart hashlife with health extension, not Cascade.',False),
('Checkpointing: chunked stages with append-only journal and atomic outputs, so runs can resume after a session break.',False),
('',False),
('Tools: hlb, hlb2, hlx, cfgchk, plain, plain2, hcasc, hlz, brent, plain31 (delivered as zips earlier). Colour key: blue text = hard-coded input from session logs; black = formulas.',False),
]
for i,(t,b) in enumerate(lines,1):
    c=wr.cell(i,1,t); c.font=Font(name=F,bold=b,size=14 if i==1 else 11)
wr.column_dimensions['A'].width=60; wr.column_dimensions['B'].width=34
# headline formulas
def rowof(t): return [i for i,(x,_) in enumerate(lines,1) if x==t][0]
r=rowof('Total halters'); wr.cell(r,2,f'=COUNTA(All_Halters!B2:B{last})')
for k,t in enumerate(['Session 1 (hashlife, 4 passes)','Session 2 (adaptive stages)','Session 3 (Cascade + smart hashlife)','Session 4 (fresh-parameter sweep)'],1):
    wr.cell(rowof(t),2,f'=COUNTIF(All_Halters!F2:F{last},{k})')
wr.cell(rowof('Largest halt step (approx.)'),2,f'=MAX(All_Halters!D2:D{last})'); wr.cell(rowof('Largest halt step (approx.)'),2).number_format='0.000E+00'
wr.cell(rowof('Largest halt machine'),2,f'=INDEX(All_Halters!B2:B{last},MATCH(MAX(All_Halters!D2:D{last}),All_Halters!D2:D{last},0))')
wr.column_dimensions['B'].width=48
for row in wr.iter_rows():
    for c in row:
        if c.font.name!=F: c.font=Font(name=F,bold=c.font.bold,size=c.font.size)
for ws_ in (wb['Sweeps'],wb['Narrow_Searches'],wa):
    ws_.row_dimensions[1].height=32
wb.save('xl/holdout_2x6_halters.xlsx')
