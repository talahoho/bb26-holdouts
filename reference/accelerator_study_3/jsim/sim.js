const code=process.argv[2],secs=parseFloat(process.argv[3]);const W=[],D=[],N=[];let nq=0,p=0;
while(p<code.length){W.push([0,0]);D.push([0,0]);N.push([0,0]);for(let s=0;s<2;s++){const c0=code[p],c1=code[p+1],c2=code[p+2];W[nq][s]=c0=='-'?0:+c0;D[nq][s]=c1=='L'?-1:1;N[nq][s]=c2=='-'?-1:(c2=='Z'?-2:c2.charCodeAt(0)-65);p+=3;}nq++;if(code[p]=='_')p++;}
const Wf=new Int8Array(nq*2),Df=new Int8Array(nq*2),Nf=new Int8Array(nq*2);for(let q=0;q<nq;q++)for(let s=0;s<2;s++){Wf[q*2+s]=W[q][s];Df[q*2+s]=D[q][s];Nf[q*2+s]=N[q][s];}
const t=new Uint8Array(1<<26);let pos=1<<25,q=0,n=0,status=0;const dl=process.hrtime.bigint()+BigInt(Math.floor(secs*1e9));
outer:for(;;){for(let i=0;i<(1<<20);i++){const k=q*2+t[pos],nx=Nf[k];if(nx<0){if(nx==-2){t[pos]=Wf[k];n++;}status=1;break outer;}t[pos]=Wf[k];pos+=Df[k];q=nx;n++;}
 if(process.hrtime.bigint()>dl)break;if(pos<(1<<22)||pos>(1<<26)-(1<<22)){status=3;break;}}
console.log("RES status="+status+" steps="+n+" log="+(n>0?Math.log10(n):0));

