"""twcomp.py と twpass3.py の結果のうち、教育部の画の位置・形により近いほうを選ぶ → tw_fin2.json"""
import json
F=json.load(open('tw_fin.json'));P={**json.load(open('tw_p3_0.json')),**json.load(open('tw_p3_1.json'))}
for k,v in P.items():
    old=F[k]
    if len(v[3])*20+v[2]<len(old[3])*20+old[4]:F[k]=['c',v[0],v[1],v[3],v[2]]
json.dump(F,open('tw_fin2.json','w'),ensure_ascii=False)
