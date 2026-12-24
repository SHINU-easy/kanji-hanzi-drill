"""「漢字ゼロから」と、ほかのコースの動作確認。実行：python3 tests/test_zero.py（playwright が必要）"""
import pathlib
from playwright.sync_api import sync_playwright
U=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();cx=b.new_context(viewport={'width':1100,'height':900});pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append(str(e)))
    pg.goto(U+'?c=zero');pg.wait_for_selector('[data-zl]')
    assert pg.locator('[data-zl]').count()==35
    # 問題づくり：全課・全種類を20回ずつ。選択肢は4つ・重なりなし・正解は1つ
    bad=pg.evaluate("""()=>{const bad=[];for(let r=0;r<20;r++)for(let i=0;i<35;i++)for(const t of ['m','r']){zStart(i,t);
      for(;;){const v=[...document.querySelectorAll('[data-za]')],a=v.map(x=>x.dataset.za),tx=v.map(x=>x.textContent);
        if(a.length!==4||new Set(tx).size!==4||a.filter(x=>x===zq.ans).length!==1)bad.push([i,t,a.join()]);
        v.find(x=>x.dataset.za===zq.ans).click();const last=zq.n+1===zq.items.length;$('zGo').click();if(last)break}}
      return bad}""");assert not bad,bad[:5]
    # 書く：正しい線（onDone）で全課
    pg.evaluate("""()=>{for(let i=0;i<35;i++){zStart(i,'w');for(;;){if($('cur').textContent!=='？'||!hide)throw i;onDone(0);const last=zq.n+1===zq.items.length;$('zGo').click();if(last)break}}}""")
    st=pg.evaluate("Object.values(zs.st).filter(x=>x.m&&x.r&&x.w).length");assert st==35,st
    # まちがい→復習→消える、やめる、お手本は答えを見ると同じ
    pg.evaluate("zStart(9,'w')");pg.click('#demo');assert pg.evaluate("zs.miss.length")==1 and pg.is_visible('.zfb.ng')
    pg.click('#zQuit');pg.click('#zBack');pg.click('#zRev')
    pg.evaluate("zq.items[0].t==='w'?onDone(0):[...document.querySelectorAll('[data-za]')].find(x=>x.dataset.za===zq.ans).click()")
    assert pg.evaluate("zs.miss.length")==0
    pg.reload();pg.wait_for_selector('[data-zl]');assert '★ 105' in pg.inner_text('#zero')   # 記録が残る
    # 全字の表示、部品、基本
    pg.evaluate("ZL.forEach((l,i)=>l.c.forEach((_,j)=>zLesson(i,j)))")
    pg.evaluate("zParts()");pg.evaluate("zGuide()")
    ro=pg.evaluate("ZL.flatMap(l=>l.c.flatMap(c=>c[3].map(w=>romaji(w[1])))).filter(x=>!/^[a-z']+$/.test(x))");assert not ro,ro
    assert pg.evaluate("[romaji('がっこう'),romaji('きって'),romaji('しんゆう'),romaji('いっしゅうかん'),romaji('はっちゃく')].join()")=="gakkou,kitte,shin'yuu,isshuukan,hatchaku"
    # 印刷：全課の2種類
    for i in (0,20,34):
        for k in ('order','test'):
            with cx.expect_page() as w:pg.evaluate(f"zPrint({i},'{k}')")
            w.value.wait_for_selector('footer');assert w.value.locator('svg,.tq').count()>4
            w.value.pdf(path=f'/tmp/zp_{i}_{k}.pdf',prefer_css_page_size=True);w.value.close()
    # アドレス、ほかのコース
    pg.goto(U+'?c=zero&l=12');assert '12' in pg.inner_text('#zero h2')
    for c in ('kanken','chinese'):
        pg.click(f'[data-c="{c}"]');pg.click('#dStart');assert pg.is_visible('#dQ') and not pg.is_visible('#zero');pg.click('#dQuit')
    pg.click('[data-c="hitsujun"]');assert pg.is_visible('#idx') and pg.is_visible('#tabTrace') and pg.is_visible('#yomi')
    pg.goto(U+'?k=鬱');assert pg.inner_text('#cur')=='鬱' and pg.is_visible('#idx')
    # スマホ幅で横にはみ出さない
    m=b.new_page(viewport={'width':375,'height':740});m.on('pageerror',lambda e:er.append(str(e)))
    for n,f in (('home','zHome()'),('les','zLesson(17,2)'),('guide','zGuide()'),('w',"zStart(11,'w')"),('r',"zStart(25,'r')")):
        m.goto(U+'?c=zero');m.evaluate("zs.ro=true");m.evaluate(f);m.wait_for_timeout(400)
        assert m.evaluate("document.documentElement.scrollWidth")<=375,(n,m.evaluate("document.documentElement.scrollWidth"))
        m.screenshot(path=f'/tmp/m_{n}.png')
    assert not er,er;print('OK');b.close()
