#!/usr/bin/env python3
"""プリントの案内ページ（purinto.html）のQRコード、A4・1枚。purinto-qr.html を作る。
python3 tools/build_qr_purinto.py [PDFの保存先]（segno、PDFは playwright・opencv・pdftoppm も要る。PDFにしたとき、QRコードを機械で読んで確かめる）
字の見本と字数は purinto.html から取るので、build_junsho.py のあとに実行する"""
import html,io,pathlib,re,subprocess,sys,tempfile
import segno
R=pathlib.Path(__file__).resolve().parent.parent;U='https://shinu-easy.github.io/kanji-hanzi-drill/purinto.html'
def qr(u):
    b=io.BytesIO();segno.make(u,error='m',micro=False).save(b,kind='svg',xmldecl=False,svgns=False,border=4,omitsize=True);return b.getvalue().decode()
LI=[(w.split(),z.split(),p,b,s) for w,z,p,b,s in re.findall(r'<li data-w="([^"]+)" data-z="([^"]+)">.*?<span class="pic">(.*?)</span><span class="tx"><b>(.*?)</b><span>(.*?)</span>',(R/'purinto.html').read_text(encoding='utf-8'))];assert len(LI)==9
G=[('ja','hans','中国語を使う生徒<br>簡体字','日本の書き順を習う'),('ja','hant','中国語を使う生徒<br>繁体字','日本の書き順を習う'),('zh','hans','日本の生徒<br>簡体字','中国大陸の書き順を習う'),('zh','hant','日本の生徒<br>繁体字','台湾の書き順を習う')]
URLS=[U]+[f'{U}?w={w}&z={z}' for w,z,*_ in G];gr=''
for (w,z,a,b),u in zip(G,URLS[1:]):
    r=[x for x in LI if w in x[0] and z in x[1]];assert len(r)==3
    gr+=f'<li><a href="{html.escape(u)}">{qr(u)}</a><div><h2>{a}</h2><p>{b}</p><ul>'+''.join(f'<li>{x[4].replace("　"," ")}</li>' for x in r)+'</ul></div></li>'
pic=''.join(re.findall(r'<svg.*?</svg>',next(x[2] for x in LI if '3つとも' in x[4])))
H=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>書き順のちがいのプリント QRコード</title><style>
@page{{size:A4 portrait;margin:0}}*{{box-sizing:border-box}}body{{margin:0;background:#e9edf0;color:#111;font-family:"Hiragino Sans","Yu Gothic","Noto Sans CJK JP","Noto Sans JP",sans-serif;line-height:1.5}}
.pg{{width:210mm;height:296mm;max-width:100%;margin:0 auto;background:#fff;padding:14mm 15mm 9mm;display:flex;flex-direction:column}}
h1{{font-size:24pt;line-height:1.3;margin:0}}.ld{{font-size:13pt;margin:2mm 0 0}}.top{{display:grid;grid-template-columns:1fr 66mm;gap:8mm;align-items:center}}.top svg{{display:block;width:100%}}.big{{text-align:center;font-size:12pt;font-weight:700;color:#111;text-decoration:none}}
.pic{{display:flex;gap:3mm;margin-top:4mm}}.pic svg{{width:27mm;height:27mm;border:.3mm solid #888}}.cap{{font-size:11pt;margin:1.5mm 0 0}}
h3{{font-size:14pt;margin:10mm 0 3.5mm;border-top:.5mm solid #111;padding-top:3.5mm}}.g{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:6mm 6mm}}.g>li{{border:.3mm solid #667;border-radius:2mm;padding:2mm;display:grid;grid-template-columns:36mm 1fr;gap:1.5mm;align-items:center}}.g svg{{display:block;width:100%}}
h2{{font-size:12pt;line-height:1.35;margin:0}}.g p{{font-size:10.5pt;margin:.5mm 0 1mm}}.g ul{{list-style:none;margin:0;padding:0;font-size:9.5pt;line-height:1.55;white-space:nowrap}}
.nt{{font-size:11pt;margin:9mm 0 0;padding-left:5mm;line-height:1.9}}footer{{margin-top:auto;font-size:9.5pt;display:flex;justify-content:space-between;gap:4mm}}.pr{{text-align:center;padding:10px}}button{{font:inherit;padding:8px 20px}}
@media print{{body{{background:#fff}}.pr{{display:none}}}}@media screen and (max-width:800px){{.pg{{height:auto;padding:16px}}.top,.g{{grid-template-columns:1fr}}.big svg{{max-width:260px;margin:auto}}footer{{display:block;margin-top:16px}}}}
</style></head><body><div class="pr"><button onclick="print()">印刷する（A4たて）</button>　<a href="purinto.html">プリントを選ぶページ</a></div>
<div class="pg"><div class="top"><div><h1>日本・中国大陸・台湾<br>書き順のちがいのプリント</h1><p class="ld">同じ漢字でも、書き順がちがうことがあります。<br>ちがう字だけを集めた、無料のプリントです。<br>A4で9種類あります。</p><div class="pic">{pic}</div><p class="cap">赤い画は、順がちがう画です。</p></div>
<a class="big" href="{U}">{qr(U)}プリントを選ぶ</a></div>
<h3>配る相手が決まっているときは、こちらから</h3><ul class="g">{gr}</ul>
<ul class="nt"><li>どのプリントにも、書き順の見本、なぞり書き、練習の枠、確かめテスト（答えつき）があります。</li><li>型ごとに分かれているので、必要なページだけ印刷できます。</li><li>正しい書き順は、1つだけではありません。ここでは、学校でふつうに教える順を示しています。</li><li>学校の授業や自分の学習には、自由に使えます。商用で使うときは、上野振宇へお知らせください。</li></ul>
<footer><span>{U}</span><span>© 上野振宇</span></footer></div></body></html>
'''
(R/'purinto-qr.html').write_text(H,encoding='utf-8')
if len(sys.argv)>1:
    import cv2
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto((R/'purinto-qr.html').as_uri());g.pdf(path=sys.argv[1],prefer_css_page_size=True,print_background=True)
    assert len(re.findall(rb'/Type\s*/Page\b',pathlib.Path(sys.argv[1]).read_bytes()))==1,'1枚に入っていない'
    d=tempfile.mkdtemp();subprocess.run(['pdftoppm','-r','200','-png',sys.argv[1],d+'/q'],check=True);im=cv2.imread(str(next(pathlib.Path(d).glob('*.png'))));ok,t,*_=cv2.QRCodeDetector().detectAndDecodeMulti(im)
    got=set(t)-{''};print('読めたQRコード',len(got),got==set(URLS));assert got==set(URLS),set(URLS)-got
