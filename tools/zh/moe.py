import json,os,glob,math,re,collections
# g0v/zh-stroke-data で同じ画が二重に入っている字（取り除く画の番号。2026-12-25 に全字を調べた）
DROP={'回':[7],'寓':[7],'寞':[8],'年':[7],'慰':[16,17,18],'懂':list(range(17,33)),'榻':[15],'瞞':[17],'薄':[15],'藐':[5],'蝨':[11],'製':[15]}
def moe(k):
    p=f'zsd/json/{ord(k):x}.json'
    if not os.path.exists(p):return None
    d=json.load(open(p));return [s for i,s in enumerate(d) if i+1 not in DROP.get(k,())]
MK=sorted({chr(int(os.path.basename(f)[:-5],16)) for f in glob.glob('zsd/json/*.json') if re.fullmatch('[0-9a-f]+',os.path.basename(f)[:-5]) and int(os.path.basename(f)[:-5],16)>=0x4e00})
if __name__=='__main__':
    print(len(MK),MK[:5],[f for f in os.listdir('zsd/json') if not re.fullmatch('[0-9a-f]{4}.json',f)][:10])
    d=moe('永');print(type(d),len(d),json.dumps(d,ensure_ascii=False)[:900]);print([s['track'] for s in d])
    X=[];Y=[]
    for k in MK[:600]:
        for s in moe(k):
            for t in s['track']:
                X.append(t['x']);Y.append(t['y'])
    print(min(X),max(X),min(Y),max(Y))
    from src import A,O,h
    H={}
    for l in open('animCJK/graphicsZhHant.txt'):
        if l.strip():
            e=json.loads(l);H[e['character']]=e
    n=collections.Counter()
    for k in MK:
        c=len(moe(k));n['計']+=1
        a=H.get(k);b=A.get(k);w=h(k)
        ok=[x for x,g in (('Hant',a),('Hans',b),('hw',w)) if g and len(g['strokes'])==c]
        n['+'.join(ok) or 'なし:'+('字形なし' if not(a or b or w) else '画数違い')]+=1
    print(n);print('Hantで4808の外',sum(k not in set(MK) for k in H))
