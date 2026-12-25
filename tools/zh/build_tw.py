#!/usr/bin/env python3
"""tw_final.json（台湾の標準の順にした字形）から data/tw/*.js を作る。大陸と順がちがう字も調べる"""
import sys,json,re,os,math,collections,unicodedata
sys.path.insert(0,'/home/claude/unihan')
from uload import load as uload
from tw import *
import build_zh_lib as L
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
F=json.load(open('tw_final.json'));Hs=json.load(open('final.json'));zk=json.load(open('/home/claude/nicchu-kanji-zukan/data/zukan.json'));Z=zk['chars']
KM=uload('kMandarin.txt')
idx=open('/home/claude/kanji-hanzi-drill/index.html',encoding='utf-8').read()
CJ=json.JSONDecoder().raw_decode(idx,idx.index('const CJ=')+9)[0]
T2J=collections.defaultdict(list)
for j,ps in CJ.items():
    for s,t in ps:
        for c in t:T2J[c].append(j) if j not in T2J[c] else None
# 日本の新字体（OpenCC JPVariants）
import opencc
JPV={}
for l in open(os.path.dirname(opencc.__file__)+'/dictionary/JPVariants.txt',encoding='utf-8'):
    a,b=l.rstrip('\n').split('\t');JPV[a]=b.split(' ')[0]
JOYO=set(CJ)
# 台湾の読み：教育部《重編國語辭典修訂本》の見出しの読みのうち、よく使う読み（Unihan・図鑑の読み）にあるもの。Unihanの主な読みが辞典にないときは、辞典の1番目の読みを先に置く
MOE_={}
for e in json.load(open('mdd/dict-revised.json')):
    if len(e['title'])==1:MOE_[e['title']]=[(h.get('pinyin') or '',h.get('bopomofo') or '') for h in e['heteronyms']]
def clean(p):return re.split('[ ,，(（]',re.sub(r'^[（(].*?[)）]','',p).strip())[0]
T1=[]
FIX={'質':['zhí','zhì'],'圾':['sè'],'呀':['ya','yā'],'噢':['ō'],'裳':['shang','cháng'],'台':['tái','tāi'],'拈':['niān'],'喲':['yo'],'柞':['zuò'],'期':['qí','jī']}   # 辞典の並びだけでは決められない字（目で見て決めた）
def yomi(k,s):
    v=KM.get(k,'').split();main=v[-1] if v else '';m=[]
    for p,b in MOE_.get(k,[]):
        p=unicodedata.normalize('NFC',clean(p))
        if p and p not in m:m.append(p)
    if k in FIX:return FIX[k],0
    if not m:return [main] if main else [],0
    know=[main]+(Z[s]['py'] if s else [])
    r=[p for p in m if p in know]
    if k in FIX:return FIX[k],0
    base=lambda p:''.join(c for c in unicodedata.normalize('NFD',p) if c not in '\u0304\u0301\u030c\u0300')
    if main in r:
        r.remove(main);r=[main]+r
        if m[0] not in know and base(m[0])==base(main):T1.append((k,main,m[:3]))
        return r[:4],0
    return ([m[0]]+[p for p in r if p!=m[0]])[:4],1
# --- 注音
INI=dict(zip('b p m f d t n l g k h j q x zh ch sh r z c s'.split(),'ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙ'))
FIN={'iai':'ㄧㄞ','a':'ㄚ','o':'ㄛ','e':'ㄜ','ê':'ㄝ','ai':'ㄞ','ei':'ㄟ','ao':'ㄠ','ou':'ㄡ','an':'ㄢ','en':'ㄣ','ang':'ㄤ','eng':'ㄥ','er':'ㄦ','i':'ㄧ','ia':'ㄧㄚ','io':'ㄧㄛ','ie':'ㄧㄝ','iao':'ㄧㄠ','iu':'ㄧㄡ','iou':'ㄧㄡ','ian':'ㄧㄢ','in':'ㄧㄣ','iang':'ㄧㄤ','ing':'ㄧㄥ','iong':'ㄩㄥ','u':'ㄨ','ua':'ㄨㄚ','uo':'ㄨㄛ','uai':'ㄨㄞ','ui':'ㄨㄟ','uei':'ㄨㄟ','uan':'ㄨㄢ','un':'ㄨㄣ','uen':'ㄨㄣ','uang':'ㄨㄤ','ong':'ㄨㄥ','ueng':'ㄨㄥ','v':'ㄩ','ve':'ㄩㄝ','van':'ㄩㄢ','vn':'ㄩㄣ'}
def zhuyin(p):
    d=unicodedata.normalize('NFD',p);tone='';s=''
    for c in d:
        if c in '\u0304\u0301\u030c\u0300':tone={'\u0304':'','\u0301':'ˊ','\u030c':'ˇ','\u0300':'ˋ'}[c]
        elif c=='\u0308':s=s[:-1]+'v'
        else:s+=c
    lt=not any(c in d for c in '\u0304\u0301\u030c\u0300')
    if s.startswith('yu'):s='v'+s[2:]
    elif s.startswith('yi'):s='i'+s[2:]
    elif s.startswith('y'):s='i'+s[1:]
    elif s.startswith('wu'):s='u'+s[2:]
    elif s.startswith('w'):s='u'+s[1:]
    m=re.match(r'(zh|ch|sh|[bpmfdtnlgkhjqxrzcs]?)(.*)',s);a,b=m.groups()
    if a in('j','q','x') and b.startswith('u'):b='v'+b[1:]
    if a in('zh','ch','sh','r','z','c','s') and b=='i':b=''
    r=(INI[a] if a else '')+(FIN[b] if b else '')
    return ('˙'+r) if lt else r+tone
