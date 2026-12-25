"""「3つの書き方」（日本・大陸・台湾の見比べ）の試験。python3 tests/test_cmp.py"""
import pathlib
from playwright.sync_api import sync_playwright
U=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();cx=b.new_context(viewport={'width':1100,'height':1100});pg=cx.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
    W=lambda k:pg.wait_for_function(f"typeof cC!=='undefined'&&cC&&cC.k==='{k}'&&document.querySelector('.cst td')")
    pg.goto(U+'?c=cmp&k=必');W('必');assert pg.locator('.cst button').count()==15 and pg.locator('.cst .df').count()==9;assert pg.inner_text('#cSum').count('書く順がちがいます')==3
    # 全部の字：3つとも読めて、印の番号が画数の中にあり、組と順が合う
    r=pg.evaluate("""async()=>{const bad=[];for(const k in CMP){const v=CMP[k];for(const [i,m] of [[0,'hans'],[1,'hant']])for(const c of v[i]){if(!cIn(m,c)){bad.push(k+m+c);continue}const o=await hGet(c,m);const d=v[2+i];if(c===[...v[i]][0]&&Array.isArray(d)&&(o.s.length!==byK[k].s.length||d.some(x=>x>o.s.length)||c!==k))bad.push(k+c)}
      const p=v[2],q=v[3],g=[p,q].includes(1)?'f':[p,q].includes(3)?'h':[p,q].includes(2)?'e':p===0&&q===0?'g':p===0?'c':q===0?'b':'ad';if(!g.includes(v[4]))bad.push(k+v[4])}return[Object.keys(CMP).length,bad]}""");print(r);assert r[0]==2136 and not r[1]
    # 知られている例：田・王・右は日本だけ、母は大陸だけ、里は台湾だけ、必は3つともちがう、学は文字がちがう、上は同じ
    assert pg.evaluate("['田','王','右','母','里','必','学','上'].map(k=>CMP[k][4]).join('')")=='aaabcdfg'
    # さがす
    for q,k in (('学','学'),('發','発'),('髮','髪'),('暦','暦'),('你','你'),('灣','湾')):pg.fill('#cFind',q);W(k)
    pg.fill('#cFind','你');W('你');assert '常用漢字にない' in pg.inner_text('#cSum') and pg.locator('#cp0').is_hidden()
    pg.fill('#cFind','后');W('后');pg.click('[data-ch="後"]');W('後');pg.fill('#cFind','畑');W('畑');assert '比べられません' in pg.inner_text('#cSum')
    pg.fill('#cFind','㋿');pg.wait_for_timeout(100)
    # 別の字にかえる、組をえらぶ、1画ずつ・もどる・枠を押す
    pg.fill('#cFind','当');W('当');pg.click('[data-cx="噹"]');pg.wait_for_function("cC.t==='噹'")
    pg.click('[data-cg="a"]');pg.click('[data-ck="田"]');W('田');pg.click('#cReset');assert pg.inner_text('#cn0')=='0 / 5'
    for n in (1,2,3):pg.click('#cStep');pg.wait_for_function("!cPlay");assert pg.inner_text('#cn1')==f'{n} / 5'
    pg.click('#cBack');assert pg.inner_text('#cn2')=='2 / 5';pg.click('[data-cj="4"] >> nth=0');assert pg.inner_text('#cn0')=='4 / 5'
    pg.click('#cPlayB');pg.wait_for_timeout(300);assert 'とめる' in pg.inner_text('#cPlayB');pg.click('#cPlayB');assert 'さいせい' in pg.inner_text('#cPlayB')
    # プリント
    pg.click('#cmp .pr summary');pg.fill('#cPr','必右成')
    with cx.expect_page() as w:pg.click('#cPrB')
    w.value.wait_for_selector('.c3');assert w.value.locator('.c3').count()==3;w.value.pdf(path='/tmp/cmp_print.pdf',prefer_css_page_size=True,print_background=True);w.value.close()
    # 行き来
    pg.fill('#cFind','漢');W('漢');pg.click('#cp1');pg.wait_for_function("course==='hans'&&cur.k==='汉'");pg.wait_for_selector('[data-hc]');pg.click('[data-hc]');W('漢')
    pg.click('#cp2');pg.wait_for_function("course==='hant'&&cur.k==='漢'");pg.wait_for_selector('[data-hc]');pg.click('[data-hc]');W('漢');pg.click('#cp0');pg.wait_for_function("course==='hitsujun'&&cur.k==='漢'");pg.click('[data-yc]');W('漢')
    for c in ('zero','cmp','bushu','cmp','kanken','cmp','hans','cmp','hitsujun'):pg.click(f'[data-c="{c}"]');pg.wait_for_timeout(300)
    assert not pg.evaluate("!!cur.zh")
    # 言語：日本語が残らない
    for l in ('en','zh-Hans','zh-Hant','ne','my','bn','ru','pt','tl','vi','es'):
        pg.goto(U+f'?lang={l}&c=cmp&k=必');W('必');pg.wait_for_timeout(300)
        t=pg.evaluate("[...document.querySelectorAll('#cmp .cl,#cmp .controls button,#cSum,#cmp .gtabs button span,#cmp .note:not(.keepja),#cmp h2,#cmp summary,.cgo')].map(x=>x.textContent).join(' ')+cFindP()".replace("cFindP()","$('cFind').placeholder"))
        assert not any('ぁ'<=c<='ヶ' for c in t),(l,t)
        m=b.new_page(viewport={'width':375,'height':800});m.goto(U+f'?lang={l}&c=cmp&k=感');m.wait_for_selector('.cst td');m.wait_for_timeout(200);assert m.evaluate("document.documentElement.scrollWidth")<=375,l;m.screenshot(path=f'/tmp/cm_{l}.png');m.close()
    assert not er,er;print('ぜんぶ合格')
