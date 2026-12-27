#!/usr/bin/env python3
"""母語話者から返ってきた「訳の確認_言語名.xlsx」の直し（黄色の列）を、アプリとプリントに入れる。
python3 tools/apply_review.py ファイル.xlsx [ほかのファイル…]            … 調べるだけ。何も書きかえない
python3 tools/apply_review.py ファイル.xlsx … --write [--pdf フォルダー] … 入れて、アプリとプリントを作り直す
どちらも、結果を /tmp/訳の直し_報告.md に書く。（openpyxl。プリントの作り直しは build_junsho.py と同じものが要る）
入れる先：画面の文・漢字の意味＝data/i18n/src.json、中国語の語の意味＝data/i18n/words.json、プリントの説明＝data/i18n/junsho-fix.json
入れないもの（報告だけ）：「?」、{n}・{a} などの記号が変わった直し、渡したあとにアプリの訳が変わった行、二人の直しが食いちがう行、訳の列をじかに書きかえた行"""
import argparse,collections,json,pathlib,re,subprocess,sys
from openpyxl import load_workbook
R=pathlib.Path(__file__).resolve().parent.parent;I=R/'data/i18n'
LG=['zh-Hans','zh-Hant','ne','my','bn','ru','pt','tl','vi','es']
HEAD=dict(zip(['简体中文','繁體中文','नेपाली','မြန်မာဘာသာ','বাংলা','Русский','Português','Filipino','Tiếng Việt','Español'],LG))
JA=dict(zip(LG,['簡体字','繁体字','ネパール語','ミャンマー語','ベンガル語','ロシア語','ポルトガル語','フィリピノ語','ベトナム語','スペイン語']))
OKW={'ok','okay','o','○','〇','✓','✔','良い','よい','正しい','没问题','沒問題','没有问题','沒有問題','对','對'}
T=lambda v:'' if v is None else str(v).replace('\r\n','\n').strip()
MK=lambda t:sorted(re.findall(r'\{\w+\}|</?\w+>',t))
def junsho():
    """プリントの中国語の文（build_junsho.py の簡体字）と、今の訳"""
    sys.path.insert(0,str(R/'tools'));import build_junsho as B
    src=(R/'tools/build_junsho.py').read_text(encoding='utf-8')
    K=[t[2] for X in(B.TA,B.TB2,B.TC2) for t in X]+[x[1] for t in B.TD for x in t[1:4] if x]+re.findall(r"(?:ZH|two)\('([^']+)'\)",src)
    K=list(dict.fromkeys(K));return {'zh-Hans':{k:B.HS(k) for k in K},'zh-Hant':{k:B.HT(k) for k in K}}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('files',nargs='+');ap.add_argument('--write',action='store_true');ap.add_argument('--pdf');ap.add_argument('--report',default='/tmp/訳の直し_報告.md');a=ap.parse_args()
    S=json.loads((I/'src.json').read_text(encoding='utf-8'));W=json.loads((I/'words.json').read_text(encoding='utf-8'));P=None
    found=collections.defaultdict(list);bad=[];cnt=collections.Counter()   # found[(種類,言語,キー)]=[(直し,今の訳,日本語,場所)]
    for f in a.files:
        fn=pathlib.Path(f).name;n0=sum(cnt.values())
        for w in load_workbook(f,data_only=True):
            rows=w.iter_rows(values_only=True);h=[T(x) for x in next(rows,())]
            l=next((HEAD[x] for x in h if x in HEAD),None);fx=next((i for i,x in enumerate(h) if x.startswith('直し')),None)
            if not l or fx is None:
                bad.append(('読めないシート',fn,w.title,'','','見出しの行が変わっています'));continue
            c=h.index(next(x for x in h if x in HEAD));pr='プリント' in w.title;wd=w.title.startswith('3') and not pr
            for r,row in enumerate(rows,2):
                g=lambda i:T(row[i]) if i<len(row) else ''
                ja,key,shown,fix=g(1),g(2),g(c),g(fx)
                if not(ja or key or shown or fix):continue
                at=(fn,f'{w.title} {r}行目')
                if pr:
                    P=P or junsho();cur=P[l];k=next((k for k,v in cur.items() if v==shown),None);now=shown if k else None;kind='プリント'
                    if k is None and not fix:bad.append(('訳の列が書きかわっている',*at,ja,shown,'黄色の列は空です。直しなら、黄色の列に移してください'));continue
                    if k is None and fix in cur.values():cnt['もう入っている']+=1;continue
                elif wd:kind='語';k=key;now=dict(zip(W['lang'],W['w'].get(key,[]))).get(l)
                else:kind='画面';k=key;now=S[key][LG.index(l)] if key in S else None
                if fix.lower() in OKW:cnt['問題なしの印']+=1;continue
                if not fix:
                    if now is not None and T(now)!=shown:bad.append(('訳の列が今の訳とちがう',*at,ja,shown,f'今の訳：{now}（黄色の列は空。じかに書きかえた直しか、渡したあとにアプリが変わったもの）'))
                    else:cnt['記入なし']+=1
                    continue
                if re.fullmatch(r'[?？¿\s]+',fix):bad.append(('？（よくわからない）',*at,ja,shown,'別の方に聞く'));continue
                if now is None:bad.append(('入れる先がない',*at,ja,shown,f'直し：{fix}'));continue
                if T(now)!=shown:
                    if T(now)==fix:cnt['もう入っている']+=1
                    else:bad.append(('渡したあとに訳が変わった',*at,ja,shown,f'今の訳：{now}／直し：{fix}'))
                    continue
                if fix==shown:cnt['今と同じ']+=1;continue
                if MK(fix)!=MK(shown):bad.append(('記号が変わっている',*at,ja,shown,f'直し：{fix}'));continue
                if fix[0] in '?？' or fix[-1] in '?？' and shown[-1:] not in '?？':bad.append(('？つきの直し',*at,ja,shown,f'直し：{fix}'));continue
                if '\n' in fix or len(fix)>max(40,len(shown)*3):bad.append(('説明かもしれない（長い・改行あり）',*at,ja,shown,f'直し：{fix}'));continue
                found[kind,l,k].append((fix,shown,ja,at))
    use=[]
    for (kind,l,k),v in found.items():
        if len({x[0] for x in v})>1:
            for x in v:bad.append(('二人の直しが食いちがう',*x[3],x[2],x[1],f'直し：{x[0]}'))
        else:use.append((kind,l,k,*v[0]))
    # 同じ訳が、ほかの行にもあるとき（そちらは直していない）
    same=[]
    for kind,l,k,fix,old,ja,at in use:
        if kind=='画面':same+=[(JA[l],old,fix,k,o) for o in S if o!=k and S[o][LG.index(l)]==old and ('画面',l,o) not in found]
    # プリントの直しが、簡体字か繁体字の片方だけにあるとき
    pk={l:{u[2]:u for u in use if u[0]=='プリント' and u[1]==l} for l in LG[:2]};one=[(JA[l],u[5],u[4],u[3],JA[m]) for l,m in(LG[:2],LG[1::-1]) for k,u in pk[l].items() if k not in pk[m]]
    e=lambda t:T(t).replace('|','／').replace('\n',' ');tb=lambda h,rs:'\n'.join(['| '+' | '.join(h)+' |','|'+'---|'*len(h)]+['| '+' | '.join(map(e,r))+' |' for r in rs])
    o=['# 訳の直しの報告','',('入れました。' if a.write else '**調べただけで、まだ何も入れていません。**'),'','読んだファイル：'+'、'.join(pathlib.Path(f).name for f in a.files),'',f'- 入れる直し：{len(use)}件',f'- 上野先生の判断が要るもの：{len(bad)}件（入れません）']+[f'- {k}：{v}件' for k,v in cnt.items()]
    if use:o+=['','## 入れる直し','',tb(['言語','場所','日本語','前の訳','直した訳'],[(JA[l],at[1],ja,old,fix) for kind,l,k,fix,old,ja,at in use])]
    if bad:o+=['','## 判断が要るもの','',tb(['理由','ファイル','場所','日本語','渡した訳','メモ'],sorted(bad))]
    if same:o+=['','## 同じ訳を使っている、ほかの行（直していません）','',tb(['言語','前の訳','直した訳','直した行（英語）','ほかの行（英語）'],same)]
    if one:o+=['','## プリント：片方の字体だけの直し（もう片方も見てください）','',tb(['言語','日本語','前の訳','直した訳','直しがないほう'],one)]
    pathlib.Path(a.report).write_text('\n'.join(o)+'\n',encoding='utf-8');print(f'入れる直し {len(use)}件、判断が要るもの {len(bad)}件',dict(cnt),'報告：',a.report)
    if not a.write or not use:return
    F=I/'junsho-fix.json';X=json.loads(F.read_text(encoding='utf-8')) if F.exists() else {'zh-CN':{},'zh-TW':{}}
    for kind,l,k,fix,*_ in use:
        if kind=='画面':S[k][LG.index(l)]=fix
        elif kind=='語':W['w'][k][W['lang'].index(l)]=fix
        else:X[{'zh-Hans':'zh-CN','zh-Hant':'zh-TW'}[l]][k]=fix
    D=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=0),encoding='utf-8')
    KD={u[0] for u in use}
    if '画面' in KD:D(I/'src.json',S)
    if '語' in KD:D(I/'words.json',W)
    if KD&{'画面','語'}:subprocess.run([sys.executable,str(R/'tools/build_i18n.py')],check=True)
    if 'プリント' in KD:
        F.write_text(json.dumps(X,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        subprocess.run([sys.executable,str(R/'tools/build_junsho.py')]+([a.pdf] if a.pdf else []),check=True,stdout=subprocess.DEVNULL)
    print('入れました。git diff --stat と tests/ で確かめてから、コミットします')
if __name__=='__main__':main()
