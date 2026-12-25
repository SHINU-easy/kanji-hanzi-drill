import sys
from twcomp import *
def main(part):
    F=json.load(open('tw_fin.json'))
    for k,v in F.items():
        if v[0]!='c' or not (v[3] or v[4]>=36):POOL[k]=v[1] if not v[3] else POOL.get(k);SRCK[k]=v[0]
    for k in [k for k in POOL if POOL[k] is None]:del POOL[k]
    todo=[k for k in F if len(F[k])>4 and (F[k][3] or F[k][4]>=36)];mine=todo[part::2] if len(sys.argv)<3 else list(sys.argv[2]);[POOL.pop(k,None) for k in mine];print(len(todo),len(mine),flush=True)
    PK=list(POOL);T=[];own=[];pos=[]
    for a,k in enumerate(PK):
        for i,s in enumerate(mt(k)):T.append(rs(s,7));own.append(a);pos.append(i)
    T=np.array(T,np.float32);own=np.array(own);pos=np.array(pos);NS=len(T);tp=np.array([0 if SRCK[PK[a]]=='t' else 6 for a in own],np.float32)
    lo0=T.min(1);hi0=T.max(1);dT=np.diff(T,axis=1);aT=np.arctan2(dT[...,1],dT[...,0]);out={}
    for k in mine:
        X=np.array([rs(s,7) for s in mt(k)],np.float32);N=len(X);dX=np.diff(X,axis=1);aX=np.arctan2(dX[...,1],dX[...,0])
        D=np.stack([np.sqrt(((T-x)**2).sum(-1)).mean(-1) for x in X]);AD=np.stack([40*np.abs((aT-aX[i]+np.pi)%(2*np.pi)-np.pi).mean(-1) for i in range(N)]);D+=AD+tp
        best={}
        for i in range(N):
            c=D[i].copy();mx=c.copy();lo=lo0.copy();hi=hi0.copy();ad=AD[i].copy()
            for L in range(1,N-i+1):
                n=NS-L+1
                if L>1:
                    c=c[:n]+D[i+L-1][L-1:];mx=np.maximum(mx[:n],D[i+L-1][L-1:]);lo=np.minimum(lo[:n],lo0[L-1:]);hi=np.maximum(hi[:n],hi0[L-1:]);ad=ad[:n]+AD[i+L-1][L-1:]
                ok=own[:n]==own[L-1:];cc=np.where(ok,c+mx*.5,1e9);a=int(cc.argmin());bs=(float(cc[a]),a,0)
                if L>=2:
                    S=X[i:i+L].reshape(-1,2);xl=S.min(0);xh=S.max(0);xs=np.maximum(xh-xl,1)
                    ys=np.maximum(hi-lo,1);r=xs/ys;lr=np.log(r);pen=(np.abs(lr).sum(1)*22+np.abs(lr[:,0]-lr[:,1])*45)*L**.5+ad
                    idx=np.where(ok&(pen<bs[0])&(r.min(1)>.42)&(r.max(1)<1.9))[0]
                    if len(idx)>1500:idx=idx[np.argsort(pen[idx])[:1500]]
                    if len(idx):
                        Y=T[idx[:,None]+np.arange(L)];Y=(Y-lo[idx][:,None,None])*r[idx][:,None,None]+xl
                        e=np.sqrt(((Y-X[i:i+L])**2).sum(-1)).mean(-1);v=e.sum(1)+.5*e.max(1)+pen[idx]+tp[idx]*L+15;b=int(v.argmin())
                        if v[b]<bs[0]:bs=(float(v[b]),int(idx[b]),1)
                best[i,i+L]=bs
        f=[0]+[1e9]*N;bk=[0]*(N+1)
        for j in range(1,N+1):
            for i in range(j):
                v=f[i]+best[i,j][0]+150+(60 if j-i==1 else 0)
                if v<f[j]:f[j]=v;bk[j]=i
        seg=[];j=N
        while j:seg.append((bk[j],j));j=bk[j]
        S=[];M=[];how=[]
        for i,j in seg[::-1]:
            _,a,md=best[i,j];y=PK[own[a]];p=int(pos[a]);u=T[a:a+j-i].reshape(-1,2);v=X[i:j].reshape(-1,2);w=[]
            for ax in (0,1):
                r=np.ptp(u[:,ax])
                if r<220 and not md:sc=1.;uc,vc=u[:,ax].mean(),v[:,ax].mean()
                elif md:
                    sc=float(np.clip(np.ptp(v[:,ax])/max(r,1),.42,1.9)) if r>60 else 1.;uc=(u[:,ax].max()+u[:,ax].min())/2;vc=(v[:,ax].max()+v[:,ax].min())/2
                else:sc=float(np.clip(((u[:,ax]-u[:,ax].mean())*(v[:,ax]-v[:,ax].mean())).sum()/((u[:,ax]-u[:,ax].mean())**2).sum(),.75,1.3));uc,vc=u[:,ax].mean(),v[:,ax].mean()
                w.append((sc,vc,uc))
            f2=lambda x,y,w=w:(w[0][1]/2+(x-w[0][2]/2)*w[0][0],(w[1][1]+1800)/2+(y-(w[1][2]+1800)/2)*w[1][0])
            s,m=aff(POOL[y],range(p,p+j-i),f2);S+=s;M+=m;how.append(f'{y}{p+1}-{p+j-i}'+('*' if md else ''))
        g={'strokes':S,'medians':M};q,rv,d,b,s=bad(g,k);out[k]=[g,' '.join(how),round(len(b)*20+f[N]/N*.25+(15 if list(q)!=list(range(N)) else 0)),[x+1 for x in b]]
    json.dump(out,open(f'tw_p3_{part}.json','w'),ensure_ascii=False)
main(int(sys.argv[1]))
