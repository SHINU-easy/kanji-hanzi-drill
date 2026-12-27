#!/usr/bin/env python3
"""書き順のちがいのプリントを作る。python3 tools/build_junsho.py [PDFを置くフォルダー]（numpy・scipy・opencc、PDFは playwright も要る）
nihon-jun.html：日本だけ順がちがう字（中国語を使う生徒向け、説明は日本語と簡体字）、nihon-jun-hant.html：同じものの繁体字版
tairiku-jun.html：大陸だけ順がちがう字、taiwan-jun.html：台湾だけ順がちがう字（どちらも中国語を学ぶ日本の生徒向け）
chugoku-jun.html：日本だけ順がちがう字を、大陸・台湾の順で練習する（中国語を学ぶ日本の生徒向け、大陸の字形）、chugoku-jun-hant.html：同じものの台湾の字形版
nihon-jun-tairiku.html・nihon-jun-taiwan.html：大陸だけ・台湾だけ順がちがう字を、日本の順で練習する（中国語を使う生徒向け。説明は簡体字・繁体字）
purinto.html：9種類のプリントを「だれに・どの字で」から選ぶ案内ページ
mittsu-jun.html：3つともちがう字（日本・大陸・台湾の順を並べて練習する。説明は日本語・簡体字・繁体字）
字は data/cmp.js の組 a・b・c・d。ちがい方の型と説明は下の TA・TA2・TB・TB2・TC・TC2・TD（[題, 日本語, 中国語, 見本の字, 字]）"""
import json,re,sys
from pathlib import Path
from opencc import OpenCC
from build_cmp import *
C=const('data/cmp.js','CMP');YO=html('YOMI');S2T=OpenCC('s2twp').convert
# 母語話者の直し：data/i18n/junsho-fix.json の {"zh-CN"・"zh-TW":{このファイルの簡体字の文:直した文}}（tools/apply_review.py が書く）。繁体字は、直しがなければ簡体字から変換する
FIXP=R/'data/i18n/junsho-fix.json';FIX=json.loads(FIXP.read_text(encoding='utf-8')) if FIXP.exists() else {'zh-CN':{},'zh-TW':{}}
HT0=lambda t:S2T(t).replace('臺灣','台灣');HS=lambda t:FIX['zh-CN'].get(t,t);HT=lambda t:FIX['zh-TW'].get(t,HT0(t))
PY={x[0]:x[1].split('・')[0] for x in ZI};TP={x[0]:(x[1].split('・')[0],x[2].split('・')[0]) for x in TI}
SKIP={}   # プリントに入れない字：理由
TA=[['「王」の形','いちばん上の横のすぐあとに、縦を書きます。','写完最上面的横，马上写竖。','王','王玉主住注柱往全球望皇班珠珍玩狂旺琴呈程栓斑璧弄'],
['「生」「青」の形','横が3本あるとき、1本目の横のすぐあとに、縦を書きます。','有三横的时候，写完第一横，马上写竖。','生','生青星晴清精素表美姓牲醒契'],
['「田」の形','中は、縦を先に、横をあとに書きます。','里面先写竖，后写横。','田','田男思番界留略胃鼻福富副畏畜畔幅翻翼雷累衡'],
['「由」「曲」の形','中の縦を先に書き、そのあとで横を書きます。','先写里面的竖，再写横。','曲','由油宙笛抽袖演曲典曹槽'],
['「集」「推」の「隹」','「隹」は、いちばん上の横のすぐあとに、縦を書きます。','“隹”写完最上面的横，马上写竖。','集','集推唯雄准焦礁稚椎堆催雌濯'],
['「耳」の形','右の縦は、「耳」の最後に書きます。','右边的竖，在“耳”里最后写。','耳','耳取最撮趣'],
['「右」「有」の形','短い「ノ」を先に、横をあとに書きます。（「左」「友」「在」「存」は、日本でも横が先です。）','先写短撇，后写横。（“左”“友”“在”“存”在日本也是先写横。）','右','右有布希'],
['「北」の形','左がわは、横を先に、縦をあとに書きます。','左边先写横，后写竖。','北','北背'],
['「虎」の形','左の長い「ノ」を先に、上の横をあとに書きます。','先写左边的长撇，后写上面的横钩。','虎','虎虞虐'],
['そのほかの字','赤い画の順を、1つずつ確かめましょう。','请逐个确认红色笔画的顺序。','','登澄寒塞座挫所勇脊凹凸']]
TB=[['「舟」「母」の形','上の点のすぐあとに横を書き、下の点を最後に書きます。','','舟','舟船航舷舶般搬母'],
['「皮」の形','上の横（かぎ）を先に、左の「ノ」をあとに書きます。','','皮','皮波破婆彼披疲被'],
['「出」の形','まん中の長い縦を、左と右の画のあとに書きます。','','出','出屈掘窟拙'],
['そのほかの字','赤い画の順を、1つずつ確かめましょう。','','','升秀']]
TC=[['「快」「忙」の「忄」','左の点、長い縦、右の点の順に書きます。','','忙','忙快怪悟恨惜悼惰慎慢愉憧憬'],
['「我」「伐」の「戈」','右上の点を先に、「ノ」を最後に書きます。','','我','我伐戒域械裁栽惑'],
['「里」の形','「日」の下の横を先に、長い縦をあとに書きます。','','里','里野埋重童量瞳'],
['「戸」の形','いちばん上の画のすぐあとに、左の長い「ノ」を書きます。','','房','房肩扇扉偏'],
['そのほかの字','赤い画の順を、1つずつ確かめましょう。','','','再善膳']]
# TA と同じ字を、大陸・台湾の順で書くときの説明
TA2=[[t[0],x,'',*t[3:]] for t,x in zip(TA,['2本目の横を先に、縦をあとに書きます。','横が3本あるとき、2本目の横のあとに、縦を書きます。','中は、横を先に、縦をあとに書きます。','中の横を先に書き、そのあとで縦を書きます。',
'「隹」の右の縦は、3本目の横のあとに書きます。','左右の縦を先に書き、中の横と、下の画をあとに書きます。','横を先に、短い「ノ」をあとに書きます。（「左」「友」「在」「存」と同じ順です。）','左がわは、縦を先に、横をあとに書きます。','上の横（かぎ）を先に、左の長い「ノ」をあとに書きます。','赤い画の順を、1つずつ確かめましょう。'],strict=True)]
# 「契」は、大陸・台湾では3本目の横のあとに縦を書くので、「生」「青」の型の説明と合わない
TA2[1][4]=TA2[1][4].replace('契','');TA2[9][4]+='契'
# TB・TC と同じ字を、日本の順で書くときの説明
TB2=[[t[0],*x,*t[3:]] for t,x in zip(TB,[('上の点、下の点を先に書き、そのあとで横を書きます。','先写上面的点和下面的点，后写横。'),('左の「ノ」を先に、上の横（かぎ）をあとに書きます。','先写左撇，后写上面的横钩。'),('「出」は、まん中の長い縦から書きます。','“出”先写中间的长竖。'),('赤い画の順を、1つずつ確かめましょう。','请逐个确认红色笔画的顺序。')],strict=True)]
TC2=[[t[0],*x,*t[3:]] for t,x in zip(TC,[('左の点、右の点、長い縦の順に書きます。','按照左点、右点、长竖的顺序写。'),('「ノ」を先に、右上の点をあとに書きます。','先写撇，后写右上角的点。'),('長い縦を先に、「日」の下の横をあとに書きます。','先写长竖，后写“日”下面的横。'),('左の長い「ノ」は、上の3つの画のあとに書きます。','左边的长撇，写在上面三笔之后。'),('赤い画の順を、1つずつ確かめましょう。','请逐个确认红色笔画的顺序。')],strict=True)]
# 3つともちがう字：[題, 日本, 大陸, 台湾, 字]。順の説明は [日本語, 中国語]
TD=[['「必」の形',['まん中の点 → 長い「ノ」 → 曲がる画 → 左の点 → 右の点','中点 → 长撇 → 卧钩 → 左点 → 右点'],['左の点 → 曲がる画 → まん中の点 → 長い「ノ」 → 右の点','左点 → 卧钩 → 中点 → 长撇 → 右点'],['「心」を書いてから、長い「ノ」を最後に','先写完“心”，最后写长撇'],'必泌密蜜'],
['「成」「威」「越」の形',['左の画 → 上の横。終わりは「ノ」→ 右上の点','先左边一笔，后上横；最后先撇，后右上点'],['上の横 → 左の画。終わりは「ノ」→ 右上の点','先上横，后左边一笔；最后先撇，后右上点'],['上の横 → 左の画。終わりは右上の点 →「ノ」','先上横，后左边一笔；最后先右上点，后撇'],'成盛城威戚越'],
['「感」の形',['左の「ノ」→ 上の横。「心」は最後','先左撇，后上横；“心”最后写'],['上の横 → 左の「ノ」。「心」は最後','先上横，后左撇；“心”最后写'],['上の横 → 左の「ノ」。「心」は、右の長い画（斜めのはね）より先','先上横，后左撇；“心”写在右边的斜钩之前'],'感憾'],
['「角」の形',['中の縦 → 横 → 横','中竖 → 横 → 横'],['横 → 横 → 中の縦','横 → 横 → 中竖'],['横 → 中の縦 → 横','横 → 中竖 → 横'],'角解'],
['「害」の形',['横 → 縦 → 横 → 横','横 → 竖 → 横 → 横'],['横 → 横 → 横 → 縦','横 → 横 → 横 → 竖'],['横 → 横 → 縦 → 横','横 → 横 → 竖 → 横'],'害割'],
['「忄」のつく字',['「忄」は、左の点 → 右の点 → 縦','“忄”：左点 → 右点 → 竖'],['「忄」は日本と同じ。右がわの順がちがう','“忄”与日本相同，右边的顺序不同'],['「忄」は、左の点 → 縦 → 右の点。右がわは大陸と同じ','“忄”：左点 → 竖 → 右点；右边与大陆相同'],'情性怖'],
['そのほかの字',['赤いわくの画を、3つで見比べましょう','请比较红框里的笔画'],None,None,'理卵雇戴']]
QD=[('必',2),('成',5),('感',10),('角',5),('害',5),('性',3),('城',4),('理',2)]   # 日本の何画目か。大陸・台湾の番号は対応づけで出す
# 注意書きの確かめ：左・友・在・存は、日本でも横（1画目）が「ノ」より先
for k in '左友在存':
    b=jp(J[k]);assert b[0][4]-b[0][2]>b[0][5]-b[0][3] and C[k][2] in(0,1,2),k
