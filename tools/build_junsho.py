#!/usr/bin/env python3
"""「日本だけ順がちがう漢字」のプリント：nihon-jun.html を作る。python3 tools/build_junsho.py [PDFの保存先]
data/cmp.js の組 a（大陸と台湾は同じで、日本だけ順がちがう字）を、ちがい方の型に分けて並べる（numpy・scipy、PDFは playwright も要る）"""
import sys
from build_cmp import *
C=const('data/cmp.js','CMP');YO=html('YOMI')
SKIP={'嗣':'「冊」の部分の順が資料によってちがうため、確かめるまで入れない'}
# 型：[題, 日本語, 中国語, 見本の字, 字]
T=[['「王」の形','いちばん上の横のすぐあとに、縦を書きます。','写完最上面的横，马上写竖。','王','王玉主住注柱往全球望皇班珠珍玩狂旺琴呈程栓斑璧弄'],
['「生」「青」の形','横が3本あるとき、1本目の横のすぐあとに、縦を書きます。','有三横的时候，写完第一横，马上写竖。','生','生青星晴清精素表美姓牲醒契'],
['「田」の形','中は、縦を先に、横をあとに書きます。','里面先写竖，后写横。','田','田男思番界留略胃鼻福富副畏畜畔幅翻翼雷累衡'],
['「由」「曲」の形','中の縦を先に書き、そのあとで横を書きます。','先写里面的竖，再写横。','曲','由油宙笛抽袖演曲典曹槽'],
['「集」「推」の「隹」','「隹」は、いちばん上の横のすぐあとに、縦を書きます。','“隹”写完最上面的横，马上写竖。','集','集推唯雄准焦礁稚椎堆催雌濯'],
['「耳」の形','右の縦は、「耳」の最後に書きます。','右边的竖，在“耳”里最后写。','耳','耳取最撮趣'],
['「右」「有」の形','短い「ノ」を先に、横をあとに書きます。（「左」「友」「在」「存」は、日本でも横が先です。）','先写短撇，后写横。（“左”“友”“在”“存”在日本也是先写横。）','右','右有布希'],
['「北」の形','左がわは、横を先に、縦をあとに書きます。','左边先写横，后写竖。','北','北背'],
['「虎」の形','左の長い「ノ」を先に、上の横をあとに書きます。','先写左边的长撇，后写上面的横钩。','虎','虎虞虐'],
['そのほかの字','赤い画の順を、1つずつ確かめましょう。','请逐个确认红色笔画的顺序。','','登澄寒塞座挫所勇脊凹凸']]
A=[k for k in J if C[k][4]=='a'];got=''.join(t[4] for t in T)
assert len(got)==len(set(got)),'重なり';assert set(got)|set(SKIP)==set(A),(set(A)-set(got)-set(SKIP),set(got)-set(A))
# 注意書きの確かめ：左・友・在・存は、日本でも横（1画目）が「ノ」より先
for k in '左友在存':
    b=jp(J[k]);assert b[0][4]-b[0][2]>b[0][5]-b[0][3] and C[k][2] in(0,1,2),k
GR='<path d="M500 0V1000M0 500H1000" stroke="#c9a" stroke-width="6" stroke-dasharray="22 18" fill="none"/>'
js=lambda k:[[p['d'] for p in s['p']] for s in J[k]['s']];zs=lambda k:[[d] for d in ZZ[k][0]]
def svg(ds,n,red=True,light=False,grid=False):
    h='<svg viewBox="0 0 1000 1000">'+(GR if grid else '')
    for i,x in enumerate(ds[:n]):
        f='#c8c8c8' if light else '#c0392b' if red and i==n-1 else '#222';h+=''.join(f'<path d="{d}" fill="{f}"/>' for d in x)
    return h+'</svg>'
def cmp2(k):
    r=lambda l,ds:f'<div class="cr"><b>{l}</b>'+''.join(f'<div class="q{" df" if n in C[k][2] else ""}"><span>{n}</span>{svg(ds,n)}</div>' for n in range(1,len(ds)+1))+'</div>'
    return '<div class="cmp">'+r('日本',js(k))+r('大陸・台湾',zs(k))+'</div>'
