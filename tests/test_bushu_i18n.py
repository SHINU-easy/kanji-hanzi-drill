"""部首のコースと、多言語の表示の試験。python3 tests/test_bushu_i18n.py"""
import json,pathlib,re
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent.parent;U=(R/'index.html').as_uri()
LG=['zh-Hans','zh-Hant','ne','my','bn','ru','pt','tl','vi','es'];S=json.loads((R/'data/i18n/src.json').read_text(encoding='utf-8'))
ph=lambda t:sorted(re.findall(r'\{[^}]*\}',t))
for k,v in S.items():
    assert len(v)==len(LG) and all(x and x.strip() for x in v),k
    assert all(ph(x)==ph(k) for x in v),('記号がちがう',k,v)
Q='''()=>{let bad=[],n=0;for(let i=0;i<10;i++)for(const t of 'nmf')for(let z=0;z<4;z++){bStart(i,t);while(bq){const b=[...document.querySelectorAll('[data-ba]')],o=b.map(x=>x.dataset.ba),s=b.map(x=>x.textContent);n++;if(o.length!==4||new Set(o).size!==4||new Set(s).size!==4&&t!=='f'||!o.includes(bq.ans))bad.push([i,t,bq.items[bq.n].id,s.join('/')]);b.find(x=>x.dataset.ba===bq.ans).click();$('bGo').click()}}return [n,bad.slice(0,5)]}'''
M='''async()=>{let bad=[],n=0;const w=()=>new Promise(r=>setTimeout(r,0));for(let i=0;i<ZL.length;i++){zStart(i,'m');while(zq){await w();const b=[...document.querySelectorAll('[data-za]')],s=b.map(x=>x.textContent);n++;if(b.length!==4||new Set(s).size!==4)bad.push([i,zq.items[zq.n].k,s.join('/')]);b.find(x=>x.dataset.za===zq.ans).click();$('zGo').click()}}return [n,bad.slice(0,5)]}'''
with sync_playwright() as p:
    b=p.chromium.launch();er=[];pg=b.new_page(viewport={'width':1100,'height':900});pg.on('pageerror',lambda e:er.append(str(e)))
    pg.goto(U+'?c=bushu');pg.wait_for_selector('.bposs')
    r=pg.evaluate(Q);assert not r[1],r;assert len(json.loads(pg.evaluate("localStorage.getItem('hj-bushu')"))['st'])==10
    # どの字の部首の画も、字の画数の中にある
    assert pg.evaluate("DATA.every(c=>BU.C[c.k]&&[...bStk(c.k)].every(i=>i>=0&&i<c.s.length))")
    pg.evaluate("bHome()");pg.wait_for_selector('.bposs')
    pg.fill('#bFind','語');assert 'ごんべん' in pg.inner_text('#bHit');pg.fill('#bFind','冬');assert '字典' not in pg.inner_text('#bHit');pg.fill('#bFind','巡');assert '字典' in pg.inner_text('#bHit')
    pg.goto(U+'?c=bushu&l=3');pg.wait_for_selector('.brad');assert 'へん③' in pg.inner_text('#bushu h2')
    for k in ['bPa','bPt']:
        with pg.context.expect_page() as w:pg.click('#'+k)
        assert '部首' in w.value.inner_text('body')
    # 間違い→復習に入る
    pg.click('#bQn');pg.evaluate("[...document.querySelectorAll('[data-ba]')].find(x=>x.dataset.ba!==bq.ans).click()");assert pg.evaluate("bs.miss.length")==1
    # 言語
    for l in ['en']+LG:
        pg.goto(U+'?lang='+l+'&c=zero');pg.wait_for_selector('.zles');pg.wait_for_timeout(200)
        want='Kanji Stroke Order Practice' if l=='en' else S['Kanji Stroke Order Practice'][LG.index(l)]
        assert pg.inner_text('h1')==want,(l,pg.inner_text('h1'));assert pg.input_value('#langSel')==l
        r=pg.evaluate(M);assert not r[1],(l,r)
        pg.goto(U+'?lang='+l+'&c=bushu');pg.wait_for_selector('.bposs');r=pg.evaluate(Q);assert not r[1],(l,r)
        pg.goto(U+'?lang='+l+'&c=kanken');pg.wait_for_timeout(300);t=pg.evaluate("[...document.querySelectorAll('#dHome button,#dHome .note,header button')].filter(e=>e.checkVisibility()).map(e=>e.innerText).join(' ')")
        assert not re.search('[ぁ-んァ-ン]',t.replace('東発楽','')),(l,t)
        print(l,'ok')
    # 日本語にもどすと、もとの文になる
    pg.select_option('#langSel','ja');pg.wait_for_timeout(200);assert pg.inner_text('h1')=='漢字 筆順れんしゅう';assert '漢検ドリル' in pg.inner_text('header')
    assert not er,er
print('ぜんぶ合格')
