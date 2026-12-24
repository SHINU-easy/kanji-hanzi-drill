import json,re,os,collections,math
from cls import Z,cost,load,D
A={}
for f in ['animCJK/graphicsZhHans.txt']:
    for l in open(f):
        if l.strip():
            d=json.loads(l);A[d['character']]={'strokes':d['strokes'],'medians':d['medians']}
O={k:Z[k]['order'] for k in Z}
def h(k):
    c=load(k);return c and {'strokes':c['strokes'],'medians':c['medians']}
ids={}
for l in open('cjkvi-ids/ids.txt',encoding='utf-8'):
    if l[0] in '#;':continue
    f=l.rstrip('\n').split('\t')
    if len(f)<3:continue
    v=f[2:];g=[x for x in v if re.search(r'\[[^\]]*G',x)] or v
    ids[f[1]]=re.sub(r'\[.*','',g[0])
OPS={c:2 for c in '⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻'};OPS.update({'⿲':3,'⿳':3})
def parse(s,i=0):
    c=s[i]
    if c in OPS:
        a=[];i+=1
        for _ in range(OPS[c]):x,i=parse(s,i);a.append(x)
        return (c,a),i
    return c,i+1
def st(t):return t if isinstance(t,str) else t[0]+''.join(st(x) for x in t[1])
def top(k):
    s=ids.get(k)
    if not s or s==k:return None
    try:t,_=parse(s)
    except IndexError:return None
    if isinstance(t,str):return None
    op,a=t
    if op=='⿲':return '⿰',st(a[0]),'⿰'+st(a[1])+st(a[2])
    if op=='⿳':return '⿱',st(a[0]),'⿱'+st(a[1])+st(a[2])
    return op,st(a[0]),st(a[1])
