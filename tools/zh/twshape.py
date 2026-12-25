from tw import *
def ang(P,n=7):
    R=rs(P,n);d=np.diff(R,axis=0);return np.arctan2(d[:,1],d[:,0]),float(np.hypot(*(d.T)).sum())
def sdiff(c,k,q,rv):
    """画ごとの形のちがい（度）：向きの差の平均。と長さの比"""
    o=[];T=mt(k)
    sT=max(max(p[0] for s in T for p in s)-min(p[0] for s in T for p in s),max(p[1] for s in T for p in s)-min(p[1] for s in T for p in s))
    M=c['medians'];sM=max(max(p[0] for s in M for p in s)-min(p[0] for s in M for p in s),max(p[1] for s in M for p in s)-min(p[1] for s in M for p in s))
    for i,j in enumerate(q):
        m=M[j][::-1] if i in rv else M[j];a,la=ang(T[i]);b,lb=ang(m);d=np.abs((a-b+np.pi)%(2*np.pi)-np.pi);o.append((math.degrees(d.mean()),(lb/sM)/max(la/sT,.02)))
    return o
if __name__=='__main__':
    B=json.load(open('tw_match.json'));G={'t':H.get,'a':A.get,'h':h}
    comp=collections.defaultdict(lambda:[0,0,[]]);from src import top
    st=collections.defaultdict(list)
    for k,L in B.items():
        s=L[0];x=sdiff(G[s[1]](k),k,s[2],s[3]);v=[(i+1,round(a),round(r,1)) for i,(a,r) in enumerate(x) if a>38 or r>1.9 or r<.5]
        st[s[1]].append(len(v)>0)
        t=top(k)
        if t and s[1]!='t':
            for p in t[1:]:
                comp[p][0]+=1
                if v:comp[p][1]+=1;comp[p][2].append(k+str([y[0] for y in v]))
    print({a:(len(b),sum(b)) for a,b in st.items()})
    for p,(n,b,l) in sorted(comp.items(),key=lambda t:-t[1][1])[:60]:print(p,n,b,' '.join(l[:7]))