def yomi(k):
    a=[y[0] for y in YO.get(k,[]) if not y[2]];return ''.join(f'<span>{x}</span>' for x in a[:2])
N=0
def row(k):
    global N;N+=1;ds=js(k);n=len(ds)
    return f'<div class="row"><div class="lb"><b>{N}</b><small>{yomi(k)}</small></div><div class="md">{svg(ds,n,red=False)}</div><div class="st">'+''.join(f'<div class="q"><span>{i}</span>{svg(ds,i)}</div>' for i in C[k][2])+'</div><div class="bs">'+f'<div class="bx">{svg(ds,n,light=True,grid=True)}</div>'*(2 if len(C[k][2])<4 else 1)+f'<div class="bx">{svg([],0,grid=True)}</div>'*(9-len(C[k][2])-(2 if len(C[k][2])<4 else 1))+'</div></div>'
HD='<header><h1>{}</h1><div class="nm">　　月　　日（　　）　　　組　　　番　氏名<i></i></div></header>'
P=[];body=''
for i,t in enumerate(T):
    new=i in(0,1,2,3,4,5,7,9)
    if new:body+=('</section>' if body else '')+'<section class="pg">'+HD.format('日本の書き順')+('<p class="ld">赤い画の順に気をつけて書きましょう。小さい数字は、何画目かを表します。うすい字は、なぞります。<br><span lang="zh-CN">请注意红色笔画的顺序。小数字表示第几笔。浅色的字请描写。</span></p>')
    body+=f'<div class="ty"><h2>{i+1}　{t[0]}</h2><p>{t[1]}<br><span lang="zh-CN">{t[2]}</span></p>{cmp2(t[3]) if t[3] else ""}</div>'+''.join(row(k) for k in t[4])
body+='</section>'
# 確かめテスト：赤い画は、日本では何画目か。型ごとに2字ずつ。大陸の順では番号がちがう画だけを使う
Q=[('玉',2),('住',5),('青',2),('美',4),('男',3),('曲',3),('推',8),('雄',9),('取',6),('最',10),('右',1),('布',2),('北',1),('背',2),('虎',3),('登',4)]
for k,n in Q:assert k in got and n in C[k][2],(k,n)
def test(ans):
    h='<section class="pg">'+HD.format('確かめテスト'+('（答え）' if ans else ''))+'<p class="ld">赤い画は、日本の書き順では何画目ですか。数字を書きましょう。<br><span lang="zh-CN">按照日本的笔顺，红色的笔画是第几笔？请写数字。</span></p><div class="tg">'
    for i,(k,n) in enumerate(Q):
        g='<svg viewBox="0 0 1000 1000">'+''.join(''.join(f'<path d="{d}" fill="{"#c0392b" if j==n-1 else "#999"}"/>' for d in x) for j,x in enumerate(js(k)))+'</svg>'
        h+=f'<div class="tq"><b>{i+1}</b>{g}<span class="an">{f"<em>{n}</em>" if ans else ""}</span>画目</div>'
    return h+'</div></section>'
