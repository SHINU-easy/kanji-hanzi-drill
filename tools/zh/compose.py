from src import *
import numpy as np
from perms import PERM,REDO
SRC={}
for k in set(A)|{os.path.basename(x)[:-5] for x in os.listdir(D) if len(x)==6}:
    c=A.get(k) or h(k)
    if k in REDO:continue
    if k in PERM:c={'strokes':[c['strokes'][i-1] for i in PERM[k]],'medians':[c['medians'][i-1] for i in PERM[k]]}
    if c and (k not in O or len(c['strokes'])==len(O[k])):SRC[k]=c
NC=lambda k:len(O[k]) if k in O else len(SRC[k]['strokes']) if k in SRC else None
def bb(c,idx=None):
    P=np.array([[float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',c['strokes'][i])] for i in (idx if idx is not None else range(len(c['strokes'])))  ],dtype=object) if False else None
    X=[];Y=[]
    for i in (idx if idx is not None else range(len(c['strokes']))):
        n=[float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',c['strokes'][i])];X+=n[::2];Y+=n[1::2]
    return min(X),max(X),min(Y),max(Y)
TOP={k:top(k) for k in SRC}
# 部品の画数：分かっているものから数える
CNT={}
def cnt(s):
    if s in CNT:return CNT[s]
    if len(s)==1:
        n=NC(s)
        return n
    t,_=parse(s);a=[cnt(st(x)) for x in t[1]]
    return None if None in a else sum(a)
byA=collections.defaultdict(list);byB=collections.defaultdict(list)
for k,t in TOP.items():
    if t:byA[(t[0],t[1])].append(k);byB[(t[0],t[2])].append(k)
for _ in range(4):
    for (key,L,me,ot) in [(x,byA[x],1,2) for x in list(byA)]+[(x,byB[x],2,1) for x in list(byB)]:
        s=key[1]
        if cnt(s) is not None:continue
        v=[NC(k)-cnt(TOP[k][ot]) for k in L if cnt(TOP[k][ot]) is not None]
        if v:CNT[s]=collections.Counter(v).most_common(1)[0][0]
def aff(c,idx,f):  # f: (x,y)->(x,y)
    S=[];M=[]
    for i in idx:
        it=iter(re.findall(r'[A-Za-z]|-?\d+(?:\.\d+)?',c['strokes'][i]));o=[]
        for t in it:
            if t.isalpha():o.append(t)
            else:x,y=f(float(t),float(next(it)));o.append(f'{x:.0f} {y:.0f}')
        S.append(' '.join(o));M.append([[round(v) for v in f(*p)] for p in c['medians'][i]])
    return S,M
def split(k,nA,bfirst=False):
    n=NC(k);return (list(range(nA)),list(range(nA,n))) if not bfirst else (list(range(n-nA,n)),list(range(n-nA)))
def lin(a0,a1,b0,b1):
    s=(b1-b0)/max(a1-a0,1e-6);return lambda v:b0+(v-a0)*s
def cls(M,o):
    return sum(min(cost(m)[e],3)>.6 for m,e in zip(M,o))
def compose(X,ban=()):
    op,a,b=TOP.get(X) or top(X);o=O[X];na,nb=cnt(a),cnt(b)
    if na is None and nb is not None:na=len(o)-nb
    if nb is None and na is not None:nb=len(o)-na
    if na is None or na+nb!=len(o):
        return None,f'画数 {a}{na} {b}{nb} 計{len(o)}'
    ax=0 if op=='⿰' else 1
    if op in '⿰⿱':
        Ls=[k for k in byA[(op,a)] if k!=X and k in SRC and k not in ban and NC(k)>na and (k not in O or O[k][:na]==o[:na])]
        Rs=[k for k in byB[(op,b)] if k!=X and k in SRC and k not in ban and NC(k)>nb and (k not in O or O[k][-nb:]==o[-nb:])]
        def info(k,left):
            n=NC(k);i=list(range(na)) if left else list(range(n-nb,n));j=[x for x in range(n) if x not in i];return bb(SRC[k],i),bb(SRC[k],j),i
        LI=[(k,)+info(k,1) for k in Ls];RI=[(k,)+info(k,0) for k in Rs]
        # 単独の字を縮めて使う
        def solo(c,left):
            if len(c)!=1 or c not in SRC or NC(c)!=(na if left else nb):return None
            return c
        lo,hi=(0,1) if ax==0 else (2,3)
        best=None
        def score(A_,R_,B_,L_):  # 左の字の左部A_・右部R_、右の字の右部B_・左部L_
            if ax==0:return abs(A_[1]-L_[1])+abs(R_[0]-B_[0])+.3*abs(R_[1]-B_[1])+.15*(abs(R_[2]-B_[2])+abs(R_[3]-B_[3]))
            return abs(A_[2]-L_[2])+abs(R_[3]-B_[3])+.3*abs(R_[2]-B_[2])
        if RI and solo(b,0) and b in O and LI and not any(r[0] in O for r in RI):RI=[]
        if LI and solo(a,1) and a in O and RI and not any(l[0] in O for l in LI):LI=[]
        if LI and RI:
            for l in LI:
                for r in RI:
                    s=score(l[1],l[2],r[1],r[2])+(0 if l[0] in O else 300)+(0 if r[0] in O else 300)
                    if best is None or s<best[0]:best=(s,l,r)
            s,l,r=best
            # すき間が左の字の元のすき間とほぼ同じになるよう、右（下）の部品を少しだけ寄せる
            if ax==0:
                g=max(l[2][0]-l[1][1],-60);t0=l[1][1]+g
                t0=(t0+r[1][0])/2 if r[1][0]>=t0-10 else t0
                fx=lin(r[1][0],r[1][1],t0,r[1][1]);f=lambda x,y:(fx(x),y)
            else:
                g=max(l[1][2]-l[2][3],-80);t1=l[1][2]-g
                t1=(t1+r[1][3])/2 if r[1][3]<=t1+10 else t1
                fy=lin(r[1][2],r[1][3],r[1][2],t1);f=lambda x,y:(x,fy(y))
            S1,M1=aff(SRC[l[0]],l[3],lambda x,y:(x,y));S2,M2=aff(SRC[r[0]],r[3],f);how=f'{l[0]}+{r[0]} {s:.0f}'
        elif LI and solo(b,0):
            q=bb(SRC[b]);l=min(LI,key=lambda l:(0 if l[0] in O else 500)+abs((l[2][3]-l[2][2])-(q[3]-q[2])*.96)+.3*abs(NC(l[0])-na-nb) if ax==0 else (0 if l[0] in O else 500)+abs(NC(l[0])-na-nb)*10+abs((l[2][1]-l[2][0])-(q[1]-q[0])))
            t=l[2]
            if ax==0:cy=(q[2]+q[3])/2;f0=lin(q[0],q[1],t[0],t[1]);f=lambda x,y:(f0(x),cy+(y-cy)*.95)
            else:f0=lin(q[2],q[3],t[2],t[3]);cx=(q[0]+q[1])/2;f=lambda x,y:(cx+(x-cx)*.95,f0(y))
            S1,M1=aff(SRC[l[0]],l[3],lambda x,y:(x,y));S2,M2=aff(SRC[b],range(nb),f);how=f'{l[0]}+単{b}'
        elif RI and solo(a,1):
            q=bb(SRC[a]);r=min(RI,key=lambda r:abs(NC(r[0])-na-nb));t=r[2]
            if ax==0:cy=(q[2]+q[3])/2;f0=lin(q[0],q[1],t[0],t[1]);f=lambda x,y:(f0(x),cy+(y-cy)*.9)
            else:f0=lin(q[2],q[3],t[2],t[3]);cx=(q[0]+q[1])/2;f=lambda x,y:(cx+(x-cx)*.95,f0(y))
            S1,M1=aff(SRC[a],range(na),f);S2,M2=aff(SRC[r[0]],r[3],lambda x,y:(x,y));how=f'単{a}+{r[0]}'
        else:return None,f'{op}{a}({len(LI)}){b}({len(RI)})'
        S,M=S1+S2,M1+M2
    else:
        best=None
        for l in byA[(op,a)]:
            if l==X or l not in SRC or l in ban or NC(l)<=na or (l not in O):continue
            for i in range(na+1):
                j=na-i;n=NC(l);Ai=list(range(i))+list(range(n-j,n));Bi=list(range(i,n-j))
                if O[l][:i]!=o[:i] or (j and O[l][-j:]!=o[-j:]):continue
                ok=sum(1 for q in byA[(op,a)] if q in O and O[q][:i]==O[l][:i] and (not j or O[q][-j:]==O[l][-j:]))
                RA,RB=bb(SRC[l],Ai) if Ai else None,bb(SRC[l],Bi)
                # 中の部品：単独の字、またはほかの字の中のもの
                cand=[(b,list(range(nb)))] if len(b)==1 and b in SRC and NC(b)==nb and (b not in O or O[b]==o[i:len(o)-j]) else []
                cand+=[(r,list(range(NC(r)-nb,NC(r)))) for r in byB[(op,b)] if r in SRC and NC(r)>nb and op=='⿸'][:3]
                for c,ci in cand:
                    q=bb(SRC[c],ci);rat=abs(math.log(((q[1]-q[0])/(RB[1]-RB[0]))/((q[3]-q[2])/(RB[3]-RB[2]))))
                    sc=-ok*3+rat*3+abs(len(Bi)-nb)*.3
                    if best is None or sc<best[0]:best=(sc,l,i,j,Ai,Bi,c,ci,q,RB)
        if not best:return None,'囲み '+ids[X]
        sc,l,i,j,Ai,Bi,c,ci,q,t=best
        # 中の部品の縦横の比は、くずれすぎないようにする
        fx=lin(q[0],q[1],t[0],t[1]);fy=lin(q[2],q[3],t[2],t[3])
        SA,MA=aff(SRC[l],Ai,lambda x,y:(x,y));SB,MB=aff(SRC[c],ci,lambda x,y:(fx(x),fy(y)))
        S=SA[:i]+SB+SA[i:];M=MA[:i]+MB+MA[i:];how=f'囲{l}({i},{j})+{c}'
    return {'strokes':S,'medians':M},how+(f' ×{cls(M,o)}' if cls(M,o) else '')
if __name__=='__main__':
    miss=[k for k in O if k not in SRC];print('対象',len(miss));ok={};ng={}
    for r in range(3):
        for k in list(miss):
            if k in ok:continue
            c,w=compose(k)
            if c:ok[k]=(c,w)
            else:ng[k]=w
        for k in ok:SRC[k]=ok[k][0];TOP[k]=top(k)
        for k in ok:
            t=TOP[k]
            if k not in byA[(t[0],t[1])]:byA[(t[0],t[1])].append(k);byB[(t[0],t[2])].append(k)
        ng={k:v for k,v in ng.items() if k not in ok};print(r,len(ok),len(ng))
    print(ng);print('種類の不一致',[(k,ok[k][1],O[k]) for k in ok if '×' in ok[k][1]])
    pass
    json.dump({k:v for k,v in ok.items()},open('composed.json','w'),ensure_ascii=False)
