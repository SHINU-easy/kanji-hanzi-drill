import json,re,collections
D={}
for l in open('/home/claude/zh/animCJK/dictionaryJa.txt',encoding='utf-8'):
    if l.strip():d=json.loads(l);D[d['character']]=d
AR={c:2 for c in '⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻'};AR.update({'⿲':3,'⿳':3})
NM={('⿰',0):'へん',('⿰',1):'つくり',('⿱',0):'かんむり',('⿱',1):'あし',('⿲',0):'へん',('⿲',2):'つくり',('⿳',0):'かんむり',('⿳',2):'あし',('⿸',0):'たれ',('⿺',0):'にょう'}
for o in '⿴⿵⿶⿷⿹':NM[(o,0)]='かまえ'
def parse(k):
    """→ [(部品, 部首の印, 画数, 位置の道すじ)]（書く順）"""
    a=D[k]['acjk'][len(k):];leaf=[];i=0;root=False
    tk=re.findall(r'[⿰-⿻]|(?:[^⿰-⿻.:\d])|[.:]+|\d+',a)
    out=[];pos=0
    def node(p,mark):
        nonlocal pos
        if pos>=len(tk):return
        while pos<len(tk) and re.fullmatch('[.:]+',tk[pos]):
            mark=mark or '.' in tk[pos];pos+=1
        if pos>=len(tk):return
        c=tk[pos];pos+=1
        if c in AR:
            for j in range(AR[c]):node(p+[(c,j)],mark)
            return
        m='';
        if pos<len(tk) and re.fullmatch('[.:]+',tk[pos]):m=tk[pos];pos+=1
        if pos<len(tk) and tk[pos].isdigit():n=int(tk[pos]);pos+=1;out.append((c,mark or '.' in m,n,p))
        elif pos<len(tk) and tk[pos] in AR:node(p,mark or '.' in m)   # 部品がさらに分けて書いてある
        else:out.append((c,mark or '.' in m,0,p))
    while pos<len(tk):node([],False)
    return out
def radical(k):
    """部首の画の番号（1から）と位置"""
    L=parse(k);n=0;st=[];ps=[]
    for c,m,x,p in L:
        if m:st+=list(range(n+1,n+x+1));ps.append(p)
        n+=x
    if not st:return [],'',n
    if len(st)==n:return st,'そのもの',n
    p=next((q for q in ps if q),[]);o=p[0] if p else ('',0)
    if o[0]=='⿺':q='にょう' if c_first(L,o[1]) else 'ほか'
    else:q=NM.get(o,'ほか')
    if len(p)>1 and p[1][0] in AR and not all(x[3][:1]!=[o] or x[1] for x in L):   # 部品の中の一部だけが部首（例：聴の耳など）
        q2=q
    if o[0]=='⿻':q='かまえ' if ps and L[0][1] and L[-1][1] else 'ほか'
    return st,q,n
def c_first(L,j):
    t=[x[0] for x in L if x[1]];return t and t[0] in '⻌辶廴走鬼麦支是风風'
if __name__=='__main__':
    for k in '海道国間病建走聞医包行術街延円問越趣起':print(k,D[k]['acjk'],parse(k))
    s=open('/home/claude/kanji-hanzi-drill/index.html',encoding='utf-8').read()
    DATA=json.JSONDecoder().raw_decode(s,s.index('const DATA=')+11)[0];N={c['k']:len(c['s']) for c in DATA};T=json.load(open('/home/claude/rad/rad_raw.json'))
    c=collections.defaultdict(list);bad=[]
    for k in T:
        st,q,n=radical(k)
        if n!=N[k]:bad.append((k,n,N[k],D[k]['acjk']))
        c[q].append(k)
    print('画数',len(bad),bad[:10]);print({a:(len(b),''.join(b[:300 if a in('','ほか','たれ','にょう','かまえ') else 40])) for a,b in c.items()})
