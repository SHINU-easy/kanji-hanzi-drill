#!/usr/bin/env python3
"""多言語の表示。data/ui-en.txt（画面の日本語→英語）を index.html の UIJ・UIR に入れ、
data/i18n/src.json（英語→10言語。並びは LG の順。DeepLで訳し、確かめたもの）から data/i18n/<言語>.js を作る。
python3 tools/build_i18n.py … 作る。足りない英語の文があれば /tmp/i18n_need.json に書き出す"""
import json,re,pathlib
R=pathlib.Path(__file__).resolve().parent.parent;H=R/'index.html';s=H.read_text(encoding='utf-8')
LG=['zh-Hans','zh-Hant','ne','my','bn','ru','pt','tl','vi','es']
J={};RU=[]
for l in (R/'data/ui-en.txt').read_text(encoding='utf-8').splitlines():
    if not l or l[0]=='#':continue
    if l[0]=='~':
        a,b=l[1:].rsplit('|',1);RU.append((a,b))
    else:
        a,b=l.split('|');assert a not in J,a;J[a]=b
js='const UIJ='+json.dumps(J,ensure_ascii=False,separators=(',',':'))+',UIR=['+','.join('[/'+a+'/,'+json.dumps(b,ensure_ascii=False)+']' for a,b in RU)+'];'
s=re.sub(r'const UIJ=.*?;\n(?=const LANGS)',lambda m:js+'\n',s,count=1,flags=re.S);H.write_text(s,encoding='utf-8')
norm=lambda t:re.sub(r'\d[\d,]*','{n}',t)
E=set(J.values())|{b for _,b in RU}
code=s[s.index('// ===== 部首（2026-12-25'):]
q=r"'((?:[^'\\]|\\.)*)'"
for m in re.finditer(r"\bbi\("+r"(?:[^()']|"+q+r"|\([^()]*\))*?,\s*"+q+r"\)",code):E.add(m.group(2))
for m in re.finditer(r'\ben\('+q,code):E.add(m.group(1))
for m in re.finditer(r'\bz?Btn\('+q+','+q+','+q,code):E.add(m.group(3))
for m in re.finditer(r'<span lang="en">([^<\']+)</span>',code):E.add(m.group(1))
for m in re.finditer(r'<small lang="en">([^<]+)<',s):E.add(m.group(1))
for m in re.finditer(r'data-en="([^"]+)"',s):E.add(m.group(1))
g=lambda n:json.JSONDecoder().raw_decode(n[1],n[0])[0]
Z=json.JSONDecoder().raw_decode(s,s.index('const ZERO=')+11)[0]
b=(R/'data/bushu.js').read_text(encoding='utf-8');B=json.JSONDecoder().raw_decode(b,b.index('const BU=')+9)[0]
C=set()
for l in Z['L']:
    C.add(l['e'])
    for c in l['c']:C.add(c[1]);C|={w[2] for w in c[3]}
C|={v[1] for v in Z['P'].values()}|{x[1] for x in B['B']}|{l['e'] for l in B['L']}
extra=R/'data/i18n/extra-en.txt'   # 数などが途中に入る文は、ここに書く
if extra.exists():E|={l for l in extra.read_text(encoding='utf-8').splitlines() if l and l[0]!='#'}
def fin(x):
    x=x.replace("\\'","'").strip();return norm(x)
E={fin(x) for x in E if re.search('[A-Za-z]',x)};C={fin(x) for x in C}
P=R/'data/i18n/src.json';T=json.loads(P.read_text(encoding='utf-8')) if P.exists() else {}
# 簡体字・繁体字のコースの語の意味（HSK1級程度の語。並びは words.json の lang）。中国語の表示では使わない
WP=json.loads((R/'data/i18n/words.json').read_text(encoding='utf-8'));WD={fin(k):dict(zip(WP['lang'],v)) for k,v in WP['w'].items()}
need=sorted((E|C)-set(T));json.dump(need,open('/tmp/i18n_need.json','w'),ensure_ascii=False,indent=0)
print('画面の文',len(E),'意味',len(C),'足りない',len(need),'コースの語',len(WD))
for i,l in enumerate(LG):
    d={k:v[i] for k,v in sorted(T.items()) if k in E or k in C}
    for k,v in WD.items():
        if l in v and k not in d:d[k]=v[l]
    (R/'data/i18n').mkdir(exist_ok=True)
    (R/f'data/i18n/{l}.js').write_text('/* 表示の訳（tools/build_i18n.py で作る。手で直すのは src.json）。DeepLで訳し、確かめたもの */\nI18N["'+l+'"]='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
