import re
R=1000/1024
num=re.compile(r'-?\d+(?:\.\d+)?')
def conv(d):
    o='';it=iter(re.findall(r'[A-Za-z]|-?\d+(?:\.\d+)?',d));pv=False
    for t in it:
        if t.isalpha():o+=t;pv=False
        else:x=round(float(t)*R);y=round((900-float(next(it)))*R);o+=(' ' if pv else '')+f'{x} {y}';pv=True
    return o
def pack(g):return [[conv(d) for d in g['strokes']],[[v for p in m for v in (round(p[0]*R),round((900-p[1])*R))] for m in g['medians']]]
def short(t):
    a=t.split('；')[0];return a if a.count('（')==a.count('）') else t
NOTE_TW='/* 繁体字（台湾の標準の順）の画ごとの字形。Arphic PL KaitiM GB / Big5（Copyright (C) 1999 Arphic Technology Co., Ltd.）をもとにした AnimCJK（FM&SH）と Make Me a Hanzi / hanzi-writer-data のデータを、上野振宇とClaudeが2026-12-25に変更したもの（画の順と向きを台湾の教育部の標準に合わせる、字形の合わない字・ない字845字を部品から組み立てる、座標を変える）。ARPHIC PUBLIC LICENSE（ARPHICPL.TXT）にしたがう。 */\n'