QA=[('玉',2),('住',5),('青',2),('美',4),('男',3),('曲',3),('推',8),('雄',9),('取',6),('最',10),('右',1),('布',2),('北',1),('背',2),('虎',3),('登',4)]
QB=[('舟',5),('船',6),('母',4),('航',5),('皮',1),('波',5),('破',6),('被',7),('出',3),('屈',6),('升',2),('秀',6)]
QC=[('忙',3),('快',2),('悟',2),('我',6),('伐',6),('械',10),('里',5),('重',8),('野',6),('肩',2),('房',3),('善',5)]
js=lambda k:[[p['d'] for p in s['p']] for s in J[k]['s']];zs=lambda k:[[d] for d in ZZ[k][0]];ts=lambda k:[[d] for d in TZ[k][0]]
yomi=lambda k:[y[0] for y in YO.get(k,[]) if not y[2]][:2]
# 名前：組、順の列、書く国、もう一方、字形、もう一方の字形、読み、中国語の説明、改ページする型、テスト、題
V={'nihon-jun':dict(g='a',ix=2,own='日本',oth='大陸・台湾',ds=js,od=zs,rd=yomi,T=TA,Q=QA,pg=(0,1,2,3,4,5,7,9),cc=HS,lg='zh-CN',pdf='日本の書き順プリント_日本だけ順がちがう漢字'),
'nihon-jun-hant':dict(g='a',ix=2,own='日本',oth='大陸・台湾',ds=js,od=ts,rd=yomi,T=TA,Q=QA,pg=(0,1,2,3,4,5,7,9),cc=HT,lg='zh-TW',pdf='日本の書き順プリント_日本だけ順がちがう漢字_繁体字版'),
'nihon-jun-tairiku':dict(g='b',ix=2,own='日本',oth='大陸',ds=js,od=zs,rd=yomi,T=TB2,Q=QB,pg=(0,1,2),cc=HS,lg='zh-CN',pdf='日本の書き順プリント_大陸だけ順がちがう漢字'),
'nihon-jun-taiwan':dict(g='c',ix=3,own='日本',oth='台湾',ds=js,od=ts,rd=yomi,T=TC2,Q=QC,pg=(0,1,2,3),cc=HT,lg='zh-TW',pdf='日本の書き順プリント_台湾だけ順がちがう漢字'),
'chugoku-jun':dict(g='a',ix=2,own='大陸・台湾',oth='日本',ds=zs,od=js,rd=lambda k:[PY[k]],T=TA2,Q=QA,pg=(0,1,2,3,4,5,7,9),cc=None,lg='zh-CN',pdf='大陸と台湾の書き順プリント_日本だけ順がちがう漢字_大陸の字形'),
'chugoku-jun-hant':dict(g='a',ix=3,own='大陸・台湾',oth='日本',ds=ts,od=js,rd=lambda k:list(TP[k]),T=TA2,Q=QA,pg=(0,1,2,3,4,5,7,9),cc=None,lg='zh-TW',pdf='大陸と台湾の書き順プリント_日本だけ順がちがう漢字_台湾の字形'),
'tairiku-jun':dict(g='b',ix=2,own='大陸',oth='日本・台湾',ds=zs,od=js,rd=lambda k:[PY[k]],T=TB,Q=QB,pg=(0,1,2),cc=None,lg='zh-CN',pdf='大陸の書き順プリント_大陸だけ順がちがう漢字'),
'taiwan-jun':dict(g='c',ix=3,own='台湾',oth='日本・大陸',ds=ts,od=js,rd=lambda k:list(TP[k]),T=TC,Q=QC,pg=(0,1,2,3),cc=None,lg='zh-TW',pdf='台湾の書き順プリント_台湾だけ順がちがう漢字')}
GR='<path d="M500 0V1000M0 500H1000" stroke="#c9a" stroke-width="6" stroke-dasharray="22 18" fill="none"/>'
def svg(ds,n,red=True,light=False,grid=False):
    h='<svg viewBox="0 0 1000 1000">'+(GR if grid else '')
    for i,x in enumerate(ds[:n]):
        f='#c8c8c8' if light else '#c0392b' if red and i==n-1 else '#222';h+=''.join(f'<path d="{d}" fill="{f}"/>' for d in x)
    return h+'</svg>'
