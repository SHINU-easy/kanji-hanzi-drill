import json,os,math,collections
Z=json.load(open('/home/claude/nicchu-kanji-zukan/data/zukan.json'))['chars'];D='x_hanzi-writer-data-2.0.1/package/'
def load(k):return json.load(open(D+k+'.json')) if os.path.exists(D+k+'.json') else None
def feat(m):
    # なめらかにした向きの列（yは上向き）→ 主な向きと折れの大きさ
    P=[];tot=0
    for a,b in zip(m,m[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]);tot+=d;n=max(1,int(d//10))
        P+= [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    P.append(tuple(m[-1]));return P,tot
def cost(m):
    """1横提 2竖 3撇 4点捺 5折 それぞれの「らしくなさ」0..1"""
    P,t=feat(m);a,b=P[0],P[-1];n=len(P)
    # 端の鉤・入りを除く
    dx,dy=b[0]-a[0],b[1]-a[1];ch=math.hypot(dx,dy) or 1;ang=math.degrees(math.atan2(dy,dx))
    core=P[int(n*.08):max(int(n*.92),2)] or P
    ca,cb=core[0],core[-1];an2=math.degrees(math.atan2(cb[1]-ca[1],cb[0]-ca[0]))
    dev=max(abs((p[0]-a[0])*dy-(p[1]-a[1])*dx)/ch for p in P)/max(t,1)
    st=ch/max(t,1)
    def df(x,y):return abs((x-y+180)%360-180)
    c={}
    c['1']=max(0,min(df(an2,8),df(an2,40))-25)/60+max(0,.93-st)*4
    c['2']=max(0,df(an2,-90)-15)/40+max(0,.8-st)*3
    c['3']=max(0,df(an2,-125)-35)/40+max(0,.85-st)*3
    c['4']=max(0,df(an2,-45)-38)/40+max(0,.8-st)*3
    c['5']=max(0,(st-.9))*8
    # 竖钩：前の7割がまっすぐ下なら竖
    h=P[int(n*.05):max(int(n*.72),2)];ha=math.degrees(math.atan2(h[-1][1]-h[0][1],h[-1][0]-h[0][0]))
    hl=math.hypot(h[-1][1]-h[0][1],h[-1][0]-h[0][0])/max(1,(n*.67)*t/n)
    if hl>.93:c['2']=min(c['2'],max(0,df(ha,-88)-14)/40+.05)
    # 短い点は、下向きならどちらに傾いても点
    if t<330 and dy<0:c['4']=min(c['4'],max(0,df(ang,-80)-60)/40+.05+max(0,t-230)/400)
    return c
if __name__=='__main__':
    import numpy as np
    from scipy.optimize import linear_sum_assignment as lsa
    conf=collections.Counter();out=[];per=[]
    for k in Z:
        c=load(k);o=Z[k]['order']
        if not c or len(c['strokes'])!=len(o):continue
        Q=[cost(m) for m in c['medians']];N=len(o)
        M=np.array([[min(Q[j][o[i]],3) for j in range(N)] for i in range(N)])
        idc=M.trace();lam=np.array([[.02*abs(i-j) for j in range(N)] for i in range(N)])
        r,q=lsa(M+lam)
        best=M[r,q].sum()
        miss=[(i+1,o[i],min(Q[i],key=Q[i].get),round(float(M[i,i]),2)) for i in range(N) if M[i,i]>.4]
        for x in miss:conf[x[1]+x[2]]+=1
        if idc-best>.5 and list(q)!=list(range(N)):per.append((k,o,[int(x)+1 for x in q],round(float(idc-best),2),round(float(best),2)))
        elif miss:out.append((k,o,miss))
    print(conf.most_common(20));print('並べ替えの疑い',len(per))
    for x in per:print(*x)
    print('種類だけ合わない',len(out));print([ (x[0],[y[:3] for y in x[2]]) for x in out][:120])
    json.dump([per,out],open('sus.json','w'),ensure_ascii=False)
