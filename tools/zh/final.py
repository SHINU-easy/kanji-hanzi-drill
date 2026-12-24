import json,numpy as np
from manual import *
from scipy.optimize import linear_sum_assignment as lsa
man=json.load(open('manual.json'));comp=json.load(open('composed.json'))
F={};SR={}
for k in O:
    F[k]=SRC[k];SR[k]='c' if k in man or k in comp else ('a' if k in A else 'h')
bad=[]
for k,c in F.items():
    o=O[k];assert len(c['strokes'])==len(o)==len(c['medians']),k
    Q=[cost(m) for m in c['medians']];N=len(o);M=np.array([[min(Q[j][o[i]],3) for j in range(N)] for i in range(N)])
    lam=np.array([[.02*abs(i-j) for j in range(N)] for i in range(N)]);r,q=lsa(M+lam)
    d=M.trace()-M[r,q].sum()
    if d>.5 or (M.diagonal()>.9).any():bad.append((k,SR[k],o,[(i+1) for i in range(N) if M[i,i]>.6],round(float(d),1)))
import collections
print(collections.Counter(SR.values()));print(len(bad),bad)
json.dump({k:[SR[k],F[k]] for k in F},open('final.json','w'),ensure_ascii=False)
from sheet import render,cell
render([cell((x[0],F[x[0]]),None,x[0]+x[1]+' '+x[2]) for x in bad if x[4]>=.5 or x[1]!='a'],'/tmp/fb.png',12,165)
