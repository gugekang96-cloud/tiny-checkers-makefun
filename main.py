import json,os,sys,urllib.error,urllib.request
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh";NB=9000
S=[-1]*128;J=[-1]*128
for q in range(32):
 r,f=q>>2,(q&3)*2+(q>>2&1)
 for d,(a,c) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r1,f1=r+a,f+c
  if 0<=r1<8 and 0<=f1<8:S[q*4+d]=r1*4+(f1>>1)
  r2,f2=r1+a,f1+c
  if 0<=r2<8 and 0<=f2<8:J[q*4+d]=r2*4+(f2>>1)
V={1:100,2:300,5:100,6:300};A=(0,2,4,7,11,16,24,0)
def D(p):return range(4)if p in(2,6)else(range(2)if p==1 else range(2,4))
def C(p,q):return(p==1 and q>=28)or(p==5 and q<4)
def jp(b,q,p,pa,ca,o):
 u=p>>2;n=0
 for d in D(p):
  l=J[q*4+d]
  if l<0 or b[l]:continue
  m=S[q*4+d];x=b[m]
  if not x or(x>>2)==u:continue
  n=1;b[m]=0;pa.append(l);ca.append(m)
  if C(p,l):o.append((tuple(pa),tuple(ca),1))
  else:jp(b,l,p,pa,ca,o)
  ca.pop();pa.pop();b[m]=x
 if not n and ca:o.append((tuple(pa),tuple(ca),0))
def gn(b,s):
 o=[]
 for q in range(32):
  p=b[q]
  if p and(p>>2)==s:b[q]=0;jp(b,q,p,[q],[],o);b[q]=p
 if o:return o
 for q in range(32):
  p=b[q]
  if not p or(p>>2)!=s:continue
  for d in D(p):
   t=S[q*4+d]
   if t>=0 and not b[t]:o.append(((q,t),(),C(p,t)))
 return o
def mk(b,m):
 pa,ca,cr=m;p=b[pa[0]];tk=[(x,b[x])for x in ca]
 for x in ca:b[x]=0
 b[pa[0]]=0;b[pa[-1]]=p+1 if cr else p
 return p,tk
def un(b,m,u):
 pa,ca,cr=m;p,tk=u;b[pa[-1]]=0;b[pa[0]]=p
 for x,y in tk:b[x]=y
def ev(b,s):
 t=0
 for q in range(32):
  p=b[q]
  if not p:continue
  v=V[p]+(3-abs((q&3)*2+(q>>2&1)-3.5))
  if p==1:v+=A[q>>2]+(3 if q<4 else 0)
  elif p==5:v+=A[7-(q>>2)]+(3 if q>=28 else 0)
  t+=v if(p>>2)==s else -v
 return t
T={};nd=0
def sr(b,s,dp,al,be,qt,pl):
 global nd;nd+=1
 if qt>=40:return 0
 ms=gn(b,s)
 if not ms:return-100000+pl
 if dp<=0:
  if not ms[0][1]:return ev(b,s)
  dp=1
 k=(bytes(b),s);e=T.get(k);tm=None
 if e and e[0]>=dp:
  _,v,fl,tm=e
  if fl==0:return v
  if fl==1:al=max(al,v)
  else:be=min(be,v)
  if al>=be:return v
 elif e:tm=e[3]
 ms.sort(key=lambda m:(m!=tm,-sum(V[b[x]]for x in m[1])))
 bs=-10**9;bm=ms[0];a0=al
 for m in ms:
  u=mk(b,m);v=-sr(b,s^1,dp-1,-be,-al,0 if m[1]else qt+1,pl+1);un(b,m,u)
  if v>bs:bs,bm=v,m
  if bs>al:al=bs
  if al>=be or nd>=NB:break
 T[k]=(dp,bs,0 if a0<bs<be else(1 if bs>=be else 2),bm)
 return bs
def nm(q):return F[(q&3)*2+(q>>2&1)]+str((q>>2)+1)
def ch(pos,legal):
 global nd
 pt=pos.split();cd={".":0,"b":1,"B":2,"w":5,"W":6}
 b=[cd.get(c,0)for c in pt[0][:32]];s=0 if pt[1]=="b"else 1
 qt=int(pt[2])if len(pt)>2 else 0
 ms=gn(b,s)
 if not ms:return legal[0]
 bm=ms[0];nd=0
 for dp in range(1,40):
  cur=None;cv=-10**9;al=-10**9
  for m in[bm]+[x for x in ms if x!=bm]:
   u=mk(b,m);v=-sr(b,s^1,dp-1,-10**9,-al,0 if m[1]else qt+1,1);un(b,m,u)
   if v>cv:cv,cur=v,m
   if v>al:al=v
   if nd>=NB:break
  if cur is not None and(dp==1 or nd<NB):bm=cur
  if nd>=NB:break
 tx="".join(nm(x)for x in bm[0])
 return tx if tx in legal else legal[0]
def po(pa,bd):
 rq=urllib.request.Request(E+pa,data=json.dumps(bd).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(rq)as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{pa}: HTTP {e.code} {e.read().decode(errors='replace')}")
while True:
 g=po("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":g=po("/move",{"game":g["game"],"move":ch(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