body+=test(False)+test(True)
h=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>日本の書き順プリント：日本だけ順がちがう漢字</title>
<style>
@page{{size:A4 portrait;margin:9mm 12mm}}*{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;color:#222;background:#fff;font-family:"Hiragino Sans","Yu Gothic","Noto Sans CJK JP","Noto Sans JP",sans-serif}}[lang=zh-CN]{{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}
.top{{background:#eef5f0;padding:10px 16px;font-size:14px}}.top button{{font-size:16px;padding:8px 18px}}.pg{{break-after:page;max-width:186mm;margin:0 auto}}.pg:last-of-type{{break-after:auto}}
header{{display:flex;align-items:flex-end;border-bottom:2px solid #222;padding-bottom:1mm}}h1{{font-size:18pt;margin:0;white-space:nowrap}}.nm{{margin-left:auto;font-size:11pt;white-space:nowrap}}.nm i{{display:inline-block;width:44mm;border-bottom:1px solid #222;margin-left:1mm}}
.ld{{font-size:11pt;line-height:1.45;margin:1.5mm 0 2mm}}.ty{{break-inside:avoid;break-after:avoid;border:.4mm solid #2f6f4f;border-radius:2mm;padding:1.5mm 3mm;margin:2mm 0}}h2{{font-size:14pt;margin:0;color:#2f6f4f}}.ty p{{font-size:11.5pt;line-height:1.45;margin:.5mm 0 1mm}}
.cmp .cr{{display:flex;align-items:center;gap:1mm;margin-top:.8mm}}.cr b{{width:23mm;font-size:11pt;white-space:nowrap}}svg{{display:block;width:100%;height:auto}}
.q{{width:10.6mm;border:.25mm solid #999;position:relative;background:#fff}}.q span{{position:absolute;left:.6mm;top:0;font-size:7.5pt;line-height:1.2;color:#555}}.q.df{{background:#fbe3e0;border:.5mm solid #c0392b}}
.row{{display:grid;grid-template-columns:16mm 14mm auto 1fr;gap:1.4mm;align-items:center;break-inside:avoid;padding:.6mm 0;border-bottom:.2mm dotted #999}}.lb{{font-size:11pt}}.lb b{{line-height:1.1;display:block}}.lb span{{display:block;font-size:8.5pt;line-height:1.2;white-space:nowrap}}.bs{{display:flex;gap:1.2mm;justify-content:flex-end}}.st .q{{width:14mm;height:14mm}}.st .q svg{{width:11.8mm;margin:1.8mm 0 0 1.8mm}}.st .q span{{font-size:10pt;font-weight:700;color:#c0392b}}.st{{display:flex;flex-wrap:wrap;gap:.7mm}}.bx{{border:.35mm solid #333;width:14mm;height:14mm}}.md{{border:.6mm solid #333;width:14mm}}
.tg{{display:grid;grid-template-columns:repeat(2,1fr);gap:4mm 10mm;margin-top:3mm}}.tq{{display:flex;align-items:center;gap:3mm;font-size:13pt;break-inside:avoid}}.tq>b{{width:8mm;text-align:right}}.tq svg{{width:25mm;border:.3mm solid #666}}.an{{width:20mm;height:15mm;border:.5mm solid #222;display:flex;align-items:center;justify-content:center;font-size:22pt}}.an em{{font-style:normal;color:#c0392b}}
footer{{max-width:186mm;margin:3mm auto 0;font-size:8pt;color:#555;line-height:1.5}}@media print{{.top{{display:none}}}}@media screen{{.pg{{padding:16px 0}}body{{min-width:186mm;padding:0 12px}}}}
</style></head><body><div class="top"><button onclick="print()">印刷する（A4たて）</button>　日本だけ書き順がちがう常用漢字{N}字。型ごとにページが分かれているので、必要なページだけ印刷できます。最後のページはテストの答えです。</div>
{body}
<footer>漢字 筆順れんしゅう（© 上野振宇）https://shinu-easy.github.io/kanji-hanzi-drill/　書き順は1つだけが正しいわけではなく、日本の学校で教える順の例です。大陸：GF 0023-2020。台湾：教育部の標準。大陸・台湾の字形は、Arphic PL KaitiM をもとにしたデータを変更したもの（Arphic Public License、ARPHICPL.TXT）。日本の字形の一部は Klee One（SIL OFL 1.1）をもとにしています。</footer></body></html>
'''
(R/'nihon-jun.html').write_text(h,encoding='utf-8');print(N,'字',[(t[0],len(t[4])) for t in T],'除いた字',SKIP)
if len(sys.argv)>1:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto((R/'nihon-jun.html').as_uri());g.pdf(path=sys.argv[1],prefer_css_page_size=True,print_background=True)
