#!/usr/bin/env python3
"""簡体字・繁体字のコースの語の英語の意味：data/zh/en.js・data/tw/en.js を作る。
英語は「HSK・中検 語彙一覧」（words.json）の公開用訳語（上野振宇が確認・採用したもの）。語・拼音・日本語の訳が同じものを引く"""
import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2];D=json.JSONDecoder()
W=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/claude/hsk-chuken-vocab/words.json'))
from opencc import OpenCC
S2T=OpenCC('s2tw')
def idx(f,n):
    s=(R/f).read_text(encoding='utf-8');return D.raw_decode(s,s.index('const '+n+'=')+len(n)+7)[0]
# 英語の1語が別の意味の訳になっている語（訳の表をそのまま使えない）。英語の終わりに見えない字（U+200B）を付け、英語のまま出す
NO={'power':0,'order':0,'title':0,'copy':0,'to stop':0,'to cut':0,'right':('权利','權利'),'letter':0,'many':0,'answer':0,
    'to review':('评审','評審'),'to return':('返回','回归','迴歸','回歸','重返')}
def first(ja,en):
    # アプリの日本語は1番目の意味だけなので、意味の数が同じときは英語も1番目だけにする
    a,b=ja.split('；'),en.split('; ')
    return b[0] if len(a)==len(b) else en
E={0:{},1:{}}
for x in W:
    if not x['s'] or not x['s'][0][1]:continue
    for v,p in zip(x['w'].split('|'),x['p'].split('|')):
        ja,en=x['s'][0][1:3]
        for j,e in [(ja,en),(ja.split('；')[0],first(ja,en))]:
            E[0].setdefault((v,p,j),e);E[1].setdefault((S2T.convert(v),p,j),e);E[1].setdefault((S2T.convert(v),'',j),e)
out=[]
for t,(f,n,o) in enumerate([('data/zh/index.js','ZHI','data/zh/en.js'),('data/tw/index.js','TWI','data/tw/en.js')]):
    m={};no=[]
    for a in idx(f,n):
        for w in a[7+t]:
            e=E[t].get(tuple(w)) or E[t].get((w[0],'',w[2]))
            if e and e in NO and (not NO[e] or w[0] in NO[e]):e+='\u200b'
            if e:m[w[0]+' '+w[1]]=e
            else:no.append(w)
    (R/o).write_text('/* 語の英語の意味（tools/zh/build_en.py で作る）。上野振宇「HSK・中検 語彙一覧」の公開用訳語 */\n'+f'HEN["{"zh" if t==0 else "tw"}"]='+json.dumps(m,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    print(o,len(m),'英語なし',len(no),no[:6]);out.append(m)
json.dump(out,open('/tmp/hen.json','w'),ensure_ascii=False)
