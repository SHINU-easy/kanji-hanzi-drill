from twcomp import *
F=json.load(open('tw_fin2.json'))
P9=json.load(open('tw_p3_9.json'))
for k,v in P9.items():
    L=[(len(v[3])*20+v[2],'c',v[0],v[1],v[3])]
    for n,g in cands(k):
        q,rv,d,b,s=bad(g,k);L.append((len(b)*20+s*.6+(8 if rv else 0),n,order(g,q,rv),'',[x+1 for x in b]))
    w=min(L,key=lambda t:t[0]);F[k]=list(w[1:]);print(k,len(moe(k)),w[0],w[1],w[3],w[4])
# もとの字形のほうが整っている字（目で見て決めた）
ORIG='一位均拉泣立垃炮烘索州丑低房啦粒竣竭颯烽焊焙煙燉燒笠翌'
for k in ORIG:
    if F[k][0]!='c':continue
    L=cands(k)
    if not L:print('候補なし',k);continue
    n,g=min(L,key=lambda c:len(bad(c[1],k)[3])*20+bad(c[1],k)[4]);q,rv,d,b,s=bad(g,k);F[k]=[n,order(g,q,rv),'',[x+1 for x in b]]
json.dump({k:[F[k][0],F[k][1]] for k in MK},open('tw_final.json','w'),ensure_ascii=False)
n=0
for k in MK:
    c=F[k][1];assert len(c['strokes'])==len(c['medians'])==len(moe(k)),k
    q,rv,d,b,s=bad(c,k)
    if list(q)!=list(range(len(q))):n+=1;print('順',k,F[k][0],[int(x)+1 for x in q],F[k][2])
print('順が合わない',n,collections.Counter(F[k][0] for k in MK))
print([(k,F[k][2]) for k in F if F[k][0]=='c' and re.search('[立並]',F[k][2] or '')][:30])
