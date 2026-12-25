"""日本の字と、大陸・台湾の字の画を、位置（書き始め・中心・大きさ）で1画ずつ対応づける。build_cmp.py から使う"""
import json,pathlib,re
import numpy as np
from scipy.optimize import linear_sum_assignment as lsa
R=pathlib.Path(__file__).resolve().parents[2];D=json.JSONDecoder()
def const(f,n):
    s=(R/f).read_text(encoding='utf-8');m=re.search(r'(?:const )?\b'+n+r'\s*=\s*',s);return D.raw_decode(s,m.end())[0]
S=(R/'index.html').read_text(encoding='utf-8')
def html(n):return D.raw_decode(S,S.index('const '+n+'=')+len(n)+7)[0]
def nums(d):
    v=[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',d)];return np.array(v).reshape(-1,2)
def jp(o):   # 画ごとに [書き始めxy, 箱]
    a=[]
    for st in o['s']:
        p=np.vstack([nums(q['d']) for q in st['p']]);a.append([*st['n'],*p.min(0),*p.max(0)])
    return norm(np.array(a,float))
def zh(r):
    a=[]
    for d,m in zip(r[0],r[1]):
        p=nums(d);a.append([m[0],m[1],*p.min(0),*p.max(0)])
    return norm(np.array(a,float))
def norm(a):
    lo=a[:,2:4].min(0);hi=a[:,4:6].max(0);k=np.maximum(hi-lo,400);c=(lo+hi)/2
    for i in(0,2,4):a[:,i:i+2]=(a[:,i:i+2]-c)/k
    return a
def cost(a,b):
    d=lambda i:np.hypot(*(a[:,None,i:i+2]-b[None,:,i:i+2]).transpose(2,0,1))
    return .5*d(0)+d(2)+d(4)
def match(a,b):
    """対応 q[i]=bの何画目か（なければ-1）、1画の平均の差、順どおりの対応との差"""
    c=cost(a,b);i,j=lsa(c);q=[-1]*len(a)
    for x,y in zip(i,j):q[x]=int(y)
    same=len(a)==len(b);return q,c[i,j].mean(),(np.trace(c)-c[i,j].sum()) if same else None,c
