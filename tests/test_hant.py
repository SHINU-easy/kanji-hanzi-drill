"""「繁体字の筆順」（台湾の標準）の動作確認。実行：python3 tests/test_hant.py"""
import pathlib
from playwright.sync_api import sync_playwright
U=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();cx=b.new_context(viewport={'width':1100,'height':1050});pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append(str(e)))
    W=lambda k:pg.wait_for_function(f"cur&&cur.k==='{k}'")
    pg.goto(U+'?c=hant&k=成');W('成');pg.wait_for_timeout(1500);pg.screenshot(path='/tmp/t1.png')
    # 全字：読み込み、画数、正しい線は合格・逆向きは不合格
    r=pg.evaluate("""async()=>{const bad=[],rev=[],no=[];for(const x of TWI){const o=await hGet(x[0],'hant');if(o.s.length!==x[3])bad.push(x[0]+'画');if(!x[2])no.push(x[0]);
      o.s.forEach((s,i)=>{const w=judge(s.m,s,s.len);if(w)bad.push(x[0]+(i+1)+w);if(!judge([...s.m].reverse(),s,s.len))rev.push(x[0]+(i+1))})}return[TWI.length,bad.length,bad.slice(0,40),rev.length,rev.slice(0,20),no]}""")
    print(r);assert r[0]==4809 and r[1]==0 and r[3]==0
    # さがす：繁体字・簡体字・日本の字・拼音・注音、簡体字1字に繁体字2字
    for q,k in (('學','學'),('书','書'),('広','廣'),('发','發'),('桜','櫻')):pg.fill('#hFind',q);W(k)
    pg.fill('#hFind','发');assert '髮' in pg.inner_text('#hHits')
    pg.fill('#hFind','后');W('后');assert '後' in pg.inner_text('#hHits')
    for q,k in (('xue','學'),('ㄒㄩㄝˊ','學'),('lü','綠')):pg.fill('#hFind',q);assert k in pg.inner_text('#hHits'),q
    pg.fill('#hFind','们');W('們')
    n=[]
    for t in 'abcdefg':pg.click(f'[data-hl="{t}"]');n.append(int(pg.inner_text('#hCount').split('字')[0]))
    print(n,sum(n));assert sum(n)==4809
    pg.click('#hCnB');m=[]
    for t in 'abcdefg':pg.click(f'[data-hl="{t}"]');m.append(int(pg.inner_text('#hCount').split('字')[0]))
    print('大陸とちがう字',m,sum(m));pg.click('#hCnB')
    # 行き来：台湾の順 → 大陸の順 → 台湾の順、繁体字 → 簡体字 → 繁体字
    pg.fill('#hFind','必');W('必');a=pg.evaluate("cur.s.map(s=>s.m[0]).join()")
    pg.click('[data-hm="hans"]');pg.wait_for_function("course==='hans'&&cur.k==='必'&&$('hCard')");pg.wait_for_selector('[data-hm="hant"]')
    assert a!=pg.evaluate("cur.s.map(s=>s.m[0]).join()");pg.click('[data-hm="hant"]');pg.wait_for_function("course==='hant'&&cur.k==='必'")
    pg.wait_for_selector('#hFind');pg.fill('#hFind','漢');W('漢');pg.click('[data-ho="汉"]');W('汉');pg.click('[data-ho="漢"]');W('漢')
    # 見ないで書く
    pg.click('#hTestB');assert pg.inner_text('#cur')=='？' and '漢' not in pg.inner_text('#hCard') and '汉' not in pg.inner_text('#hCard');pg.click('#demo');assert pg.inner_text('#cur')=='漢'
    # プリント
    pg.click('#hans .pr summary');pg.fill('#hPr','学習成')
    with cx.expect_page() as w:pg.click('#hPrB')
    w.value.wait_for_selector('footer');assert w.value.locator('section.item').count()==3;w.value.pdf(path='/tmp/t_print.pdf',prefer_css_page_size=True);w.value.close()
    for c in ('hant','kanken','hans','hant','zero','hant','chinese','hans','hant','hitsujun'):pg.click(f'[data-c="{c}"]');pg.wait_for_timeout(250)
    assert not pg.evaluate("!!cur.zh")
    m=b.new_page(viewport={'width':375,'height':740});m.on('pageerror',lambda e:er.append(str(e)));m.goto(U+'?c=hant&k=學');m.wait_for_function("cur&&cur.k==='學'");m.wait_for_timeout(1500)
    assert m.evaluate("document.documentElement.scrollWidth")<=375;m.screenshot(path='/tmp/t2.png')
    assert not er,er;print('OK');b.close()
