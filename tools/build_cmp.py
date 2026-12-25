#!/usr/bin/env python3
"""「3つの書き方」コースのデータ data/cmp.js を作る。python3 tools/build_cmp.py（numpy・scipy が要る）
常用漢字2136字に、大陸の字（data/zh）と台湾の字（data/tw）を対応づけ、同じ文字・同じ画数のものは画を位置で
対応づけて、書く順がちがう画を調べる。CMP[字]=[大陸の字の列,台湾の字の列,大陸の順,台湾の順,組]
順：0＝同じ、[画の番号…]＝その画の順がちがう、1＝文字がちがう、2＝同じ文字で画数がちがう、3＝その表に字がない
CMP[字][4]＝組：a 日本だけ順がちがう、b 大陸だけ、c 台湾だけ、d 3つともちがう、e 画数がちがう、f 文字がちがう、g 3つともおなじ、h 表にない"""
import sys,glob,collections;sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent/'cmp'))
from match import *
def load(d,n):
    I=const(f'{d}/index.js',n+'I');Z={}
    for f in sorted(glob.glob(f'{R}/{d}/[0-9]*.js')):
        t=open(f,encoding='utf-8').read();b=int(pathlib.Path(f).stem);v=D.raw_decode(t,t.index('=')+1)[0]
        for k,r in enumerate(v):Z[I[b*100+k][0]]=r
    return I,Z
J={o['k']:o for o in html('DATA')};CJ=html('CJ')
ZI,ZZ=load('data/zh','ZH');TI,TZ=load('data/tw','TW')
# 字の対応の補い（表の対応にないもの）。左の国の字がその表にあるときだけ使う
AZ=dict(zip('働彫疎諮闘𠮟慄汎','动雕疏咨斗叱栗泛'))
AT=dict(衆='眾',裏='裡',着='著',鋭='銳',艶='豔',汚='汙污',啓='啟',娯='娛',奨='獎',嬢='孃',勅='敕',凄='淒',疎='疏',踪='蹤',滝='瀧',闘='鬥',鉢='缽',彫='雕',働='動',携='攜',𠮟='叱',遊='遊',彙='彙')
# 日本の新字体が別の字とたまたま同じ形になったもの：もとの字に当たる字を先に出す
FIRST={'芸':'艺藝','欠':'缺','缶':'罐','弁':'辩辯','乾':'干乾','浜':'滨濱','瞭':'了瞭','机':'机'}
# 簡体字で1字にまとまった字は、日本の字ごとに正しい台湾の字だけを使う
TWO=dict(発='發',髪='髮',歴='歷',暦='曆',臓='臟')
TH=.12   # 入れかえで近くなる量がこれより小さいときは、見分けられない小さなずれとみて「同じ」とする
def cand(I,ji,Z,k,extra):
    ex=[c for c in extra if c in Z]
    # 台湾の字は、対応の表（CJ）にある字を使う。表の「日本の字」の欄は、簡体字が同じ字（発と髮など）も入るため、表にないときだけ使う
    a=ex if ji==5 and (ex or k in Z) else [x[0] for x in I if k in x[ji]]+ex
    if k in Z:a.insert(0,k)
    a=[c for c in FIRST.get(k,'') if c in a or c in Z]+a
    return list(dict.fromkeys(a))
low=[];ITO=set('絵細紙線組級終緑練給結縄続約紀経織績絶総統編綿絹紅縦縮純納維緯縁緩糾繰継絞綱紺緒紹紳繊繕綻締緻縛紛縫紡網紋絡')
def order(a,b,tag):
    q,m,g,c=match(a,b);n=len(a);seen=set();out=[]
    for i in range(n):
        if i in seen or q[i]==i:continue
        cy=[i];x=q[i]
        while x!=i:cy.append(x);x=q[x]
        seen|=set(cy);gain=sum(c[x][x]-c[x][q[x]] for x in cy)
        # 並んだ2本の線の長さがちがうだけのとき（寧の皿と丁など）：2画の並び方（向き）が両方で同じなら、入れかわっていない
        if len(cy)==2:
            ce=lambda v,x,y:((v[y,2:4]+v[y,4:6])-(v[x,2:4]+v[x,4:6]))/2
            u,w=ce(a,*cy),ce(b,*cy);l=np.hypot(*u)*np.hypot(*w)
            if min(np.hypot(*u),np.hypot(*w))>.05 and u@w/l>.7:low.append((tag,[x+1 for x in cy],'並びが同じ'));continue
        if tag[0]=='台' and cy==[3,4] and tag[1] in ITO:out+=cy;continue   # 糸へんの下の3画：日本は中・左・右、台湾は左・中・右
        if gain<TH:low.append((tag,[x+1 for x in cy],round(float(gain),3)));continue
        if gain<.3:low.append((tag,[x+1 for x in cy],round(float(gain),3),'採用'))
        out+=cy
    if out:q=[q[i] if i in out else i for i in range(n)]
    else:q=list(range(n))
    return q,sorted(x+1 for x in out),m
FIX={}
def one(k,cs,Z,t):
    if not cs:return 3,None
    h=cs[0]
    if h!=k:return 1,None
    if len(Z[h][0])!=len(J[k]['s']):return 2,None
    if k in FIX:return FIX[k],None
    q,o,m=order(jp(J[k]),zh(Z[h]),t+k)
    if m>.3:print('形が遠い',t,k,round(float(m),2),o)
    return (o or 0),q
if __name__=='__main__':
    out={};dif={x[0]:x[6] for x in TI};bad=[]
    for k in J:
        a=cand(ZI,4,ZZ,k,AZ.get(k,''));b=cand(TI,5,TZ,k,''.join(x[1] for x in CJ.get(k,[]))+AT.get(k,''))
        if k in TWO:b=[TWO[k]]
        if k in AT and AT[k][0] in b and k not in TZ:b=[AT[k][0]]+[x for x in b if x!=AT[k][0]]
        p,pq=one(k,a,ZZ,'大');r,rq=one(k,b,TZ,'台');out[k]=[''.join(a),''.join(b),p,r,'f' if 1 in(p,r) else 'h' if 3 in(p,r) else 'e' if 2 in(p,r) else 'g' if p==0 and r==0 else 'c' if p==0 else 'b' if r==0 else 'a' if pq==rq else 'd']
        if pq and rq and (pq!=rq)!=(dif.get(k)==1):bad.append((k,p,r,dif.get(k)))
    print('小さなずれ',low);print('大陸・台湾の照合と合わない',len(bad),bad)
    f=lambda i:collections.Counter('順' if isinstance(v[i],list) else v[i] for v in out.values());print('大陸',f(2),'台湾',f(3))
    print(sorted(collections.Counter(v[4] for v in out.values()).items()),{g:''.join(k for k in out if out[k][4]==g)[:40] for g in 'abcdeh'})
    print('台湾なし',''.join(k for k in out if out[k][3]==3));print('大陸なし',''.join(k for k in out if out[k][2]==3))
    print('台湾の1番目が日本とちがう字',' '.join(k+v[1] for k,v in out.items() if v[3]==1 and len([*v[1]])>1))
    (R/'data/cmp.js').write_text('/* 日本・大陸・台湾の書き方の対応（tools/build_cmp.py で作る。手で直さない）© 上野振宇 */\nconst CMP='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