from opencc import OpenCC
S2T=OpenCC('s2tw');by=collections.defaultdict(list)
for x in json.load(open('/home/claude/hsk-chuken-vocab/words.json')):
    for v,p in zip(x['w'].split('|'),x['p'].split('|')):
        if not re.fullmatch(r'[\u3400-\u9fff]+',v) or not x['s'] or not x['s'][0][1]:continue
        t=S2T.convert(v)
        for ch in dict.fromkeys(t):by[ch].append((x['h'] or 99,abs(len(t)-2),t,p,x['s'][0][1]))
def simp(k):
    if k in Z:return k
    return zk['from'].get(k,'')
chg=[];I=[];diff={}
def strong(k):
    """大陸の順との比べ：同じ字で画数が同じとき、教育部の順に並べると順が変わるか"""
    c=Hs[k][1]
    if len(c['strokes'])!=len(moe(k)):return 2
    q,rv,d,dg=match(c,k)
    return 1 if list(q)!=list(range(len(q))) and dg.sum()-d.sum()>90 else 0
ks=sorted([k for k in MK if k!='\U000ff307'],key=lambda k:(len(moe(k)),k))
for k in ks:
    s=simp(k)
    py,ch=yomi(k,s);chg.append((k,KM.get(k),py)) if ch else None
    jx=JPV.get(k,k)
    jp=[jx] if jx in JOYO else [k] if k in JOYO else T2J.get(k) or ([k] if s and any(j['c']==k for j in Z[s]['jp']) else [j['c'] for j in Z[s]['jp']] if s and k==s else [])
    df=strong(k) if k in Hs else 0;diff[k]=df;seen=[]
    for t in sorted(by.get(k,[]),key=lambda t:(t[0],t[1])):
        if t[2] not in [y[0] for y in seen]:seen.append([t[2],t[3],L.short(t[4])])
        if len(seen)==3:break
    I.append([k,'・'.join(py),'・'.join(zhuyin(p) for p in py),len(moe(k)),s if s!=k else '',''.join(jp),df,1 if F[k][0]=='c' else 0,seen])
tot=0
for c in range(0,len(ks),100):
    a=[L.pack(F[k][1]) for k in ks[c:c+100]];t=L.NOTE_TW+f'TWD[{c//100}]='+json.dumps(a,ensure_ascii=False,separators=(',',':'))+';\n';tot+=len(t);open(f'{OUT}/{c//100:02d}.js','w',encoding='utf-8').write(t)
S2=collections.defaultdict(str)
for x in I:
    if x[4]:S2[x[4]]+=x[0]
    for j in x[5]:
        if j!=x[0] and x[0] not in S2[j]:S2[j]+=x[0]
own={x[0] for x in I};S2={a:''.join(dict.fromkeys(b)) for a,b in S2.items() if a not in own or a in 'x'}
# 台湾の表にもある字（后・里・干など）は、その字を先に出し、ほかの候補も示す
AL={a:''.join(dict.fromkeys(''.join(x[0] for x in I if x[4]==a))) for a in own if any(x[4]==a for x in I)}
open(f'{OUT}/index.js','w',encoding='utf-8').write('const TWI='+json.dumps(I,ensure_ascii=False,separators=(',',':'))+';\nconst TWD=[];\nconst TWF='+json.dumps({**S2},ensure_ascii=False,separators=(',',':'))+';\nconst TWA='+json.dumps(AL,ensure_ascii=False,separators=(',',':'))+';\n')
print(tot/1e6,'MB',collections.Counter(diff.values()),'拼音なし',[x[0] for x in I if not x[1]],'簡体字なし',[x[0] for x in I if not simp(x[0])][:40])
print('順がちがう',''.join(k for k in ks if diff[k]==1));print('画数がちがう',''.join(k for k in ks if diff[k]==2)[:300])
print([x[:7] for x in I if x[0] in '發髮後乾學垃圾期行的𪜶呎著'],len(I));print('読みを替えた',len(chg),chg[:300])
print('先頭がちがう',len(T1),T1)
# 注音の変換を辞典の注音と照合
bad=[(k,x) for x in I for k in [x[0]] for p,b in MOE_.get(k,[]) if unicodedata.normalize('NFC',clean(p)) in x[1].split('・') and re.sub(r'^（.*?）','',b).strip() not in x[2].split('・')];print('注音の食い違い',len(bad),[(k,MOE_[k][:3],x[2]) for k,x in bad[:12]])
json.dump([k for k in ks if diff[k]],open('tw_diff.json','w'),ensure_ascii=False)