def page(pdf,top,body,OTH):
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{pdf.replace("_","：")}</title>
<style>
@page{{size:A4 portrait;margin:9mm 12mm}}*{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;color:#222;background:#fff;font-family:"Hiragino Sans","Yu Gothic","Noto Sans CJK JP","Noto Sans JP",sans-serif}}[lang=zh-CN]{{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}[lang=zh-TW]{{font-family:"PingFang TC","Microsoft JhengHei","Noto Sans CJK TC",sans-serif}}
.top{{background:#eef5f0;padding:10px 16px;font-size:14px}}.top button{{font-size:16px;padding:8px 18px}}.pg{{break-after:page;max-width:186mm;margin:0 auto}}.pg:last-of-type{{break-after:auto}}
header{{display:flex;align-items:flex-end;border-bottom:2px solid #222;padding-bottom:1mm}}h1{{font-size:18pt;margin:0;white-space:nowrap}}.nm{{margin-left:auto;font-size:11pt;white-space:nowrap}}.nm i{{display:inline-block;width:44mm;border-bottom:1px solid #222;margin-left:1mm}}
.ld{{font-size:11pt;line-height:1.45;margin:1.5mm 0 2mm}}.ty{{break-inside:avoid;break-after:avoid;border:.4mm solid #2f6f4f;border-radius:2mm;padding:1.5mm 3mm;margin:2mm 0}}h2{{font-size:14pt;margin:0;color:#2f6f4f}}.ty p{{font-size:11.5pt;line-height:1.45;margin:.5mm 0 1mm}}
.cmp .cr{{display:flex;align-items:center;gap:1mm;margin-top:.8mm}}.cr b{{width:23mm;font-size:11pt;white-space:nowrap}}svg{{display:block;width:100%;height:auto}}
.q{{width:10.6mm;border:.25mm solid #999;position:relative;background:#fff}}.q span{{position:absolute;left:.6mm;top:0;font-size:7.5pt;line-height:1.2;color:#555}}.q.df{{background:#fbe3e0;border:.5mm solid #c0392b}}
.row{{display:grid;grid-template-columns:16mm 14mm auto 1fr;gap:1.4mm;align-items:center;break-inside:avoid;padding:.6mm 0;border-bottom:.2mm dotted #999}}.lb{{font-size:11pt}}.lb b{{line-height:1.1;display:block}}.lb span{{display:block;font-size:8.5pt;line-height:1.2;white-space:nowrap}}.bs{{display:flex;gap:1.2mm;justify-content:flex-end}}.st .q{{width:14mm;height:14mm}}.st .q svg{{width:11.8mm;margin:1.8mm 0 0 1.8mm}}.st .q span{{font-size:10pt;font-weight:700;color:#c0392b}}.st{{display:flex;flex-wrap:wrap;gap:.7mm}}.bx{{border:.35mm solid #333;width:14mm;height:14mm}}.md{{border:.6mm solid #333;width:14mm}}
.tg{{display:grid;grid-template-columns:repeat(2,1fr);gap:4mm 10mm;margin-top:3mm}}.tq{{display:flex;align-items:center;gap:3mm;font-size:13pt;break-inside:avoid}}.tq>b{{width:8mm;text-align:right}}.tq svg{{width:25mm;border:.3mm solid #666}}.an{{width:20mm;height:15mm;border:.5mm solid #222;display:flex;align-items:center;justify-content:center;font-size:22pt}}.an em{{font-style:normal;color:#c0392b}}
/* 3つともちがう字 */
.kd{{break-inside:avoid;border:.3mm solid #888;border-radius:1.5mm;padding:.8mm 1.5mm;margin:1.5mm 0}}.kr{{display:flex;align-items:center;gap:1.2mm;padding:.4mm 0}}.kr+.kr{{border-top:.2mm dotted #999}}.kl{{width:22mm;font-size:10.5pt;line-height:1.15;flex:none}}.kl b{{display:block}}.kl span{{font-size:8.5pt;white-space:nowrap;display:block}}.kr .q{{width:var(--w);flex:none}}.kr .bx{{width:13mm;height:13mm;flex:none}}.kr .bx:first-of-type{{margin-left:auto}}.ks{{display:flex}}
.ty table{{border-collapse:collapse;width:100%;font-size:11pt;line-height:1.35}}.ty th{{width:14mm;text-align:left;vertical-align:top;font-weight:700}}.ty td{{padding:0 0 .8mm}}.ty td span{{font-size:9.5pt;color:#444}}.t3 .an{{width:16mm;height:13mm;font-size:19pt}}.t3 .tq svg{{width:22mm}}.t3 label{{font-size:10pt;text-align:center}}.t3{{grid-template-columns:1fr!important}}
footer{{max-width:186mm;margin:3mm auto 0;font-size:8pt;color:#555;line-height:1.5}}@media print{{.top{{display:none}}}}@media screen{{.pg{{padding:16px 0}}body{{min-width:186mm;padding:0 12px}}}}
</style></head><body><div class="top"><button onclick="print()">印刷する（A4たて）</button>　<a href="purinto.html">ほかのプリントを選ぶ</a><br>　{top}</div>
{body}
<footer>漢字 筆順れんしゅう（© 上野振宇）https://shinu-easy.github.io/kanji-hanzi-drill/　書き順は1つだけが正しいわけではなく、学校で教える順の例です。{OTH}大陸：GF 0023-2020。台湾：教育部の標準。大陸・台湾の字形は、Arphic PL KaitiM をもとにしたデータを変更したもの（Arphic Public License、ARPHICPL.TXT）。日本の字形の一部は Klee One（SIL OFL 1.1）をもとにしています。</footer></body></html>
'''
HD='<header><h1>{}</h1><div class="nm">　　月　　日（　　）　　　組　　　番　氏名<i></i></div></header>'
def build3(name='mittsu-jun',pdf='3つの書き順プリント_日本と大陸と台湾で3つともちがう漢字'):
    """3つともちがう字：1字ごとに、日本・大陸・台湾の順を3段に並べ、それぞれなぞって書く"""
    A=[k for k in J if C[k][4]=='d'];got=''.join(t[4] for t in TD);assert sorted(got)==sorted(A) and len(got)==len(set(got)),set(A)^set(got)
    two=lambda t:f'<span lang="zh-CN">{HS(t)}</span>　<span lang="zh-TW">{HT(t)}</span>'
    MAP={}
    for k in got:
        q=[order(jp(J[k]),zh(Z[k]),'台'+k if Z is TZ else '大'+k)[0] for Z in(ZZ,TZ)];MAP[k]=[(i+1,q[0][i]+1,q[1][i]+1) for i in range(len(q[0]))]
        assert sorted(q[0])==sorted(q[1])==list(range(len(q[0])));assert [sorted({t[j] for t in MAP[k] if t[0]!=t[j]}) for j in(1,2)]==[C[k][2],C[k][3]],k
    N=0
    def card(k):
        nonlocal N;N+=1;n=len(js(k));w=min(10.6,127/n);m=min(6,int((157-n*w)/14.2));assert m>1,k;h=''
        for l,ds,df,rd in(('日本',js(k),sorted({*C[k][2],*C[k][3]}),'・'.join(yomi(k))),('大陸',zs(k),C[k][2],PY[k]),('台湾',ts(k),C[k][3],TP[k][1])):
            h+=f'<div class="kr"><div class="kl"><b>{l}</b><span>{rd}</span></div><div class="ks">'+''.join(f'<div class="q{" df" if i in df else ""}"><span>{i}</span>{svg(ds,i)}</div>' for i in range(1,n+1))+'</div>'+f'<div class="bx">{svg(ds,n,light=True,grid=True)}</div>'+f'<div class="bx">{svg([],0,grid=True)}</div>'*(m-1)+'</div>'
        return f'<div class="kd" style="--w:{w:.2f}mm">{h}</div>'
    new=(0,1,3,4,5,6);body=''
    for i,t in enumerate(TD):
        if i in new:body+=('</section>' if body else '')+'<section class="pg">'+HD.format('3つの書き順')+'<p class="ld">日本・大陸・台湾の順を見比べて、それぞれの順で書きましょう。赤いわくは、順がちがう画です。うすい字は、なぞります。<br>'+two('请比较日本、大陆、台湾的笔顺。红框表示顺序不同的笔画。浅色的字请描写。')+'</p>'
        body+=f'<div class="ty"><h2>{i+1}　{t[0]}</h2><table>'+''.join(f'<tr><th>{l}</th><td>{x[0]}<br>{two(x[1])}</td></tr>' for l,x in zip(('日本','大陸','台湾') if t[2] else ('',),t[1:4]) if x)+'</table></div>'+''.join(card(k) for k in t[4])
    body+='</section>'
    for ans in(0,1):
        body+='<section class="pg">'+HD.format('確かめテスト'+('（答え）' if ans else ''))+'<p class="ld">赤い画は、日本・大陸・台湾の書き順では、それぞれ何画目ですか。数字を書きましょう。<br>'+two('红色的笔画，按照日本、大陆、台湾的笔顺，分别是第几笔？请写数字。')+'</p><div class="tg t3">'
        for i,(k,n) in enumerate(QD):
            a=MAP[k][n-1];assert len(set(a))>1
            body+=f'<div class="tq"><b>{i+1}</b><svg viewBox="0 0 1000 1000">'+''.join(''.join(f'<path d="{d}" fill="{"#c0392b" if j==n-1 else "#999"}"/>' for d in x) for j,x in enumerate(js(k)))+'</svg>'+''.join(f'<label>{l}<span class="an">{f"<em>{y}</em>" if ans else ""}</span></label>画目　' for l,y in zip(('日本','大陸','台湾'),a))+'</div>'
        body+='</div></section>'
    (R/f'{name}.html').write_text(page(pdf,f'日本・大陸・台湾で、書き順が3つともちがう常用漢字{N}字。型ごとに分かれているので、必要なページだけ印刷できます。最後のページはテストの答えです。',body,''),encoding='utf-8')
    print(name,N,'字',[(k,MAP[k][n-1]) for k,n in QD]);return pdf
# 案内ページ。w：ja＝日本の書き順を習う生徒、zh＝中国語を習う生徒。z：hans＝簡体字（大陸）、hant＝繁体字（台湾）。ページ数はPDFを作るときに確かめる
AN=[('nihon-jun',['ja'],['hans'],12,'日本の書き順','日本だけ順がちがう字','日本語・簡体字','田王右',''),
('nihon-jun-hant',['ja'],['hant'],12,'日本の書き順（繁体字版）','日本だけ順がちがう字','日本語・繁体字','田王右',''),
('nihon-jun-tairiku',['ja'],['hans'],5,'日本の書き順','大陸だけ順がちがう字','日本語・簡体字','出皮母',''),
('nihon-jun-taiwan',['ja'],['hant'],6,'日本の書き順','台湾だけ順がちがう字','日本語・繁体字','我里快',''),
('chugoku-jun',['zh'],['hans'],12,'大陸・台湾の書き順（大陸の字形）','日本だけ順がちがう字','日本語','田王右','拼音つき'),
('chugoku-jun-hant',['zh'],['hant'],12,'大陸・台湾の書き順（台湾の字形）','日本だけ順がちがう字','日本語','田王右','拼音・注音つき'),
('tairiku-jun',['zh'],['hans'],5,'大陸の書き順','大陸だけ順がちがう字','日本語','出皮母','拼音つき'),
('taiwan-jun',['zh'],['hant'],6,'台湾の書き順','台湾だけ順がちがう字','日本語','我里快','拼音・注音つき'),
('mittsu-jun',['ja','zh'],['hans','hant'],9,'日本・大陸・台湾の3つの書き順','3つとも順がちがう字','日本語・簡体字・繁体字','必成角','拼音・注音つき')]
def annai():
    G={g:sum(1 for k in J if C[k][4]==g and k not in SKIP) for g in 'abcd'};li=''
    for n,w,z,pg,own,what,lang,ex,rd in AN:
        v=V.get(n);g=v['g'] if v else 'd';f=v['ds'] if v else js;assert all(C[k][4]==g for k in ex)
        pic=''
        for k in ex:
            red=C[k][v['ix'] if v else 2];pic+='<svg viewBox="0 0 1000 1000" role="img" aria-label="'+k+'">'+''.join(f'<path d="{d}" fill="{"#c0392b" if i+1 in red else "#444"}"/>' for i,x in enumerate(f(k)) for d in x)+'</svg>'
        li+=f'<li data-w="{" ".join(w)}" data-z="{" ".join(z)}"><a href="{n}.html"><span class="pic">{pic}</span><span class="tx"><b>{own}</b><span>{what}　{G[g]}字</span><small>A4・{pg}ページ{"・"+rd if rd else ""}<br>説明：{lang}</small></span></a></li>'
    h='''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>書き順のちがいのプリントを選ぶ</title><style>
:root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#f4f6f5;color:#1c2421;font-family:"Hiragino Sans","Yu Gothic","Noto Sans CJK JP","Noto Sans JP",sans-serif;line-height:1.6}
main{max-width:860px;margin:0 auto;padding:20px 16px 40px}h1{font-size:25px;margin:6px 0 4px;line-height:1.35}p{margin:0 0 14px}a{color:#0d6147}
fieldset{border:0;margin:0 0 12px;padding:0}legend{font-weight:700;padding:0;margin-bottom:6px}.op{display:grid;grid-template-columns:1fr 1fr;gap:8px}
label{display:flex;gap:10px;align-items:center;background:#fff;border:2px solid #b9c5bf;border-radius:10px;padding:10px 12px;cursor:pointer;min-height:56px}label:has(:checked){border-color:#0d6147;background:#e5f3ec}label:has(:focus-visible){outline:3px solid #f0a500}input{width:20px;height:20px;accent-color:#0d6147;flex:none}label small{display:block;color:#53605a}
h2{font-size:18px;margin:22px 0 8px}ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}li a{display:flex;gap:16px;align-items:center;background:#fff;border:1px solid #b9c5bf;border-radius:10px;padding:12px 14px;color:inherit;text-decoration:none}li a:hover,li a:focus-visible{border-color:#0d6147;box-shadow:0 0 0 2px #0d614733}
.pic{display:flex;flex:none}.pic svg{width:58px;height:58px}.tx{display:grid}.tx b{font-size:17px;color:#0d6147;text-decoration:underline}.tx small{color:#53605a;font-size:14px}[hidden]{display:none!important}
button{font:inherit;padding:8px 16px;border:1px solid #7d8b84;border-radius:8px;background:#fff;color:inherit;cursor:pointer}footer{margin-top:26px;font-size:13px;color:#53605a}
@media(max-width:560px){.op{grid-template-columns:1fr}li a{flex-direction:column;align-items:flex-start;gap:6px}}
</style></head><body><main><a href="./">漢字 筆順れんしゅう</a><h1>書き順のちがいのプリントを選ぶ</h1><p>2つ選ぶと、配るプリントだけが残ります。赤い画は、順がちがう画です。</p>
<form id="f"><fieldset><legend>1. だれに配りますか</legend><div class="op"><label><input type="radio" name="w" value="ja"><span>中国語を使う生徒<small>日本の書き順を習う</small></span></label><label><input type="radio" name="w" value="zh"><span>日本の生徒<small>中国語の書き順を習う</small></span></label></div></fieldset>
<fieldset><legend>2. 中国語の字は、どちらですか</legend><div class="op"><label><input type="radio" name="z" value="hans"><span>簡体字<small>中国大陸</small></span></label><label><input type="radio" name="z" value="hant"><span>繁体字<small>台湾</small></span></label></div></fieldset><button type="button" id="r">選びなおす</button></form>
<h2 id="h" aria-live="polite"></h2><ul>'''+li+f'''</ul>
<p style="margin-top:18px"><a href="purinto-qr.html">このページのQRコード（A4・1枚）</a>：ほかの先生に紹介するときに使えます。</p><footer>プリントは、開いてから「印刷する」を押します。型ごとに分かれているので、必要なページだけ印刷できます。どのプリントにも、答えつきの確かめテストがあります。<br>書き順は1つだけが正しいわけではありません。ここでは、それぞれの学校でふつうに教える順を示しています。<br>© 上野振宇</footer></main>
<script>
const f=document.getElementById('f'),q=new URLSearchParams(location.search);for(const n of['w','z'])for(const i of f.elements[n])i.checked=i.value===q.get(n);
function show(){{const w=f.elements.w.value,z=f.elements.z.value,ok=e=>(!w||e.dataset.w.split(' ').includes(w))&&(!z||e.dataset.z.split(' ').includes(z));let n=0;
document.querySelectorAll('li[data-w]').forEach(e=>{{e.hidden=!ok(e);n+=!e.hidden}});
document.getElementById('h').textContent=(w&&z?'配るプリント：':w||z?'残っているプリント：':'ぜんぶのプリント：')+n+'種類';
const p=new URLSearchParams();if(w)p.set('w',w);if(z)p.set('z',z);try{{history.replaceState(null,'',location.pathname+(p+''?'?'+p:''))}}catch(e){{}}}}
f.addEventListener('change',show);document.getElementById('r').addEventListener('click',()=>{{f.reset();for(const i of f.querySelectorAll('input'))i.checked=false;show()}});show();
</script></body></html>'''
    (R/'purinto.html').write_text(h,encoding='utf-8');print('purinto',G)
def build(name,v):
    N=0;DS=v['ds'];A=[k for k in J if C[k][4]==v['g']];got=''.join(t[4] for t in v['T']);sk=set(SKIP)&set(A)
    assert len(got)==len(set(got)),'重なり';assert set(got)|sk==set(A),(set(A)-set(got)-sk,set(got)-set(A))
    OTH=('' if v['g']=='a' else f'このほかに、日本だけ順がちがう字（田・王・右など107字）と、3つともちがう字（必・成・感など23字）も、日本の順は{v["oth"]}とちがいます。') if v['own']=='日本' else 'このほかに、大陸だけ順がちがう字（皮・出など23字）、台湾だけ順がちがう字（里・我など36字）、3つともちがう字（必・成・感など23字）があります。' if v['g']=='a' else 'このほかに、日本だけ順がちがう字（田・王・右など107字）と、3つともちがう字（必・成・感など23字）も、'+v['own']+'の順は日本とちがいます。'
    ZH=lambda t:f'<br><span lang="{v["lg"]}">{v["cc"](t)}</span>' if v['cc'] else ''
    def cmp2(k):
        r=lambda l,ds:f'<div class="cr"><b>{l}</b>'+''.join(f'<div class="q{" df" if n in C[k][v['ix']] else ""}"><span>{n}</span>{svg(ds,n)}</div>' for n in range(1,len(ds)+1))+'</div>'
        return '<div class="cmp">'+r(v['own'],DS(k))+r(v['oth'],v['od'](k))+'</div>'
    N=0
    def row(k):
        nonlocal N;N+=1;ds=DS(k);n=len(ds)
        return f'<div class="row"><div class="lb"><b>{N}</b><small>{''.join(f'<span>{x}</span>' for x in v['rd'](k))}</small></div><div class="md">{svg(ds,n,red=False)}</div><div class="st">'+''.join(f'<div class="q"><span>{i}</span>{svg(ds,i)}</div>' for i in C[k][v['ix']])+'</div><div class="bs">'+f'<div class="bx">{svg(ds,n,light=True,grid=True)}</div>'*(2 if len(C[k][v['ix']])<4 else 1)+f'<div class="bx">{svg([],0,grid=True)}</div>'*(9-len(C[k][v['ix']])-(2 if len(C[k][v['ix']])<4 else 1))+'</div></div>'
    P=[];body=''
    for i,t in enumerate(v['T']):
        new=i in v['pg']
        if new:body+=('</section>' if body else '')+'<section class="pg">'+HD.format(v['own']+'の書き順')+('<p class="ld">赤い画の順に気をつけて書きましょう。小さい数字は、何画目かを表します。うすい字は、なぞります。'+ZH('请注意红色笔画的顺序。小数字表示第几笔。浅色的字请描写。')+'</p>')
        body+=f'<div class="ty"><h2>{i+1}　{t[0]}</h2><p>{t[1]}{ZH(t[2])}</p>{cmp2(t[3]) if t[3] else ""}</div>'+''.join(row(k) for k in t[4])
    body+='</section>'
    # 確かめテスト：赤い画は、日本では何画目か。型ごとに2字ずつ。大陸の順では番号がちがう画だけを使う
    Q=v['Q']
    for k,n in Q:assert k in got and n in C[k][v['ix']],(k,n)
    def test(ans):
        h='<section class="pg">'+HD.format('確かめテスト'+('（答え）' if ans else ''))+'<p class="ld">赤い画は、'+v['own']+'の書き順では何画目ですか。数字を書きましょう。'+ZH('按照日本的笔顺，红色的笔画是第几笔？请写数字。')+'</p><div class="tg">'
        for i,(k,n) in enumerate(Q):
            g='<svg viewBox="0 0 1000 1000">'+''.join(''.join(f'<path d="{d}" fill="{"#c0392b" if j==n-1 else "#999"}"/>' for d in x) for j,x in enumerate(DS(k)))+'</svg>'
            h+=f'<div class="tq"><b>{i+1}</b>{g}<span class="an">{f"<em>{n}</em>" if ans else ""}</span>画目</div>'
        return h+'</div></section>'
    body+=test(False)+test(True)
    top=f'{"日本と、大陸・台湾で" if v["own"]=="大陸・台湾" else f"日本と{v['oth']}で" if v["own"]=="日本" and v["g"]!="a" else v["own"]+"だけ"}書き順がちがう常用漢字{N}字。型ごとに分かれているので、必要なページだけ印刷できます。最後のページはテストの答えです。'
    h=page(v['pdf'],top,body,OTH)
    (R/f'{name}.html').write_text(h,encoding='utf-8');print(name,N,'字',[(t[0],len(t[4])) for t in v['T']],'除いた字',sk or 'なし')
if __name__=='__main__':
    for n,v in V.items():build(n,v)
    F={n:v['pdf'] for n,v in V.items()};F['mittsu-jun']=build3();annai()
    if len(sys.argv)>1:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b=p.chromium.launch();g=b.new_page()
            for n,f in F.items():g.goto((R/f'{n}.html').as_uri());g.pdf(path=f'{sys.argv[1]}/{f}.pdf',prefer_css_page_size=True,print_background=True);m=len(re.findall(rb'/Type\s*/Page\b',Path(f'{sys.argv[1]}/{f}.pdf').read_bytes()));assert m==next(a[3] for a in AN if a[0]==n),('案内ページのページ数を直す',n,m)
