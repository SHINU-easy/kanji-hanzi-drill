#!/usr/bin/env python3
"""言語別のQRコード一覧（A4たて1枚）：qr.html を作る。python3 tools/build_qr.py [PDFの保存先]
読むと「漢字ゼロから」がその言語で開く。pip install segno（PDFは playwright も）"""
import json,re,pathlib,sys,segno
R=pathlib.Path(__file__).resolve().parent.parent;s=(R/'index.html').read_text(encoding='utf-8')
U='https://shinu-easy.github.io/kanji-hanzi-drill/'
L=re.findall(r'<option value="([^"]+)">([^<（]+)(?:（([^）]+)）)?</option>',s[s.index('<select id="langSel"'):])[:12]
T=json.loads((R/'data/i18n/src.json').read_text(encoding='utf-8'))['Kanji from zero'];LG=['zh-Hans','zh-Hant','ne','my','bn','ru','pt','tl','vi','es']
N={'ja':'漢字ゼロから','en':'Kanji from zero',**dict(zip(LG,T))}
c=''
for l,n,j in L:
    u=U+f'?lang={l}&c=zero'
    c+=f'<li><a href="{u.replace("&","&amp;")}">{segno.make(u,error="m",micro=False).svg_inline(scale=1,border=4,omitsize=True)}</a><b lang="{l}">{n}</b><span class="j">{j or "やさしい日本語"}</span><span class="t" lang="{l}">{N[l]}</span></li>\n'
h=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>漢字ゼロから 言語別QRコード</title>
<style>
@page{{size:A4 portrait;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;background:#e9edf0;color:#111;font-family:"Hiragino Sans","Yu Gothic","Noto Sans CJK JP","Noto Sans JP","Noto Sans Devanagari","Noto Sans Bengali","Noto Sans Myanmar","Nirmala UI","Myanmar Text",sans-serif}}
[lang=zh-Hans]{{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}[lang=zh-Hant]{{font-family:"PingFang TC","Microsoft JhengHei","Noto Sans CJK TC",sans-serif}}
.pg{{width:210mm;height:296mm;max-width:100%;margin:0 auto;background:#fff;padding:11mm 12mm 8mm;display:flex;flex-direction:column}}
h1{{font-size:25pt;margin:0;line-height:1.25}}p{{margin:1.5mm 0 4mm;font-size:12pt;line-height:1.5}}
ul{{list-style:none;margin:0;padding:0;flex:1;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(4,1fr);gap:3mm}}
li{{border:.3mm solid #667;border-radius:2mm;padding:1mm 1mm 2mm;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center}}
li a{{display:block;width:37mm;height:37mm}}li svg{{width:100%;height:100%;display:block}}
b{{font-size:14pt;line-height:1.45}}.j{{font-size:10.5pt;line-height:1.3}}.t{{font-size:10.5pt;line-height:1.5}}
b[lang=my]{{line-height:1.9;font-size:13pt}}.t[lang=my]{{line-height:1.8}}footer{{font-size:9pt;margin-top:3mm;display:flex;justify-content:space-between;gap:4mm}}
.pr{{text-align:center;padding:10px}}button{{font-size:16px;padding:8px 20px}}
@media print{{body{{background:#fff}}.pr{{display:none}}}}
@media screen and (max-width:800px){{.pg{{height:auto;padding:16px}}ul{{grid-template-columns:repeat(2,1fr);grid-template-rows:none}}li a{{width:130px;height:130px}}footer{{display:block}}}}
</style></head><body><div class="pr"><button onclick="print()">印刷する（A4たて）</button></div>
<div class="pg"><h1>漢字ゼロから</h1><p>スマートフォンや タブレットの カメラで、じぶんの ことばの QRコードを よみます。</p>
<ul>
{c}</ul>
<footer><span>{U}</span><span>© 上野振宇</span></footer></div></body></html>
'''
(R/'qr.html').write_text(h,encoding='utf-8')
if len(sys.argv)>1:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto((R/'qr.html').as_uri());g.pdf(path=sys.argv[1],prefer_css_page_size=True,print_background=True)
