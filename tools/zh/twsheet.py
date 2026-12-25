import json,sys
from tw import *
from playwright.sync_api import sync_playwright
def moesvg(k):
    h=''
    for s in moe(k):
        d=''
        for o in s['outline']:
            t=o['type']
            if t in'ML':d+=f"{t}{o['x']} {o['y']}"
            elif t=='Q':d+=f"Q{o['begin']['x']} {o['begin']['y']} {o['end']['x']} {o['end']['y']}"
            elif t=='C':d+=f"C{o['begin']['x']} {o['begin']['y']} {o['mid']['x']} {o['mid']['y']} {o['end']['x']} {o['end']['y']}"
        h+=f'<path d="{d}Z" fill="#357"/>'
    return f'<svg viewBox="0 0 2048 2048">{h}</svg>'
def gsvg(g,bad=()):return '<svg viewBox="0 -900 1024 1024">'+''.join(f'<path transform="scale(1,-1)" d="{d}" fill="{"#c22" if i+1 in bad else "#222"}"/>' for i,d in enumerate(g['strokes']))+'</svg>'
def sheet(rows,out,cols=9,w=70):
    n=max(len(r[1]) for r in rows)
    h=f'<style>body{{margin:2px;width:{cols*(n*w+8)}px;font:11px "Noto Sans CJK TC"}}.r{{display:inline-block;border:1px solid #bbb;margin:1px}}svg{{width:{w}px;height:{w}px}}</style>'+''.join(f'<div class=r>{"".join(c)}<br>{t}</div>' for t,c in rows)
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':cols*(n*w+8)+10,'height':300});g.set_content(h);g.screenshot(path=out,full_page=True);b.close()
