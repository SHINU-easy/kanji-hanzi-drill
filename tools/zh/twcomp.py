from twshape import *
from compose import aff
B=json.load(open('tw_match.json'));G={'t':H.get,'a':A.get,'h':h}
def bad(c,k):
    q,rv,d,_=match(c,k);x=sdiff(c,k,q,rv);return q,rv,d,[i for i,(a,r) in enumerate(x) if a>38 or r>1.9 or r<.5 or d[i]>150],sum(a for a,r in x)/len(x)
def order(c,q,rv):return {'strokes':[c['strokes'][j] for j in q],'medians':[c['medians'][j][::-1] if i in rv else c['medians'][j] for i,j in enumerate(q)]}
POOL={};SRCK={}
for k in MK:
    best=None
    for n,g in cands(k):
        q,rv,d,b,s=bad(g,k)
        if b or rv:continue
        v=s+d.mean()*.2-(12 if n=='t' else 0)
        if best is None or v<best[0]:best=(v,n,order(g,q,rv))
    if best:POOL[k]=best[2];SRCK[k]=best[1]
def run(todo):
    # 全部の画を1列に並べる
    PK=list(POOL);T=[];own=[];pos=[]
    for a,k in enumerate(PK):
        for i,s in enumerate(mt(k)):T.append(rs(s,7));own.append(a);pos.append(i)
    T=np.array(T,np.float32);own=np.array(own);pos=np.array(pos);NS=len(T);tp=np.array([0 if SRCK[PK[a]]=='t' else 6 for a in own],np.float32)
    out={}
    for k in todo:
        X=np.array([rs(s,7) for s in mt(k)],np.float32);N=len(X)
        D=np.stack([np.sqrt(((T-x)**2).sum(-1)).mean(-1) for x in X])  # N×NS
        # 向きのちがいも足す（短い点は弱く）
        dT=np.diff(T,axis=1);aT=np.arctan2(dT[...,1],dT[...,0]);dX=np.diff(X,axis=1);aX=np.arctan2(dX[...,1],dX[...,0])
        for i in range(N):D[i]+=40*np.abs((aT-aX[i]+np.pi)%(2*np.pi)-np.pi).mean(-1)
        D+=tp
        best={}
        for i in range(N):
            c=D[i].copy();mxs=D[i].copy()
            for L in range(1,N-i+1):
                if L>1:
                    # 同じ字の続きの画だけ
                    n=NS-L+1;c=c[:n]+D[i+L-1][L-1:];mxs=np.maximum(mxs[:n],D[i+L-1][L-1:]);ok=own[:n]==own[L-1:];cc=np.where(ok,c+mxs*.5,1e9)
                else:cc=c*1.5
                a=int(cc.argmin());best[i,i+L]=(float(cc[a]),a)
        f=[0]+[1e9]*N;bk=[0]*(N+1)
        for j in range(1,N+1):
            for i in range(j):
                v=f[i]+best[i,j][0]+130
                if v<f[j]:f[j]=v;bk[j]=i
        seg=[];j=N
        while j:seg.append((bk[j],j));j=bk[j]
        S=[];M=[];how=[]
        for i,j in seg[::-1]:
            a=best[i,j][1];y=PK[own[a]];p=int(pos[a]);u=T[a:a+j-i].reshape(-1,2);v=X[i:j].reshape(-1,2);w=[]
            for ax in (0,1):
                r=np.ptp(u[:,ax]);
                if r<220:sc=1.
                else:sc=float(np.clip(((u[:,ax]-u[:,ax].mean())*(v[:,ax]-v[:,ax].mean())).sum()/((u[:,ax]-u[:,ax].mean())**2).sum(),.75,1.3))
                w.append((sc,(v[:,ax].mean()+0),(u[:,ax].mean()+0)))
            # 2048の枠（下向き負）→ 1024の枠
            f2=lambda x,y,w=w:(w[0][1]/2+(x-w[0][2]/2)*w[0][0],(w[1][1]+1800)/2+(y-(w[1][2]+1800)/2)*w[1][0])
            s,m=aff(POOL[y],range(p,p+j-i),f2);S+=s;M+=m;how.append(f'{y}{p+1}-{p+j-i}')
        g={'strokes':S,'medians':M};q,rv,d,b,s=bad(g,k)
        out[k]=(g,' '.join(how),round(f[N]/N),[x+1 for x in b],list(map(int,q))!=list(range(N)))
    return out
if __name__=='__main__':
    import sys
    todo=[k for k in MK if k not in POOL];base=dict(POOL);res={}
    for rnd in range(2):
        out=run(todo)
        for k,v in out.items():
            if k not in res or (len(v[3]),v[2])<(len(res[k][3]),res[k][2]):res[k]=v
        good=[k for k in res if not res[k][3] and not res[k][4] and res[k][2]<115]
        for k in good:POOL[k]=res[k][0];SRCK[k]='c'
        todo=[k for k in res if k not in good];print(rnd,'良',len(good),'残',len(todo),flush=True)
    fin={}
    for k in base:fin[k]=[SRCK[k],base[k],'',[]]
    for k,v in res.items():
        L=[(len(v[3])*20+v[2]*.25+(15 if v[4] else 0),'c',v[0],v[1],v[3])]
        for n,g in cands(k):
            q,rv,d,b,s=bad(g,k);L.append((len(b)*20+s+d.mean()*.15+(8 if rv else 0),n,order(g,q,rv),'',[x+1 for x in b]))
        w=min(L,key=lambda t:t[0]);fin[k]=[w[1],w[2],w[3],w[4],round(w[0])]
    json.dump(fin,open('tw_fin.json','w'),ensure_ascii=False)
    print(collections.Counter(v[0] for v in fin.values()));print('印あり',[(k,v[0],v[3],v[4]) for k,v in fin.items() if v[3]])
