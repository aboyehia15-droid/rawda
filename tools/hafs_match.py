"""Builds quran-hafs-match.json: for every ayah, the Tanzil simple-clean (Hafs, standard spelling) words
grouped to line up one-to-one with the Uthmani words the program displays. Speech recognizers write standard
spelling, so the recitation check compares what it hears with these, under the Hafs reading."""
import json,re
U=json.load(open('quran-uthmani.json',encoding='utf-8'))['surahs'];S=json.load(open('quran-simple.json',encoding='utf-8'))['surahs']
def N(w,dag=True):
    w=w.replace('ٰ','ا' if dag else '')
    w=re.sub('[ً-ٟۖ-ۭـ]','',w)
    w=re.sub('[ٱأإآ]','ا',w).replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي').replace('ء','')
    return re.sub('[^ء-ي]','',w)
def lev(a,b):
    p=list(range(len(b)+1))
    for i in range(1,len(a)+1):
        c=[i]+[0]*len(b)
        for j in range(1,len(b)+1):c[j]=min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]!=b[j-1]))
        p=c
    return p[-1]
def sim(a,b):return 1-lev(a,b)/max(len(a),len(b),1)
out=[];bad=0;merged=0
for s in range(114):
    sur=[]
    for a in range(len(U[s])):
        u=[w for w in U[s][a].split() if N(w)];v=S[s][a].split()
        n,m=len(u),len(v);INF=9e9
        D=[[INF]*(m+1) for _ in range(n+1)];B=[[None]*(m+1) for _ in range(n+1)];D[0][0]=0
        for i in range(n+1):
            for j in range(m+1):
                d=D[i][j]
                if d>=INF:continue
                for di,dj in ((1,1),(1,2),(1,3),(2,1)):
                    if i+di<=n and j+dj<=m:
                        x=''.join(N(w) for w in u[i:i+di]);y=''.join(N(w) for w in v[j:j+dj])
                        c=d+(1-max(sim(x,y),sim(''.join(N(w,False) for w in u[i:i+di]),y)))+(0.05 if (di,dj)!=(1,1) else 0)
                        if c<D[i+di][j+dj]:D[i+di][j+dj]=c;B[i+di][j+dj]=(di,dj)
        i,j=n,m;g=[]
        while i or j:
            di,dj=B[i][j];g.append((di,' '.join(v[j-dj:j])));i-=di;j-=dj
        g.reverse();row=[]
        for di,t in g:
            if di==1:row.append(t)
            else:row.append(t);row.extend(['']*(di-1))  # two Uthmani words read as one: the second is empty (rare)
            if len(t.split())>1:merged+=1
        if len(row)!=n:bad+=1
        worst=min((sim(N(x),N(y)) for x,y in zip(u,row) if y),default=1)
        if worst<.5:print('check',s+1,a+1,[(x,y) for x,y in zip(u,row) if y and sim(N(x),N(y))<.5])
        sur.append(row)
    out.append(sur)
json.dump({"source":"Derived from Tanzil Quran Text (Simple Clean, Hafs) — words grouped to match the Uthmani words; Copyright (C) 2007-2021 Tanzil Project, CC BY 3.0, https://tanzil.net","surahs":out},open('quran-hafs-match.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('ayahs',sum(map(len,out)),'bad',bad,'merged groups',merged)
