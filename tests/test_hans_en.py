"""簡体字・繁体字のコースの語の意味（英語・各言語）の試験。python3 tests/test_hans_en.py"""
import pathlib
from playwright.sync_api import sync_playwright
U=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
    def t(q):pg.goto(U+q);pg.wait_for_selector('.hws');pg.wait_for_timeout(300);return pg.inner_text('.hws')
    x=t('?c=hans&k=学');assert 'to ' not in x and '学' in x,x
    e=t('?lang=en&c=hans&k=学');assert 'school' in e.lower() or 'student' in e.lower() or 'to ' in e,e;print(e)
    v=t('?lang=vi&c=hans&k=学');assert v!=e;print(v)
    print(t('?lang=ne&c=hant&k=學'));assert t('?lang=zh-Hans&c=hans&k=学')==x
    pg.select_option('#langSel','es');pg.wait_for_timeout(900);assert pg.inner_text('.hws')!=x;pg.select_option('#langSel','ja');pg.wait_for_timeout(500);assert pg.inner_text('.hws')==x
    pg.goto(U+'?lang=my&c=hans&k=权');pg.wait_for_selector('.hws');pg.wait_for_timeout(300);print(pg.inner_text('.hws'))
    pg.goto(U+'?lang=en&c=hant&k=權');pg.wait_for_selector('.hws');pg.click('#hans .pr summary')
    with pg.context.expect_page() as w:pg.click('#hPrB')
    w.value.wait_for_selector('.zw');print(w.value.inner_text('.zw'))
    x=t('?lang=vi&c=hans&k=苹');assert 'táo' in x and 'apple' not in x,x;print(x)
    x=t('?lang=ne&c=hant&k=蘋');assert 'स्याउ' in x,x
    assert not er,er
print('ぜんぶ合格')
