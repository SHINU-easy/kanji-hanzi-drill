#!/usr/bin/env python3
"""data/zero-lessons.txt を読み、index.html の const ZERO=... を作り直す。N5・N4の全字があるかも調べる。"""
import csv,json,re,pathlib,sys
R=pathlib.Path(__file__).resolve().parent.parent
L=[];P={};mode='L'
for n,ln in enumerate((R/'data/zero-lessons.txt').read_text(encoding='utf-8').splitlines(),1):
    if not ln or ln.startswith('#'):continue
    if ln.startswith('@@'):mode='P';continue
    if ln.startswith('== '):
        t,e=ln[3:].split('｜');L.append({'t':t,'e':e,'c':[]});continue
    f=ln.split('|')
    if mode=='P':
        assert len(f)==3,(n,ln);assert f[0] not in P,(n,'重複',ln);P[f[0]]=f[1:];continue
    assert len(f)==4,(n,ln)
    k,m,parts,ws=f;W=[]
    # 語の区切りは「;」＋漢字を含む語（英語の中の「; 」とは空白の有無で区別する）
    for w in re.split(r';(?! )',ws):
        r=next(csv.reader([w]));assert len(r)==3,(n,w)
        assert k in r[0],(n,'字が語にない',w);assert re.fullmatch('[ぁ-んー]+',r[1]),(n,'よみ',w)
        W.append(r)
    assert len(W)==2,(n,ln)
    L[-1]['c'].append([k,m,parts.split(),W])
idx=(R/'index.html').read_text(encoding='utf-8')
def g(name):return json.JSONDecoder().raw_decode(idx,idx.index('const '+name+'=')+len(name)+7)[0]
JL=g('JL');ks=[c[0] for l in L for c in l['c']]
assert len(ks)==len(set(ks)),[k for k in ks if ks.count(k)>1]
want={k for k in JL if JL[k] in('N5','N4')}
assert set(ks)==want,('足りない',want-set(ks),'余分',set(ks)-want)
print('課',len(L),'字',len(ks),'語',sum(len(c[3]) for l in L for c in l['c']))
print('名前のない部品',sorted({p for l in L for c in l['c'] for p in c[2] if p not in P and p not in ks}))
line='const ZERO='+json.dumps({'L':L,'P':P},ensure_ascii=False,separators=(',',':'))+';'
if re.search(r'^const ZERO=.*$',idx,re.M):idx=re.sub(r'^const ZERO=.*$',lambda m:line,idx,flags=re.M)
else:idx=idx.replace('\nconst JL=','\n'+line+'\nconst JL=',1)
assert line in idx
(R/'index.html').write_text(idx,encoding='utf-8')
