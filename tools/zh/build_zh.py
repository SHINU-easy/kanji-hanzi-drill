#!/usr/bin/env python3
"""final.json（8105字の画ごとの字形）と図鑑・語彙一覧から、アプリ用の data/zh/*.js を作る"""
import json,re,math,os,sys,collections
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
Z=json.load(open('/home/claude/nicchu-kanji-zukan/data/zukan.json'))['chars'];F=json.load(open('final.json'))
W=json.load(open('/home/claude/hsk-chuken-vocab/words.json'))
R=1000/1024
num=re.compile(r'-?\d+(?:\.\d+)?')
def conv(d):
    o='';it=iter(re.findall(r'[A-Za-z]|-?\d+(?:\.\d+)?',d));pv=False
    for t in it:
        if t.isalpha():o+=t;pv=False
        else:
            x=round(float(t)*R);y=round((900-float(next(it)))*R);o+=(' ' if pv else '')+f'{x} {y}';pv=True
    return o
NOTE='/* 簡体字の画ごとの字形。Arphic PL KaitiM GB / Big5（Copyright (C) 1999 Arphic Technology Co., Ltd.）をもとにした AnimCJK（FM&SH）と Make Me a Hanzi / hanzi-writer-data のデータを、上野振宇とClaudeが2026-12-25に変更したもの（画の順を《通用规范汉字笔顺规范》GF 0023-2020 に合わせる、足りない948字を部品から組み立てる、座標を変える）。ARPHIC PUBLIC LICENSE（ARPHICPL.TXT）にしたがう。 */\n'
ks=list(Z);N=100;tot=0
for c in range(0,len(ks),N):
    a=[]
    for k in ks[c:c+N]:
        s,g=F[k]
        for i,(d,m) in enumerate(zip(g['strokes'],g['medians'])):   # 中心線が点になっている画（嗥の11画目）は、横画として左端〜右端で作り直す
            if sum(math.dist(p,q) for p,q in zip(m,m[1:]))<20:
                n=[float(v) for v in num.findall(d)];P=list(zip(n[::2],n[1::2]));l=min(P);r=max(P);g['medians'][i]=[[l[0]+10,l[1]],[(l[0]+r[0])/2,(l[1]+r[1])/2],[r[0]-10,r[1]]];print('中心線を直した',k,i+1)
        a.append([[conv(d) for d in g['strokes']],[[v for p in m for v in (round(p[0]*R),round((900-p[1])*R))] for m in g['medians']]])
    t=NOTE+f'ZHD[{c//N}]='+json.dumps(a,ensure_ascii=False,separators=(',',':'))+';\n'
    open(f'{OUT}/{c//N:02d}.js','w',encoding='utf-8').write(t);tot+=len(t)
# 字ごとの情報：[字, ピンイン, 笔顺, 繁体字, 日本の字, HSK級(語に初めて出る級), 組み立てたか, 語]
by=collections.defaultdict(list)
for x in W:
    for v,p in zip(x['w'].split('|'),x['p'].split('|')):
        if not re.fullmatch(r'[\u3400-\u9fff\U00020000-\U0003ffff]+',v):continue
        for ch in dict.fromkeys(v):by[ch].append((x['h'] or 99,abs(len(v)-2),v,p,x['s'][0][1] if x['s'] else ''))
I=[]
for i,k in enumerate(ks):
    z=Z[k];L=sorted(by.get(k,[]),key=lambda t:(t[0],t[1]));hs=min([t[0] for t in L if t[0]<99],default=0);seen=[];
    for t in L:
        if t[4] and t[2] not in [s[0] for s in seen]:seen.append([t[2],t[3],(lambda a:a if a.count('（')==a.count('）') else t[4])(t[4].split('；')[0])])
        if len(seen)==3:break
    I.append([k,'・'.join(z['py']),z['order'],''.join(f for f in z['fan'] if f!=k),''.join(j['c'] for j in z['jp']),hs,1 if F[k][0]=='c' else 0,seen])
t='const ZHI='+json.dumps(I,ensure_ascii=False,separators=(',',':'))+';\nconst ZHD=[];\n'
# 繁体字・異体字・日本の字から引く
zk=json.load(open('/home/claude/nicchu-kanji-zukan/data/zukan.json'));fr=dict(zk['from'])
for k in ks:
    for j in Z[k]['jp']:
        if j['c'] not in Z:fr.setdefault(j['c'],k)
t+='const ZHF='+json.dumps(fr,ensure_ascii=False,separators=(',',':'))+';\n'
import glob
tw=json.load(open('tw_final.json'));tw.pop('\U000ff307',None)
dif={}
for l in open(OUT.rstrip('/')+'/../tw/index.js',encoding='utf-8'):
    if l.startswith('const TWI='):dif={x[0]:x[6] for x in json.loads(l[10:].rstrip().rstrip(';')) if x[6]}
# 繁体字（台湾）のコースにある字と、台湾と順（1）・画数や字形（2）がちがう字
t+='const ZHT='+json.dumps(''.join(tw),ensure_ascii=False)+';\nconst ZHX='+json.dumps(dif,ensure_ascii=False,separators=(',',':'))+';\n'
open(f'{OUT}/index.js','w',encoding='utf-8').write(t)
print(tot/1e6,'MB',len(t)/1e6,collections.Counter(x[5] for x in I),collections.Counter((min(i//3500,1) if i<6500 else 2) for i,x in enumerate(I) if not x[5]))
