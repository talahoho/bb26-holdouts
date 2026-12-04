#include <string>
// ---------------- snapshot (root-exit configuration: tree DAG + level + pos + state + steps) ----------------
static vector<uint32_t> SNL,SNR,SMAP;
static uint32_t snapcp(uint32_t o,int lev){if(lev==0)return o;if(SMAP[o])return SMAP[o]-1;uint32_t l=snapcp(NL[o],lev-1),r=snapcp(NR[o],lev-1);uint32_t idx=K+(uint32_t)SNL.size();SNL.push_back(l);SNR.push_back(r);SMAP[o]=idx+1;return idx;}
static void snapsave(const char*fn,const char*code,uint32_t R,int l,u64 pos,int q,u128 steps){
  SNL.clear();SNR.clear();SMAP.assign((size_t)NN+1,0);uint32_t root=snapcp(R,l);
  string tmp=string(fn)+".tmp";FILE*f=fopen(tmp.c_str(),"wb");if(!f)return;
  fprintf(f,"HSN1\n%s\n%d %llu %d %llu %llu %zu %u\n",code,l,pos,q,(u64)(steps>>64),(u64)steps,SNL.size(),root);
  for(size_t i=0;i<SNL.size();i++){fwrite(&SNL[i],4,1,f);fwrite(&SNR[i],4,1,f);}
  fflush(f);fclose(f);rename(tmp.c_str(),fn);}
static bool snapload(const char*fn,const char*code,uint32_t&R,int&l,u64&pos,int&q,u128&steps){
  FILE*f=fopen(fn,"rb");if(!f)return false;char c2[200];int ll,qq;unsigned long long p,sh,sl;size_t cnt;unsigned root;
  if(fscanf(f,"HSN1\n%199s\n%d %llu %d %llu %llu %zu %u\n",c2,&ll,&p,&qq,&sh,&sl,&cnt,&root)!=8||strcmp(c2,code)){fclose(f);return false;}
  vector<uint32_t> ids(cnt);bool ok=true;
  for(size_t i=0;i<cnt&&ok;i++){uint32_t a,b;if(fread(&a,4,1,f)!=1||fread(&b,4,1,f)!=1){ok=false;break;}
    uint32_t x=a<(uint32_t)K?a:ids[a-K],y=b<(uint32_t)K?b:ids[b-K];ids[i]=mk(x,y);if(OOM){ok=false;break;}}
  fclose(f);if(!ok)return false;
  R=root<(uint32_t)K?root:ids[root-K];l=ll;pos=p;q=qq;steps=((u128)sh<<64)|sl;return true;}
struct Res{int status;u128 steps;int level;u64 nodes;double t;double r25,r50;u64 gcs_,calls,hits;int ext;bool resumed;};
static void resetTables(){
  if(GEN==0xFFFF){memset(HM,0,HMS*sizeof(MemoE));GEN=0;}GEN++;
  if(NN>(uint32_t)K&&(size_t)NN*6<NHS){for(uint32_t id=K;id<NN;id++){size_t i=hh(NL[id],NR[id])&(NHS-1);while(NHT[i]!=id+1)i=(i+1)&(NHS-1);NHT[i]=0;}}
  else memset(NHT,0,NHS*4);
  NN=K;}
