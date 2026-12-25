#!/usr/bin/env python3
"""data/bushu.txt（部首の名前・意味・課）と、AnimCJK の部品の記録（animCJK/dictionaryJa.txt）・KANJIDIC2 の部首番号（rad_raw.json）から data/bushu.js を作る。
補助のファイルは tools/bushu/（pos.py＝部首の画と場所の計算、rad_raw.json）。AnimCJK の場所は pos.py の中で指定する。使い方：python3 tools/build_bushu.py"""
import sys,json,re,collections,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'bushu'))
import pos
R=pathlib.Path(__file__).resolve().parent.parent
s=(R/'index.html').read_text(encoding='utf-8')
DATA=json.JSONDecoder().raw_decode(s,s.index('const DATA=')+11)[0]
RAW=json.load(open(R/'tools/bushu/rad_raw.json'))
# 2つの資料で部首がちがう字（字典によって分かれる）。ここに書いた部首を使い、問題には出さない
FIX={'西':('西','襾'),'冬':('⺀','冫'),'全':('入','入'),'巡':('巛','巛'),'粛':('聿','聿'),'巣':('木','木'),'舎':('𠆢','人'),'亀':('亀','龜'),'斉':('斉','齊'),'竜':('竜','龍'),'曽':('曰','曰'),'冒':('冂','冂'),'舗':('舌','舌')}
SAFE='西亀斉竜冬'      # 形の書き方だけのちがい（部首は同じ）
B=[];BI={};L=[];mode=0
for ln in (R/'data/bushu.txt').read_text(encoding='utf-8').splitlines():
    if not ln or ln[0]=='#':continue
    if ln.startswith('== '):
        t,e,p=ln[3:].split('|');L.append({'t':t,'e':e,'p':p,'c':[]});mode=1;continue
    if not mode:
        b,e,j,f=ln.split('|');BI[b]=len(B);B.append([b,e,j,[x.split(':') for x in f.split(';')]])
    else:
        for x in ln.split():
            f=x[0];L[-1]['c'].append([f,x[1:]])
F2B={f[0]:b[0] for b in B for f in b[3]}
F2B['月']='肉';C={};NO=[]
order={c['k']:i for i,c in enumerate(DATA)}
for k,(f,b,kd) in RAW.items():
    if k in FIX:f,b=FIX[k]
    elif kd=='邑':f,b='⻏','邑'
    b={'𠮷':'口'}.get(b,b)
    fs=[x[0] for x in B[BI[b]][3]];f={'𠮷':'口'}.get(f,f);assert f in fs,(k,f,b,fs)
    st,p,n=pos.radical(k)
    if k==f or k==b or not st:p='そのもの' if (k==f or k==b) else p or 'ほか'
    if k in FIX and k not in SAFE:st=[]
    tot=next(len(c['s']) for c in [DATA[order[k]]])
    if p=='そのもの' and (k==f or k==b):st=list(range(1,tot+1))
    elif len(st)==tot:st=[];NO.append(k)   # 部品に分けた記録がなく、部首の所だけを示せない字
    # 画の番号は「1-3,8」の形に
    r=[]
    for x in st:
        if r and r[-1][1]==x-1:r[-1][1]=x
        else:r.append([x,x])
    comp=''.join(dict.fromkeys(x[0] for x in pos.parse(k)))
    C[k]=[BI[b],fs.index(f),p,','.join(f'{a}-{b}' if a!=b else str(a) for a,b in r),0 if k not in FIX or k in SAFE else 1,comp]
for l in L:
    for c in l['c']:
        f=c[0];b={'月':'肉'}.get(f,F2B.get(f));assert b in BI,(f,)
        ex=[k for k,v in C.items() if B[v[0]][0]==b and B[v[0]][3][v[1]][0]==f and v[2]==l['p'] and not v[4]]
        c.insert(1,BI[b]);c.append(len(ex))
        if len(ex)<4:   # その位置の字が少ないときは、同じ形の字すべてから例を出す（印1）
            c.append(1);n=sum(B[v[0]][0]==b and B[v[0]][3][v[1]][0]==f and not v[4] for v in C.values());print('少ない→全体',c,n)
print('部首の所を示せない字',len(NO),''.join(NO))
js='/* 部首のコースのデータ。tools/build_bushu.py で作る（手で直さない）。名前・意味は data/bushu.txt。部首にあたる画と部品は AnimCJK（FM&SH）dictionaryJa をもとにし、部首は KANJIDIC2（EDRDG）と照合した。 */\n'
js+='const BU='+json.dumps({'B':B,'L':L,'C':C},ensure_ascii=False,separators=(',',':'))+';\n'
(R/'data/bushu.js').write_text(js,encoding='utf-8')
print('部首',len(B),'課',len(L),'学ぶ部首',sum(len(l['c']) for l in L),'字',len(C),len(js)//1000,'KB');print(collections.Counter(v[2] for v in C.values()))
# 端末の文字にないことがある形（CJK部首補助・BMPの外）は、例の字の部首の画で描く：F={形:[字,x,y,幅,高さ]}
D={c['k']:c for c in DATA};F={}
def box(k):
    st=[i for r in C[k][3].split(',') for a in [r.split('-')] for i in range(int(a[0]),int(a[-1])+1)];xs=[];ys=[]
    for i in st:
        for p in D[k]['s'][i-1]['p']:
            assert not re.search('[a-zHVA]',p['d'].replace('Z','').replace('z','')),(k,p['d'][:80])
            n=[float(x) for x in re.findall(r'-?\d+\.?\d*',p['d'])];xs+=n[::2];ys+=n[1::2]
    return min(xs),min(ys),max(xs),max(ys)
for i,b in enumerate(B):
    for j,f in enumerate(b[3]):
        o=ord(f[0])
        if o>0xffff or 0x2e80<=o<=0x2fdf:
            ks=[k for k,v in C.items() if v[0]==i and v[1]==j and not v[4] and v[3]]
            if not ks:print('例なし',f);continue
            x0,y0,x1,y1=box(ks[0]);m=max(x1-x0,y1-y0)+40;F[f[0]]=[ks[0],round((x0+x1-m)/2),round((y0+y1-m)/2),round(m)]
js=js.replace('const BU={','const BU={"F":'+json.dumps(F,ensure_ascii=False,separators=(',',':'))+',',1)
(R/'data/bushu.js').write_text(js,encoding='utf-8');print('画で描く形',len(F),''.join(F))
