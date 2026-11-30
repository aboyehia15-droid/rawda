"""Precomputes, for every ayah, what a correct Hafs recitation sounds like in the Quran phonetic script
(quran-transcript 0.6.4 + the HisnLabs Tajweed v2 rule engine's `expected`), so the browser can judge a recitation
without Python. Per ayah:
  p  the ayah read in one breath (stop at its end)        b  where each word starts in p
  u  the units a teacher listens for: [s, e, kind, golden, allowed, rule, char]
  S  each word (but the last) as read when the reciter stops on it         [script, units]
  B  each word (but the first) as read when the reciter starts again from it
  O  each word read alone (start and stop on it)
  L  the last word read joined to the next ayah (wasl)    F  the first word read joined to the previous ayah
Run: PYTHONPATH=<quran-transcript v0.6.4>/src python3 tools/tajweed_refs.py  (uses tools/hisn_imam.py)"""
import json,sys,os
sys.path.insert(0,os.path.dirname(__file__))
import hisn_imam as imam
from quran_transcript import Aya
OUT=os.path.join(os.path.dirname(__file__),'..','tajweed','ref')

def part(r):
    st=[];prev=0
    for k,(s,e) in enumerate(r.spans):
        x=0 if k==0 else max(prev,s if e>s else prev);st.append(x);prev=x
    return st
def U(r,lo,hi):
    return [[u.s-lo,u.e-lo,u.kind,u.golden,''.join(map(str,sorted(u.allowed))),u.rule,u.char] for u in r.units if lo<=u.s<hi]
def word(r,k):
    st=part(r);lo=st[k];hi=st[k+1] if k+1<len(st) else len(r.phonemes)
    return [r.phonemes[lo:hi],U(r,lo,hi)]

def ayah_words(s,a): return Aya(s,a).get().uthmani.split(' ')
if __name__=='__main__':
 for s in (range(int(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 115) if len(sys.argv)>1 else range(1,115)):
     n_ay=Aya(s,1).get().num_ayat_in_sura if hasattr(Aya(s,1).get(),'num_ayat_in_sura') else None
     out=[];a=1
     while True:
         try: w=ayah_words(s,a)
         except Exception: break
         if not w or (n_ay and a>n_ay): break
         r=imam.expected(w);n=len(w)
         o={'p':r.phonemes,'b':part(r),'u':U(r,0,len(r.phonemes)),
            'S':[word(imam.expected(w[max(0,k-1):k+1]),min(k,1)) for k in range(n-1)],
            'B':[None]+[word(imam.expected(w[k:k+2]),0) for k in range(1,n)],
            'O':[word(imam.expected([w[k]]),0) for k in range(n)]}
         try: nx=ayah_words(s,a+1)
         except Exception: nx=None
         if nx: o['L']=word(imam.expected(w[-2:]+[nx[0]]),min(1,n-1))
         if a>1: o['F']=word(imam.expected([prev_last]+w[:2]),1)
         prev_last=w[-1];out.append(o);a+=1
         if n_ay and a>n_ay: break
     json.dump(out,open(os.path.join(OUT,f'{s}.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
     print(s,len(out),flush=True)