static Res run1(const char*code,double secs,int l0,u64 phase,int maxext,const char*snap,double every){
  double ts=now();BASE=secs;DLN=ts+secs;ABORT=false;OOM=false;hlcalls=0;memohit=0;ACC=0;u64 g0=gcs;EXTN=0;MAXEXT=maxext;
  resetTables();
  BL[0]=0;for(int i=1;i<128;i++)BL[i]=mk(BL[i-1],BL[i-1]);
  int l=l0;uint32_t R=BL[l];u64 pos=(l>=16)?(phase<<(l-16)):(phase>>(16-l));int q=0;u128 steps=0;int status=0;bool resumed=false;
  if(snap){uint32_t R2;int l2,q2;u64 p2;u128 s2;if(snapload(snap,code,R2,l2,p2,q2,s2)){R=R2;l=l2;pos=p2;q=q2;steps=s2;resumed=true;}else{OOM=false;}}
  CURL=l;LMARK=l;double r25=0,r50=0,lastsnap=now();
  while(status==0){
    if(now()>DLN&&!(EXTN<MAXEXT&&NN<(uint64_t)MAXN*6/10&&CURL>=LMARK+2))break;
    if(NN>MAXN-MAXN/4)gc(R,l);
    Ent t=runAt(l,R,pos,q);
    if(t.status==1){steps+=t.steps;status=1;break;}
    if(t.status){if(ABORT)break;
      if(OOM){gc(R,l);if(NN>MAXN/2){status=9;break;}continue;}
      status=8;break;}
    steps+=t.steps;q=t.nq;R=t.nblk;
    double el=now()-ts;if(el<=secs*0.25)r25=lg(steps);if(el<=secs*0.5)r50=lg(steps);
    if(l>=62){status=8;break;}
    if(t.ex==0){R=mk(BL[l],R);pos=(1ull<<l)-1;} else {R=mk(R,BL[l]);pos=1ull<<l;}
    l++;CURL=l;
    if(snap&&now()-lastsnap>every){snapsave(snap,code,R,l,pos,q,steps);lastsnap=now();}
  }
  if(status==0&&ABORT)steps+=ACC;
  // on timeout without ABORT-based unwinding the config is consistent; save final snapshot for deep runs
  if(snap&&status==0&&!ABORT)snapsave(snap,code,R,l,pos,q,steps);
  return Res{status,steps,l,NN,now()-ts,r25,r50,gcs-g0,hlcalls,memohit,EXTN,resumed};}
static void emit(const char*code,int l0,u64 ph,const Res&r){char a[48];p128(r.steps,a);
  printf("%s\t%d:%llu\t%d\t%s\t%.3f\t%d\t%llu\t%llu\t%llu\t%llu\t%.4f\t%.2f\t%.2f\t%d\t%c%d\n",code,l0,ph,r.status,a,lg(r.steps),r.level,r.nodes,r.gcs_,r.calls,r.hits,r.t,r.r25,r.r50,r.ext,r.status==1?'A'+HQ:'-',r.status==1?HS:-1);fflush(stdout);}
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"usage:\n hlz B CHUNK base_secs maxext mb hl CFGS(level:phase,..) stop   (chunk lines: code[TAB ncfg])\n hlz S CODE level phase secs maxext mb hl SNAP EVERY\n");return 2;}
  bool batch=argv[1][0]=='B';
  if(batch){
    FILE*f=fopen(argv[2],"r");double secs=atof(argv[3]);int maxext=atoi(argv[4]);int mb=atoi(argv[5]),hl=atoi(argv[6]);
    vector<int> CL;vector<u64> CP;{char*p=argv[7];while(*p){int l=atoi(p);p=strchr(p,':');u64 ph=atoll(p+1);CL.push_back(l);CP.push_back(ph);p=strchr(p,',');if(!p)break;p++;}}
    int stop=atoi(argv[8]);
    MAXN=1u<<mb;NHS=(size_t)MAXN*2;NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHT=(uint32_t*)calloc(NHS,4);HMS=1ull<<hl;HM=(MemoE*)calloc(HMS,sizeof(MemoE));
    char line[300];
    while(fgets(line,sizeof line,f)){char*tab=strpbrk(line,"\t \r\n");int nc=(int)CL.size();if(tab){if(*tab=='\t'||*tab==' '){int v=atoi(tab+1);if(v>0&&v<nc)nc=v;}*tab=0;}
      if(!*line||!parse(line))continue;NN=K;
      for(int c=0;c<nc;c++){Res r=run1(line,secs,CL[c],CP[c],maxext,0,0);emit(line,CL[c],CP[c],r);if(r.status==1&&stop)break;}}
    return 0;}
  // single deep run with snapshots
  if(argc<11){fprintf(stderr,"S needs 10 args\n");return 2;}
  if(!parse(argv[2])){puts("parse");return 2;}
  int l0=atoi(argv[3]);u64 ph=atoll(argv[4]);double secs=atof(argv[5]);int maxext=atoi(argv[6]);int mb=atoi(argv[7]),hl=atoi(argv[8]);const char*snap=argv[9];double every=atof(argv[10]);
  MAXN=1u<<mb;NHS=(size_t)MAXN*2;NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHT=(uint32_t*)calloc(NHS,4);HMS=1ull<<hl;HM=(MemoE*)calloc(HMS,sizeof(MemoE));NN=K;
  Res r=run1(argv[2],secs,l0,ph,maxext,snap,every);emit(argv[2],l0,ph,r);fprintf(stderr,"resumed=%d\n",(int)r.resumed);return 0;}
