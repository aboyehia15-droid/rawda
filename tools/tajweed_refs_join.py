"""Adds two forms to tajweed/ref/*.json (see tajweed_refs.py):
  LS  the last word when the reciter starts on it and joins the next ayah     FE  the first word when the reciter
  ends on it having joined it to the previous ayah"""
import json,sys,os
sys.path.insert(0,os.path.dirname(__file__));sys.path.insert(0,os.path.dirname(__file__))
import hisn_imam as imam
from quran_transcript import Aya
from tajweed_refs import word
D=os.path.join(os.path.dirname(__file__),'..','tajweed','ref')
for s in range(1,115):
    p=os.path.join(D,f'{s}.json');A=json.load(open(p,encoding='utf-8'));W=[Aya(s,a+1).get().uthmani.split(' ') for a in range(len(A))]
    for a,o in enumerate(A):
        if a+1<len(A): o['LS']=word(imam.expected([W[a][-1],W[a+1][0]]),0)
        if a>0: o['FE']=word(imam.expected([W[a-1][-1],W[a][0]]),1)
    json.dump(A,open(p,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(s,end=' ',flush=True)
