import sys,json,re
from cls import load,Z
from playwright.sync_api import sync_playwright
def cell(k,perm=None,cap=''):
    c=load(k) if isinstance(k,str) else k[1];n=len(c['strokes']);perm=perm or list(range(1,n+1))
    h=f'<div class=c><svg viewBox="0 -900 1024 1024">'+''.join(f'<path transform="scale(1,-1)" d="{s}" fill="hsl({i*137%360} 60% 72%)"/>' for i,s in enumerate(c['strokes']))
    for t,j in enumerate(perm):
        m=c['medians'][j-1];x,y=m[0];x2,y2=m[min(1,len(m)-1)]
        x=(x*2+x2)/3;y=(y*2+y2)/3
        h+=f'<text x="{x}" y="{-y+18}" font-size=62 font-weight=700 text-anchor=middle stroke="#fff" stroke-width=10 paint-order=stroke>{t+1}</text>'
    return h+f'</svg><br>{cap}</div>'
def render(cells,out,cols=12,w=190):
    html='<style>body{margin:4px;font:12px sans-serif;width:%dpx}.c{display:inline-block;width:%dpx;border:1px solid #ccc;text-align:center}svg{width:%dpx}</style>'%(cols*(w+3),w,w-6)+''.join(cells)
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':cols*(w+3)+10,'height':300});g.set_content(html);g.screenshot(path=out,full_page=True);b.close()
