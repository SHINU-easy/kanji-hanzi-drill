#!/usr/bin/env python3
"""tools/apply_review.py の試験。リポジトリの写しを作り、見本の直しを入れて確かめる（元のファイルは変えない）"""
import json,pathlib,shutil,subprocess,sys,tempfile
from openpyxl import Workbook
R=pathlib.Path(__file__).resolve().parent.parent;D=pathlib.Path(tempfile.mkdtemp());C=D/'r'
shutil.copytree(R,C,ignore=shutil.ignore_patterns('.git','__pycache__'))
S=json.loads((C/'data/i18n/src.json').read_text());W=json.loads((C/'data/i18n/words.json').read_text());K=[k for k in S if '{' not in k];N=next(k for k in S if '{n}' in k)
def book(name,head,sheets):
    b=Workbook();b.remove(b.active)
    for t,rows in sheets:
        w=b.create_sheet(t);w.append(['No.','日本語','English',head,'直し / Correction'])
        for i,r in enumerate(rows,1):w.append([i,'日',*r])
    b.save(D/name);return str(D/name)
ne=lambda k:S[k][2];w0=next(iter(W['w']))
A=book('a.xlsx','नेपाली',[('1 画面の文',[(K[0],ne(K[0]),'直しA'),(K[1],ne(K[1]),'?'),(N,ne(N),'記号なし'),(K[2],'古い訳','直しC'),(K[3],ne(K[3]),'OK'),(K[4],ne(K[4]),' '+ne(K[4])+' '),(K[5],ne(K[5]),'甲'),('no such key','x','y'),(K[6],'じかに直した',None),(K[7],ne(K[7]),None),(N,ne(N),ne(N)+'।')]),('3 中国語の語の意味',[(w0,W['w'][w0][0],'語の直し')])])
B=book('b.xlsx','नेपाली',[('1 画面の文',[(K[5],ne(K[5]),'乙'),(K[0],ne(K[0]),'直しA')])])
Z=book('z.xlsx','简体中文',[('3 プリントの説明',[('例','里面先写竖，后写横。','里面先写竖，再写横。')])])
H=book('h.xlsx','繁體中文',[('3 プリントの説明',[('例','裡面先寫豎，後寫橫。','裡面先寫直，後寫橫。'),('例','請比較紅框裡的筆畫','請比較紅框內的筆畫')])])
run=lambda *a:subprocess.run([sys.executable,str(C/'tools/apply_review.py'),A,B,Z,H,'--report',str(D/'o.md'),*a],check=True,capture_output=True,text=True).stdout
before={p.relative_to(C):p.read_bytes() for p in C.rglob('*') if p.is_file() and p.suffix in('.json','.js','.html','.txt')}
out=run();o=(D/'o.md').read_text();assert '入れる直し 6件' in out,out+o
for x in('？（よくわからない）','記号が変わっている','渡したあとに訳が変わった','二人の直しが食いちがう','入れる先がない','訳の列が今の訳とちがう','片方の字体だけ'):assert x in o,x
assert all((C/p).read_bytes()==b for p,b in before.items()),'調べるだけなのに変わった'
run('--write')
S2=json.loads((C/'data/i18n/src.json').read_text());ch={(k,i):S2[k][i] for k in S for i in range(10) if S2[k][i]!=S[k][i]}
assert ch=={(K[0],2):'直しA',(N,2):ne(N)+'।'},ch
W2=json.loads((C/'data/i18n/words.json').read_text());assert W2['w'][w0][0]=='語の直し' and sum(W2['w'][k]!=W['w'][k] for k in W['w'])==1
assert '直しA' in (C/'data/i18n/ne.js').read_text()
g=lambda n:(C/f'{n}.html').read_text()
assert '里面先写竖，再写横。' in g('nihon-jun') and '里面先写竖，后写横。' not in g('nihon-jun')
assert '裡面先寫直，後寫橫。' in g('nihon-jun-hant') and '請比較紅框內的筆畫' in g('mittsu-jun') and '请比较红框里的笔画' in g('mittsu-jun')
diff={str(p) for p,b in before.items() if (C/p).read_bytes()!=b};print(sorted(diff))
assert diff=={'data/i18n/src.json','data/i18n/words.json','data/i18n/ne.js','nihon-jun.html','nihon-jun-hant.html','mittsu-jun.html'},diff
o2=run();assert '入れる直し 0件' in o2 and "'もう入っている': 7" in o2,o2
shutil.rmtree(D);print('ぜんぶ合格')
