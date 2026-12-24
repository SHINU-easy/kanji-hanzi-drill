"""「簡体字の筆順」の動作確認。実行：python3 tests/test_hans.py"""
import pathlib
from playwright.sync_api import sync_playwright
U=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();cx=b.new_context(viewport={'width':1100,'height':1000});pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append(str(e)))
    pg.goto(U+'?c=hans&k=汉');pg.wait_for_selector('#hGrid button');pg.wait_for_function("cur&&cur.k==='汉'")
    pg.wait_for_timeout(1500);pg.screenshot(path='/tmp/h1.png')
    # 全8105字：読み込み、画数＝標準の笔顺の長さ、正しい線（中心線）は合格、逆向きは不合格
    r=pg.evaluate("""async()=>{const bad=[],rev=[];for(const x of ZHI){const o=await hGet(x[0]);if(o.s.length!==x[2].length)bad.push(x[0]+'画');
      o.s.forEach((s,i)=>{const w=judge(s.m,s,s.len);if(w)bad.push(x[0]+(i+1)+w);if(!judge([...s.m].reverse(),s,s.len))rev.push(x[0]+(i+1))})}return[ZHI.length,bad.length,bad.slice(0,30),rev.length,rev.slice(0,20)]}""")
    print(r);assert r[0]==8105 and r[1]==0 and r[3]==0
    # さがす：日本の字・繁体字・拼音
    for q,k in (('書','书'),('發','发'),('髪','发'),('马','马')):
        pg.fill('#hFind',q);pg.wait_for_function(f"cur.k==='{k}'")
    pg.fill('#hFind','lü');assert '绿' in pg.inner_text('#hHits');pg.fill('#hFind','丼');pg.wait_for_timeout(100);assert 'ない字' in pg.inner_text('#hMsg')
    n=[]
    for t in '1 2 3 4 5 6 7 A B C'.split():pg.click(f'[data-hl="{t}"]');n.append(int(pg.inner_text('#hCount').split('字')[0]))
    print(n,sum(n));assert sum(n)==8105
    pg.click('#hDiffB');pg.click('#hDiffB')
    # 見ないで書く：字を隠す→書き終わると出る／お手本で終わる
    pg.fill('#hFind','马');pg.wait_for_function("cur.k==='马'");pg.click('#hTestB')
    assert pg.inner_text('#cur')=='？' and '马' not in pg.inner_text('#hCard')
    bx=pg.locator('#pen').bounding_box()
    for i in range(3):   # 本物のポインターで書く
        m=pg.evaluate(f"cur.s[{i}].m");q=lambda v:(bx['x']+v[0]/1000*bx['width'],bx['y']+v[1]/1000*bx['height'])
        pg.mouse.move(*q(m[0]));pg.mouse.down();[pg.mouse.move(*q(v),steps=4) for v in m[1:]];pg.mouse.up()
    assert 'パーフェクト' in pg.inner_text('#done') and pg.inner_text('#cur')=='马'
    pg.click('#hTestB');pg.click('#demo');assert pg.inner_text('#cur')=='马'
    # プリント
    pg.click('#hans .pr summary');pg.fill('#hPr','東发乐')
    with cx.expect_page() as w:pg.click('#hPrB')
    w.value.wait_for_selector('footer');assert w.value.locator('section.item').count()==3;w.value.pdf(path='/tmp/h_print.pdf',prefer_css_page_size=True);w.value.close()
    # ほかのコースへ移る・日本の筆順へ
    pg.fill('#hFind','汉');pg.wait_for_function("cur.k==='汉'");pg.click('[data-hj="漢"]');assert pg.inner_text('#cur')=='漢' and pg.is_visible('#idx') and pg.is_visible('#yomi')
    for c in ('hans','kanken','hans','zero','hans','chinese','hans','hitsujun'):pg.click(f'[data-c="{c}"]');pg.wait_for_timeout(250)
    assert not pg.evaluate("!!cur.zh")
    m=b.new_page(viewport={'width':375,'height':740});m.on('pageerror',lambda e:er.append(str(e)));m.goto(U+'?c=hans&k=赢');m.wait_for_function("cur&&cur.k==='赢'");m.wait_for_timeout(2500)
    assert m.evaluate("document.documentElement.scrollWidth")<=375;m.screenshot(path='/tmp/h2.png',full_page=True)
    assert not er,er;print('OK');b.close()
