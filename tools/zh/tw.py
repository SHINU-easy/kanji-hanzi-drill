from moe import *
from src import A,O,h
import numpy as np
from scipy.optimize import linear_sum_assignment as lsa
H={}
for l in open('animCJK/graphicsZhHant.txt'):
    if l.strip():
        e=json.loads(l);H[e['character']]={'strokes':e['strokes'],'medians':e['medians']}
def rs(P,n=9):
    P=[tuple(p) for p in P];d=[0]
    for a,b in zip(P,P[1:]):d.append(d[-1]+math.dist(a,b))
    if d[-1]==0:return np.array([P[0]]*n,float)
    t=np.linspace(0,d[-1],n);return np.c_[np.interp(t,d,[p[0] for p in P]),np.interp(t,d,[p[1] for p in P])]
def norm(L):
    A_=np.array(L);p=A_.reshape(-1,2);lo=p.min(0);hi=p.max(0);s=np.maximum(hi-lo,150);return (A_-lo)/s*1000
MT={}
def mt(k):
    if k not in MT:MT[k]=[[(t['x'],-t['y']) for t in s['track']] for s in moe(k)]
    return MT[k]
def match(c,k):
    """教育部の順に対応づける → (並び, 逆向きの画, 画ごとの距離, 入れ替えなしの距離)"""
    a=norm([rs(m) for m in mt(k)]);b=norm([rs(m) for m in c['medians']]);N=len(a)
    D=np.sqrt(((a[:,None]-b[None])**2).sum(-1)).mean(-1);R=np.sqrt(((a[:,None]-b[None,:,::-1])**2).sum(-1)).mean(-1)
    M=np.minimum(D,R+25);r,q=lsa(M);return q,[i for i in range(N) if R[i,q[i]]+25<D[i,q[i]]],M[r,q],M.diagonal()
def cands(k):return [(n,g) for n,g in (('t',H.get(k)),('a',A.get(k)),('h',h(k))) if g and len(g['strokes'])==len(moe(k))]
if __name__=='__main__':
    B={}
    for k in MK:
        L=[]
        for n,g in cands(k):
            q,rv,d,dg=match(g,k);L.append((float(d.mean()+.5*d.max()),n,[int(x) for x in q],rv,float(d.mean()),float(d.max()),[round(float(x)) for x in d]))
        if L:B[k]=sorted(L,key=lambda t:t[0]-(8 if t[1]=='t' else 0))
    json.dump(B,open('tw_match.json','w'),ensure_ascii=False)
    mx=[B[k][0][5] for k in B];print(len(B),np.percentile(mx,[50,75,90,95,98,99]))
    perm=[k for k in B if B[k][0][2]!=list(range(len(B[k][0][2])))];print('順が違う',len(perm),''.join(perm)[:400])
    print('逆向き',sum(bool(B[k][0][3]) for k in B),[(k,B[k][0][1],[i+1 for i in B[k][0][3]]) for k in B if B[k][0][3]][:60])
    print('遠い',[(k,B[k][0][1],round(B[k][0][5])) for k in sorted(B,key=lambda k:-B[k][0][5])][:120])
