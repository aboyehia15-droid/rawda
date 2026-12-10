# -*- coding: utf-8 -*-
import json,random,re
from cores import Z
random.seed(7)
AD='٠١٢٣٤٥٦٧٨٩'
ar=lambda n:''.join(AD[int(c)] for c in str(n))
MOT=['bounce','slide','grow','orbit','bounce','slide']
NUMW={1:'وَاحِد',2:'اثْنَان',3:'ثَلَاثَة',4:'أَرْبَعَة',5:'خَمْسَة',6:'سِتَّة',7:'سَبْعَة',8:'ثَمَانِيَة',9:'تِسْعَة',10:'عَشَرَة',11:'أَحَدَ عَشَرَ',12:'اثْنَا عَشَرَ',13:'ثَلَاثَةَ عَشَرَ',14:'أَرْبَعَةَ عَشَرَ',15:'خَمْسَةَ عَشَرَ',16:'سِتَّةَ عَشَرَ',17:'سَبْعَةَ عَشَرَ',18:'ثَمَانِيَةَ عَشَرَ',19:'تِسْعَةَ عَشَرَ',20:'عِشْرُونَ'}
OBJ=['🍎','⭐','🎈','🐟','🌸','🚗','🐥','🍊','⚽','🧸']
def rot(l,k):k%=len(l);return l[k:]+l[:k]
def mcq(q,right,wrongs,k):
    opts=[right]+wrongs[:2];pos=k%len(opts);o=opts[1:];o.insert(pos,right);return {"type":"mcq","q":q,"options":[{"t":t,"e":e} for t,e in o],"answer":pos}
def short(s):return len(re.sub(r'[ً-ْٰ]','',s))<=12
def core_pack(c,others,book):
    t,e,key,mean=c['t'],c['e'],c['key'],c['mean'];good,bad=c['good'],c['bad'];gN=c.get('goodName','تَصَرُّفٌ صَحِيحٌ');bN=c.get('badName','تَصَرُّفٌ خَاطِئٌ')
    had=c.get('hadith');q=c.get('q');when=c.get('when');math=c.get('math')
    keysay=('قَالَ رَسُولُ اللَّهِ ﷺ: '+key) if had else (f'{q} {key}' if q else (f'{when} أَقُولُ: {key}' if when else key))
    # ---- explain
    steps=[dict(title='نَسْتَمِعُ وَنُرَدِّدُ',emoji='👂',say=keysay+'. هَيَّا نُرَدِّدُ مَعًا ثَلَاثَ مَرَّاتٍ.',do='يَقْرَأُ الْمُعَلِّمُ بِبُطْءٍ وَوُضُوحٍ، وَيُرَدِّدُ الْأَطْفَالُ جَمَاعِيًّا ثُمَّ فُرَادَى مَعَ حَرَكَاتِ الْيَدِ.'),
      dict(title='نَفْهَمُ الْمَعْنَى',emoji='💡',say=mean,do='يَعْرِضُ الْمُعَلِّمُ صُورَةَ الصَّفْحَةِ مِنَ الْكِتَابِ وَيَسْأَلُ الْأَطْفَالَ عَمَّا يَرَوْنَهُ فِيهَا.'),
      dict(title='أَمْثِلَةٌ جَمِيلَةٌ' if not math else 'نَبْحَثُ حَوْلَنَا',emoji=good[0][1],say=('هَذِهِ أَمْثِلَةٌ: ' if math else 'مِنَ الْأَعْمَالِ الْجَمِيلَةِ: ')+'، '.join(g[0] for g in good)+'.',do='يَعْرِضُ الْمُعَلِّمُ بِطَاقَاتٍ مُصَوَّرَةً، وَيَخْتَارُ كُلُّ طِفْلٍ بِطَاقَةً وَيَصِفُهَا.'),
      dict(title='صَحٌّ أَمْ خَطَأٌ؟' if not math else 'نُمَيِّزُ وَنُصَنِّفُ',emoji='👍',say=(f'هَلْ {bad[0][0]} {gN}؟ لَا!' if math else f'هَلْ {bad[0][0]} عَمَلٌ جَمِيلٌ؟ لَا، هَذَا خَطَأٌ.'),do=f'يَرْفَعُ الْأَطْفَالُ الْإِبْهَامَ لِلْأَعْلَى عِنْدَ «{gN}» وَلِلْأَسْفَلِ عِنْدَ «{bN}».'),
      dict(title='نُطَبِّقُ',emoji='🎭',say=f'مَنْ يُرِينَا كَيْفَ نُطَبِّقُ مَا تَعَلَّمْنَا؟',do='تَمْثِيلُ مَوْقِفٍ قَصِيرٍ: يُؤَدِّي طِفْلَانِ الْمَوْقِفَ وَيُشَجِّعُهُمَا الزُّمَلَاءُ.' if not math else 'يَبْحَثُ الْأَطْفَالُ فِي الصَّفِّ عَنْ أَمْثِلَةٍ حَقِيقِيَّةٍ وَيُشِيرُونَ إِلَيْهَا.')]
    qs=[f'مَاذَا تَعَلَّمْنَا الْيَوْمَ؟',(q if q else (f'مَتَى نَقُولُ هَذَا الذِّكْرَ؟' if when else f'اذْكُرْ مِثَالًا عَلَى {gN}.')),f'هَلْ {bad[0][0]} صَحِيحٌ؟',f'مَاذَا سَتَفْعَلُ الْيَوْمَ فِي بَيْتِكَ؟' if not math else f'أَيْنَ رَأَيْتَ {t} فِي بَيْتِكَ؟']
    explain=dict(warmup=f'يَجْلِسُ الْأَطْفَالُ فِي حَلْقَةٍ، وَيُخْرِجُ الْمُعَلِّمُ مِنْ صُنْدُوقِ الْمُفَاجَآتِ صُورَةَ {good[0][0]} {good[0][1]} وَيَسْأَلُ: مَنْ يَعْرِفُ مَاذَا سَنَتَعَلَّمُ الْيَوْمَ؟ دَرْسُنَا: {t}.',
      steps=steps,questions=qs,activity=('يُلَوِّنُ الْأَطْفَالُ صَفْحَةَ النَّشَاطِ فِي الْكِتَابِ، ثُمَّ يَصْنَعُونَ بِطَاقَةً صَغِيرَةً كَتَبَ عَلَيْهَا الْمُعَلِّمُ: «'+key+'» لِيُعَلِّقُوهَا فِي الْبَيْتِ.') if not math else f'لُعْبَةُ الْبَحْثِ: يَبْحَثُ الْأَطْفَالُ فِي الصَّفِّ عَنْ «{t}» وَيَضَعُونَ عَلَيْهِ مُلْصَقَ نَجْمَةٍ، ثُمَّ يُلَوِّنُونَ صَفْحَةَ الْكِتَابِ.',
      values=c.get('value',mean)+'. يُثْنِي الْمُعَلِّمُ عَلَى كُلِّ طِفْلٍ يُطَبِّقُ مَا تَعَلَّمَ، وَيُعْطِيهِ نَجْمَةً.',closing=f'نُرَدِّدُ مَعًا: {key}. أَحْسَنْتُمْ يَا أَبْطَالُ!',home=f'تَعَلَّمَ طِفْلُكُمُ الْيَوْمَ «{t}». نَرْجُو مُسَاعَدَتَهُ عَلَى تَطْبِيقِهِ فِي الْبَيْتِ وَتَشْجِيعَهُ.')
    # ---- slides
    S=[dict(type='hero',title=t,emoji=e,text='هَيَّا نَتَعَلَّمُ!',say=f'دَرْسُنَا الْيَوْمَ: {t}.')]
    if q:S.append(dict(type='question',title=q,items=[{"t":key,"e":e},{"t":others[0] if others else 'لَا أَعْرِفُ',"e":'🤔'}],say=f'{q} مَنْ يَعْرِفُ الْإِجَابَةَ؟'))
    S.append(dict(type='word' if short(key) else 'hero',title=key,emoji='' if short(key) else ('📜' if had else ('🤲' if when else e)),text=('قَالَ رَسُولُ اللَّهِ ﷺ' if had else (when or '')),say=keysay))
    S.append(dict(type='hero',title='مَعْنَاهُ' if not math else t,emoji='💡',text=mean,say=mean))
    S.append(dict(type='grid',title=gN if math or c.get('goodName') else 'أَعْمَالٌ جَمِيلَةٌ',items=[{"t":g[0],"e":g[1]} for g in good[:4]],say='، '.join(g[0] for g in good[:4])))
    S.append(dict(type='grid',title=bN if math or c.get('badName') else 'نَبْتَعِدُ عَنْ',items=[{"t":b[0],"e":b[1]} for b in bad[:3]],say='، '.join(b[0] for b in bad[:3])))
    S.append(dict(type='question',title=f'أَيُّهَا {gN}؟' if (math or c.get('goodName')) else 'أَيُّهَا عَمَلٌ جَمِيلٌ؟',items=[{"t":good[1][0],"e":good[1][1]},{"t":bad[1][0],"e":bad[1][1]}],say='اخْتَارُوا الصُّورَةَ الصَّحِيحَةَ.'))
    if c.get('match'):S.append(dict(type='grid',title='نَتَذَكَّرُ',items=[{"t":m[2],"e":m[1]} for m in c['match'][:4]],say='، '.join(m[0]+': '+m[2] for m in c['match'][:4])))
    S.append(dict(type='count',title=f'لِنَعُدَّ {good[0][0]}',emoji=good[0][1],count=len(good)+1,say=f'هَيَّا نَعُدُّ: '+'، '.join(NUMW[i] for i in range(1,len(good)+2))))
    S.append(dict(type='grid',title='كَلِمَاتُ الدَّرْسِ',items=[{"t":w[0],"e":w[1]} for w in c['words'][:4]],say='، '.join(w[0] for w in c['words'][:4])))
    S.append(dict(type='hero',title='أَحْسَنْتُمْ يَا أَبْطَالُ!',emoji='🌟',text=c.get('value',''),say='أَحْسَنْتُمْ! '+c.get('value','')))
    # ---- games
    quiz=[]
    if others:quiz.append(dict(q=(q or ('مَا الذِّكْرُ؟' if when else ('أَيُّ حَدِيثٍ تَعَلَّمْنَا؟' if had else f'مَا {t}؟'))),options=[{"t":key,"e":e},{"t":others[0],"e":'💭'},{"t":others[1] if len(others)>1 else 'لَا أَدْرِي',"e":'💭'}],answer=0))
    for k in range(5-len(quiz)):
        g=good[k%len(good)];b1=bad[k%len(bad)];b2=bad[(k+1)%len(bad)]
        opts=[{"t":g[0],"e":g[1]},{"t":b1[0],"e":b1[1]},{"t":b2[0],"e":b2[1]}];pos=k%3;r=opts.pop(0);opts.insert(pos,r)
        quiz.append(dict(q=(f'أَيُّهَا {gN}؟' if (math or c.get('goodName')) else 'أَيُّهَا الْعَمَلُ الْجَمِيلُ؟'),options=opts,answer=pos))
    for i,x in enumerate(quiz):
        if i==0 and others:  # shuffle answer position
            o=x['options'];r=o.pop(0);p=1;o.insert(p,r);x['answer']=p
    W=c['words'];pairs=[{"t":w[0],"e":w[1]} for w in W[:6]]
    sort=dict(groups=[{"t":gN if (math or c.get('goodName')) else 'يُحِبُّهُ اللَّهُ',"e":'✅'},{"t":bN if (math or c.get('badName')) else 'لَا يُحِبُّهُ اللَّهُ',"e":'❌'}],items=[{"t":g[0],"e":g[1],"g":0} for g in good[:4]]+[{"t":b[0],"e":b[1],"g":1} for b in bad[:4]])
    tf=[dict(s=good[0][0]+(f' {gN}' if math else ' عَمَلٌ جَمِيلٌ'),e=good[0][1],a=True),dict(s=bad[0][0]+(f' {gN}' if math else ' عَمَلٌ جَمِيلٌ'),e=bad[0][1],a=False),dict(s=(q+' '+key) if q else ((when+' أَقُولُ: '+key) if when else key),e=e,a=True),dict(s=good[2][0]+(f' {gN}' if math else ' عَمَلٌ جَمِيلٌ'),e=good[2][1],a=True),dict(s=bad[1][0]+(f' {gN}' if math else ' عَمَلٌ جَمِيلٌ'),e=bad[1][1],a=False)]
    games=dict(quiz=quiz,pairs=pairs,sort=sort,tf=tf)
    # ---- video
    sc=[dict(caption=t,narration=f'مَرْحَبًا يَا أَصْدِقَائِي! أَنَا بُرْعُمٌ، وَالْيَوْمَ نَتَعَلَّمُ: {t}.',emoji=[e,'✨'],motion='grow',bg=c.get('bg','sky'))]
    for i,s in enumerate(c['story']):sc.append(dict(caption=s[0],narration=s[1],emoji=s[2][:3],motion=MOT[i%len(MOT)],bg=s[3] if len(s)>3 else c.get('bg','sky')))
    sc.append(dict(caption=key if len(key)<40 else t,narration=keysay+'. رَدِّدُوا مَعِي.',emoji=[e,'🤲' if not math else '👀'],motion='bounce',bg=c.get('bg','sky')))
    sc.append(dict(caption=c.get('value',mean)[:40],narration=c.get('value',mean)+'. أَحْسَنْتُمْ يَا أَبْطَالُ!',emoji=['⭐','🌟','✨'],motion='rain',bg='night'))
    video=dict(title=f'{t} مَعَ بُرْعُمٍ',scenes=sc[:10])
    # ---- test
    Q=[]
    if others:Q.append(mcq(q or ('اخْتَرِ الذِّكْرَ الصَّحِيحَ' if when else ('اخْتَرِ الْحَدِيثَ الَّذِي تَعَلَّمْنَاهُ' if had else f'اخْتَرِ الصَّحِيحَ')),(key,e),[(others[0],'💭'),(others[1] if len(others)>1 else 'لَا أَدْرِي','💭')],1))
    for k in range(3):
        g=good[(k+1)%len(good)];Q.append(mcq((f'ضَعْ دَائِرَةً حَوْلَ مَا {gN}' if math else 'ضَعْ دَائِرَةً حَوْلَ الْعَمَلِ الْجَمِيلِ'),(g[0],g[1]),[bad[k%len(bad)],bad[(k+1)%len(bad)]],k+2))
    for x in tf[:4]:Q.append({"type":"tf","q":x['s'],"e":x['e'],"answer":x['a']})
    Q.append({"type":"circle","q":(f'ضَعْ دَائِرَةً حَوْلَ مَا {gN}' if math else 'ضَعْ دَائِرَةً حَوْلَ مَا يُحِبُّهُ اللَّهُ'),"items":[{"t":g[0],"e":g[1],"ok":True} for g in good[:3]]+[{"t":b[0],"e":b[1],"ok":False} for b in bad[:3]]})
    if c.get('match'):Q.append({"type":"match","q":"صِلِ الْمَوْقِفَ بِمَا يُنَاسِبُهُ","pairs":[{"a":{"t":m[0],"e":m[1]},"b":{"t":m[2],"e":""}} for m in c['match'][:4]]})
    else:Q.append({"type":"match","q":"صِلِ الْكَلِمَةَ بِصُورَتِهَا","pairs":[{"a":{"t":w[0],"e":""},"b":{"t":"","e":w[1]}} for w in W[:4]]})
    test=dict(title=f'اخْتِبَارُ {t}',questions=Q)
    return dict(explain=explain,slides=S[:13],games=games,video=video,test=test)

def num_pack(N):
    nm=NUMW[N];d=ar(N);tens,ones=10,N-10;o1=OBJ[N%10];o2=OBJ[(N+3)%10]
    explain=dict(warmup=f'يُخْرِجُ الْمُعَلِّمُ عَشْرَ كُرَاتٍ فِي سَلَّةٍ وَ{NUMW[ones]} خَارِجَهَا، وَيَسْأَلُ: كَمْ كُرَةً مَعَنَا؟ لِنَعُدَّ مَعًا!',
      steps=[dict(title='نَعُدُّ',emoji='🖐️',say=f'نَعُدُّ مِنْ وَاحِدٍ إِلَى {nm}.',do=f'يَعُدُّ الْأَطْفَالُ مَعَ الْمُعَلِّمِ عَلَى أَصَابِعِهِمْ وَعَلَى مُكَعَّبَاتٍ حَتَّى {nm}.'),
        dict(title='عَشَرَةٌ وَ'+NUMW[ones],emoji='🔟',say=f'{nm} = عَشَرَةٌ وَ{NUMW[ones]}.',do='يَضَعُ الْمُعَلِّمُ عَشْرَةَ أَشْيَاءَ فِي مَجْمُوعَةٍ وَالْبَاقِيَ فِي مَجْمُوعَةٍ أُخْرَى.'),
        dict(title='شَكْلُ الرَّقْمِ',emoji='✏️',say=f'هَذَا الرَّقْمُ {d}: نَكْتُبُ وَاحِدًا ثُمَّ {NUMW[ones]}.',do='يَرْسُمُ الْأَطْفَالُ الرَّقْمَ فِي الْهَوَاءِ ثُمَّ عَلَى السَّبُّورَةِ ثُمَّ فِي الْكِتَابِ.'),
        dict(title='قَبْلَهُ وَبَعْدَهُ',emoji='↔️',say=f'قَبْلَ {nm} يَأْتِي {NUMW[N-1]}'+(f'، وَبَعْدَهُ {NUMW[N+1]}' if N<20 else '')+'.',do='يَقِفُ الْأَطْفَالُ فِي صَفٍّ يَحْمِلُونَ بِطَاقَاتِ الْأَرْقَامِ وَيُرَتِّبُونَهَا.'),
        dict(title='نُلَوِّنُ وَنَعُدُّ',emoji='🖍️',say=f'لَوِّنُوا {nm} شَيْئًا فِي صَفْحَةِ الْكِتَابِ.',do='يَعُدُّ كُلُّ طِفْلٍ مَا لَوَّنَهُ أَمَامَ زَمِيلِهِ.')],
      questions=[f'كَمْ إِصْبَعًا فِي يَدَيْكَ؟ وَكَمْ نَزِيدُ لِنَصِلَ إِلَى {nm}؟',f'مَا الْعَدَدُ الَّذِي قَبْلَ {nm}؟',f'كَيْفَ نَكْتُبُ {d}؟',f'عُدَّ {nm} خُطْوَةً!'],
      activity=f'لُعْبَةُ الْقَفْزِ: يَقْفِزُ الْأَطْفَالُ {nm} قَفْزَةً وَهُمْ يَعُدُّونَ بِصَوْتٍ عَالٍ.',values='الدِّقَّةُ وَالصَّبْرُ فِي الْعَدِّ، وَالتَّعَاوُنُ مَعَ الزُّمَلَاءِ.',closing=f'نَعُدُّ مَعًا حَتَّى {nm}. أَحْسَنْتُمْ!',home=f'تَعَلَّمَ طِفْلُكُمُ الْعَدَدَ {nm} ({d}). عُدُّوا مَعَهُ أَشْيَاءَ فِي الْبَيْتِ.')
    S=[dict(type='hero',title=f'الْعَدَدُ {nm}',emoji='🔢',text='هَيَّا نَعُدُّ!',say=f'دَرْسُنَا: الْعَدَدُ {nm}.'),dict(type='word',title=d,text=nm,say=f'هَذَا الرَّقْمُ {nm}.'),
       dict(type='count',title='عَشَرَةٌ',emoji=o1,count=10,say='نَعُدُّ: '+'، '.join(NUMW[i] for i in range(1,11))),
       dict(type='count',title=f'وَ{NUMW[ones]}',emoji=o2,count=ones,say=f'وَ{NUMW[ones]}، فَالْمَجْمُوعُ {nm}.'),
       dict(type='grid',title='عَشَرَةٌ + '+NUMW[ones],items=[{"t":ar(10),"e":'🔟'},{"t":'+',"e":'➕'},{"t":ar(ones),"e":o2},{"t":d,"e":'🟰'}],say=f'عَشَرَةٌ وَ{NUMW[ones]} يُسَاوِي {nm}.'),
       dict(type='grid',title='قَبْلَهُ وَبَعْدَهُ',items=[{"t":ar(N-1),"e":'⬅️'},{"t":d,"e":'⭐'}]+([{"t":ar(N+1),"e":'➡️'}] if N<20 else []),say=f'قَبْلَ {nm}: {NUMW[N-1]}.'),
       dict(type='question',title=f'أَيْنَ الرَّقْمُ {nm}؟',items=[{"t":ar(N+1 if N<20 else N-2),"e":''},{"t":d,"e":''},{"t":ar(N-1),"e":''}],say=f'أَيْنَ {nm}؟'),
       dict(type='hero',title='أَحْسَنْتُمْ!',emoji='🌟',text=f'تَعَلَّمْنَا الْعَدَدَ {nm}',say='أَحْسَنْتُمْ يَا أَبْطَالُ!')]
    near=[x for x in [N-2,N-1,N+1,N+2] if 11<=x<=20][:2]
    quiz=[dict(q=f'أَيْنَ الرَّقْمُ {nm}؟',options=[{"t":d,"e":''},{"t":ar(near[0]),"e":''},{"t":ar(near[1]),"e":''}],answer=0),
          dict(q=f'مَا الْعَدَدُ الَّذِي قَبْلَ {d}؟',options=[{"t":ar(N+1 if N<20 else N-3),"e":''},{"t":ar(N-1),"e":''},{"t":ar(N-2),"e":''}],answer=1),
          dict(q=f'عَشَرَةٌ وَ{NUMW[ones]} = ؟',options=[{"t":ar(near[0]),"e":''},{"t":ar(near[1]),"e":''},{"t":d,"e":''}],answer=2),
          dict(q=f'كَيْفَ نَقْرَأُ {d}؟',options=[{"t":nm,"e":''},{"t":NUMW[near[0]],"e":''},{"t":NUMW[near[1]],"e":''}],answer=0),
          dict(q='أَيُّهَا أَكْبَرُ؟',options=[{"t":ar(N-1),"e":''},{"t":d,"e":''},{"t":ar(N-2),"e":''}],answer=1)]
    pairs=[{"t":NUMW[x],"e":ar(x)} for x in range(max(11,N-2),min(20,N+3)+1)][:6]
    while len(pairs)<6:x=11+len(pairs);pairs.append({"t":NUMW[x],"e":ar(x)})
    sort=dict(groups=[{"t":f'أَصْغَرُ مِنْ {nm}',"e":'⬇️'},{"t":f'أَكْبَرُ مِنْ {nm}',"e":'⬆️'}],items=[{"t":ar(x),"e":'🔢',"g":0 if x<N else 1} for x in [1,3,5,8,10,12,14,16,18,20] if x!=N][:8])
    tf=[dict(s=f'هَذَا الرَّقْمُ {nm}: {d}',e='🔢',a=True),dict(s=f'{nm} أَكْبَرُ مِنْ عَشَرَةٍ',e='⬆️',a=True),dict(s=f'{nm} أَصْغَرُ مِنْ خَمْسَةٍ',e='⬇️',a=False),dict(s=f'قَبْلَ {nm} يَأْتِي {NUMW[N-1]}',e='⬅️',a=True),dict(s=f'{nm} = عَشَرَةٌ وَ{NUMW[ones+1] if ones<10 else "خَمْسَة"}',e='➕',a=False)]
    sc=[dict(caption=f'الْعَدَدُ {nm}',narration=f'مَرْحَبًا! أَنَا بُرْعُمٌ، وَالْيَوْمَ نَتَعَرَّفُ عَلَى الْعَدَدِ {nm}.',emoji=['🔢','✨'],motion='grow',bg='sky'),
        dict(caption='عَشْرُ تُفَّاحَاتٍ',narration='فِي السَّلَّةِ عَشْرُ تُفَّاحَاتٍ.',emoji=['🧺','🍎'],motion='bounce',bg='grass'),
        dict(caption=f'وَ{NUMW[ones]} أُخْرَى',narration=f'وَجَاءَتْ {NUMW[ones]} تُفَّاحَاتٍ أُخْرَى.' if ones>2 else f'وَجَاءَ {NUMW[ones]} أُخْرَى.',emoji=['🍎']*min(3,ones),motion='rain',bg='grass'),
        dict(caption=f'الْمَجْمُوعُ {nm}',narration=f'عَشَرَةٌ وَ{NUMW[ones]}: صَارَ الْمَجْمُوعُ {nm}.',emoji=['🧺','🍎','➕'],motion='orbit',bg='grass'),
        dict(caption=f'هَذَا الرَّقْمُ {d}',narration=f'نَكْتُبُ {nm} هَكَذَا: {d}.',emoji=['✏️','🔢'],motion='slide',bg='room'),
        dict(caption='هَيَّا نَعُدُّ',narration='نَعُدُّ مَعًا: '+'، '.join(NUMW[i] for i in range(11,N+1))+'.',emoji=['🖐️','🔟'],motion='bounce',bg='sky'),
        dict(caption='أَحْسَنْتُمْ يَا أَبْطَالُ',narration=f'رَائِعٌ! تَعَلَّمْنَا الْعَدَدَ {nm}.',emoji=['⭐','🌟','✨'],motion='rain',bg='night')]
    Q=[{"type":"mcq","q":f'ضَعْ دَائِرَةً حَوْلَ الرَّقْمِ {nm}',"options":[{"t":ar(near[0]),"e":''},{"t":d,"e":''},{"t":ar(near[1]),"e":''}],"answer":1},
       {"type":"order","q":'رَتِّبِ الْأَعْدَادَ مِنَ الْأَصْغَرِ إِلَى الْأَكْبَرِ',"items":[{"t":ar(x),"e":''} for x in sorted(set([N-1,N]+([N+1] if N<20 else [N-2])))]},
       {"type":"match","q":'صِلِ الرَّقْمَ بِاسْمِهِ',"pairs":[{"a":{"t":ar(x),"e":''},"b":{"t":NUMW[x],"e":''}} for x in sorted(set([N]+near))]},
       {"type":"count","q":f'كَمْ {"تُفَّاحَةً"} هُنَا؟',"e":'🍎',"n":ones,"choices":[ar(ones),ar(ones+1),ar(max(1,ones-1) if ones>1 else ones+2)],"answer":0}]+[{"type":"tf","q":x['s'],"e":x['e'],"answer":x['a']} for x in tf[:4]]
    return dict(explain=explain,slides=S,games=dict(quiz=quiz,pairs=pairs,sort=sort,tf=tf),video=dict(title=f'الْعَدَدُ {nm} مَعَ بُرْعُمٍ',scenes=sc),test=dict(title=f'اخْتِبَارُ الْعَدَدِ {nm}',questions=Q))

def numrev_pack(c):
    lo,hi=c['numrev'];t=c['t'];rng=list(range(lo,hi+1));pick=rng if len(rng)<=6 else [rng[i] for i in range(0,len(rng),max(1,len(rng)//6))][:6]
    cnt=[x for x in rng if x<=10][-4:] or [1,2,3,4]
    explain=dict(warmup='يَضَعُ الْمُعَلِّمُ بِطَاقَاتِ الْأَرْقَامِ مَقْلُوبَةً، وَيَقْلِبُ الطِّفْلُ بِطَاقَةً وَيَقْرَؤُهَا وَيَعُدُّ مِثْلَهَا مِنَ الْمُكَعَّبَاتِ.',
      steps=[dict(title='نَعُدُّ مَعًا',emoji='🖐️',say=f'نَعُدُّ مِنْ {NUMW[lo]} إِلَى {NUMW[hi]}.',do='عَدٌّ جَمَاعِيٌّ بِالتَّصْفِيقِ.'),dict(title='نَقْرَأُ الرَّقْمَ',emoji='👀',say='مَا هَذَا الرَّقْمُ؟',do='يَرْفَعُ الْمُعَلِّمُ بِطَاقَةً وَيَقْرَؤُهَا الْأَطْفَالُ.'),dict(title='نَعُدُّ الْأَشْيَاءَ',emoji='🍎',say='كَمْ تُفَّاحَةً هُنَا؟',do='يَعُدُّ الْأَطْفَالُ الْمُجَسَّمَاتِ وَيَخْتَارُونَ الرَّقْمَ.'),dict(title='نُرَتِّبُ',emoji='🔢',say='رَتِّبُوا الْأَرْقَامَ مِنَ الْأَصْغَرِ إِلَى الْأَكْبَرِ.',do='يَقِفُ الْأَطْفَالُ صَفًّا وَيُرَتِّبُونَ الْبِطَاقَاتِ.'),dict(title='نُطَبِّقُ فِي الْكِتَابِ',emoji='✏️',say='هَيَّا نَحُلُّ صَفْحَةَ الْمُرَاجَعَةِ.',do='يَصِلُ الطِّفْلُ وَيَكْتُبُ وَيَرْسُمُ كَمَا فِي الْكِتَابِ.')],
      questions=['مَا الْعَدَدُ بَعْدَ ثَلَاثَةٍ؟','أَيُّهُمَا أَكْبَرُ: خَمْسَةٌ أَمْ سَبْعَةٌ؟','كَمْ إِصْبَعًا فِي يَدِكَ؟','عُدَّ الْأَقْلَامَ عَلَى الطَّاوِلَةِ.'],activity='لُعْبَةُ الْقِطَارِ: كُلُّ طِفْلٍ عَرَبَةٌ تَحْمِلُ رَقْمًا، وَيَتَرَتَّبُ الْقِطَارُ بِالتَّرْتِيبِ الصَّحِيحِ.',values='الدِّقَّةُ وَالتَّعَاوُنُ وَالصَّبْرُ.',closing='أَحْسَنْتُمْ يَا أَبْطَالَ الْأَرْقَامِ!',home='رَاجِعُوا مَعَ طِفْلِكُمُ الْعَدَّ بِأَشْيَاءَ مِنَ الْبَيْتِ.')
    S=[dict(type='hero',title=t,emoji='🔢',text='هَيَّا نُرَاجِعُ!',say=t),dict(type='grid',title='نَقْرَأُ الْأَرْقَامَ',items=[{"t":ar(x),"e":''} for x in pick[:4]],say='، '.join(NUMW[x] for x in pick[:4]))]
    for x in cnt[-3:]:S.append(dict(type='count',title=f'كَمْ؟',emoji=OBJ[x%10],count=x,say=f'نَعُدُّ: '+'، '.join(NUMW[i] for i in range(1,x+1))))
    S+= [dict(type='question',title=f'أَيْنَ الرَّقْمُ {NUMW[cnt[-1]]}؟',items=[{"t":ar(cnt[-1]),"e":''},{"t":ar(cnt[0]),"e":''}],say='اخْتَارُوا الصَّحِيحَ.'),dict(type='hero',title='أَحْسَنْتُمْ!',emoji='🌟',text='الْعَدُّ مُمْتِعٌ',say='أَحْسَنْتُمْ يَا أَبْطَالُ!')]
    quiz=[];
    for k,x in enumerate(cnt[-4:]+[cnt[0]]):
        o=[ar(x),ar(x+1),ar(max(1,x-1) if x>1 else x+2)];p=k%3;r=o.pop(0);o.insert(p,r)
        quiz.append(dict(q=f'كَمْ {OBJ[x%10]}؟ ('+OBJ[x%10]*x+')',options=[{"t":v,"e":''} for v in o],answer=p))
    pairs=[{"t":NUMW[x],"e":ar(x)} for x in (rng[:6] if len(rng)>=6 else rng+[rng[-1]+i for i in range(1,7-len(rng))])]
    mid=(lo+hi)//2
    sort=dict(groups=[{"t":f'أَصْغَرُ مِنْ {NUMW[mid]}',"e":'⬇️'},{"t":f'أَكْبَرُ مِنْ {NUMW[mid]}',"e":'⬆️'}],items=[{"t":ar(x),"e":'🔢',"g":0 if x<mid else 1} for x in rng if x!=mid][:8])
    tf=[dict(s='بَعْدَ وَاحِدٍ يَأْتِي اثْنَانِ',e='2️⃣',a=True),dict(s='ثَلَاثَةٌ أَكْبَرُ مِنْ أَرْبَعَةٍ',e='❓',a=False),dict(s='فِي يَدِي خَمْسَةُ أَصَابِعَ',e='🖐️',a=True),dict(s=f'{NUMW[hi]} أَصْغَرُ مِنْ {NUMW[lo]}',e='❓',a=False),dict(s='نَعُدُّ: وَاحِد، اثْنَان، ثَلَاثَة',e='🔢',a=True)]
    sc=[dict(caption=t,narration='مَرْحَبًا! أَنَا بُرْعُمٌ، هَيَّا نُرَاجِعُ الْأَرْقَامَ.',emoji=['🔢','✨'],motion='grow',bg=c.get('bg','sky'))]
    for k,x in enumerate(cnt[-4:]):sc.append(dict(caption=f'{NUMW[x]}: {ar(x)}',narration=f'هَذِهِ {NUMW[x]}.',emoji=[OBJ[x%10]]*min(3,x),motion=MOT[k],bg=['sky','grass','sea','sand'][k%4]))
    sc.append(dict(caption='نُرَتِّبُ الْأَرْقَامَ',narration='نُرَتِّبُهَا مِنَ الْأَصْغَرِ إِلَى الْأَكْبَرِ: '+'، '.join(NUMW[x] for x in cnt)+'.',emoji=['🔢','🚂'],motion='slide',bg='grass'))
    sc.append(dict(caption='أَحْسَنْتُمْ',narration='رَائِعٌ يَا أَبْطَالَ الْأَرْقَامِ!',emoji=['⭐','🌟','✨'],motion='rain',bg='night'))
    Q=[{"type":"count","q":f'كَمْ {OBJ[x%10]}؟',"e":OBJ[x%10],"n":x,"choices":[ar(x),ar(x+1),ar(max(1,x-1) if x>1 else x+2)],"answer":0} for x in cnt[-3:]]
    Q.append({"type":"order","q":'رَتِّبِ الْأَرْقَامَ مِنَ الْأَصْغَرِ إِلَى الْأَكْبَرِ',"items":[{"t":ar(x),"e":''} for x in cnt]})
    Q.append({"type":"match","q":'صِلِ الرَّقْمَ بِاسْمِهِ',"pairs":[{"a":{"t":ar(x),"e":''},"b":{"t":NUMW[x],"e":''}} for x in cnt]})
    Q+=[{"type":"tf","q":x['s'],"e":x['e'],"answer":x['a']} for x in tf[:4]]
    return dict(explain=explain,slides=S,games=dict(quiz=quiz,pairs=pairs,sort=sort,tf=tf),video=dict(title=t+' مَعَ بُرْعُمٍ',scenes=sc),test=dict(title='اخْتِبَارُ '+t,questions=Q))

LW=[('أَرْنَب','🐇','أ'),('بَطَّة','🦆','ب'),('تُفَّاحَة','🍎','ت'),('ثَعْلَب','🦊','ث'),('جَمَل','🐪','ج'),('حِصَان','🐎','ح'),('خَرُوف','🐑','خ'),('دُبّ','🐻','د'),('زَرَافَة','🦒','ز'),('سَمَكَة','🐟','س'),('شَمْس','☀️','ش'),('صَقْر','🦅','ص'),('طَائِرَة','✈️','ط'),('ظَرْف','✉️','ظ'),('عِنَب','🍇','ع'),('غَيْمَة','☁️','غ'),('فِيل','🐘','ف'),('قِطّ','🐱','ق'),('كُرَة','⚽','ك'),('لَيْمُون','🍋','ل'),('مَوْز','🍌','م'),('نَحْلَة','🐝','ن'),('هِلَال','🌙','ه'),('وَرْدَة','🌹','و'),('يَد','✋','ي')]
def letrev_pack(c,seed):
    r=random.Random(seed);ws=r.sample(LW,10);t=c['t']
    explain=dict(warmup='يُخْرِجُ الْمُعَلِّمُ صُوَرًا مِنْ صُنْدُوقٍ، وَيَقُولُ الطِّفْلُ اسْمَ الصُّورَةِ وَالْحَرْفَ الَّذِي تَبْدَأُ بِهِ.',
      steps=[dict(title='الصُّورَةُ وَالْحَرْفُ',emoji='🔤',say=f'{ws[0][0]} تَبْدَأُ بِحَرْفِ {ws[0][2]}.',do='يَصِلُ الْأَطْفَالُ الصُّورَةَ بِالْحَرْفِ عَلَى السَّبُّورَةِ.'),dict(title='نُرَتِّبُ الْكَلِمَةَ',emoji='🧩',say='رَتِّبُوا الْحُرُوفَ لِتَكُونَ كَلِمَةً.',do='بِطَاقَاتُ حُرُوفٍ مُبَعْثَرَةٌ يُرَتِّبُهَا الْأَطْفَالُ.'),dict(title='الْحَرْفُ الْمُتَشَابِهُ',emoji='👀',say='أَيْنَ الْحَرْفُ الْمُتَشَابِهُ؟',do='يَضَعُ الطِّفْلُ دَائِرَةً حَوْلَ الْحَرْفَيْنِ الْمُتَشَابِهَيْنِ.'),dict(title='نُلَوِّنُ الْحُرُوفَ',emoji='🖍️',say='نُلَوِّنُ كُلَّ حَرْفٍ بِلَوْنٍ حَسَبَ السَّهْمِ.',do='تَلْوِينُ صَفْحَةِ الْمُرَاجَعَةِ.')],
      questions=[f'بِأَيِّ حَرْفٍ تَبْدَأُ {ws[1][0]}؟',f'اذْكُرْ كَلِمَةً تَبْدَأُ بِحَرْفِ {ws[2][2]}.','كَمْ حَرْفًا فِي اسْمِكَ؟','مَا أَوَّلُ حَرْفٍ فِي اسْمِ صَدِيقِكَ؟'],activity='لُعْبَةُ الصَّيْدِ: يَصْطَادُ الطِّفْلُ بِطَاقَةً وَيَقُولُ اسْمَ صُورَتِهَا وَحَرْفَهَا الْأَوَّلَ.',values='حُبُّ اللُّغَةِ الْعَرَبِيَّةِ لُغَةِ الْقُرْآنِ.',closing='أَحْسَنْتُمْ يَا أَبْطَالَ الْحُرُوفِ!',home='اطْلُبُوا مِنْ طِفْلِكُمْ ذِكْرَ أَشْيَاءَ فِي الْبَيْتِ وَالْحَرْفِ الَّذِي تَبْدَأُ بِهِ.')
    S=[dict(type='hero',title=t,emoji='🔤',text='أَحْرُفِي الْعَرَبِيَّةُ الْجَمِيلَةُ',say=t)]
    for k in range(0,8,2):S.append(dict(type='grid',title='بِأَيِّ حَرْفٍ تَبْدَأُ؟',items=[{"t":ws[k][0],"e":ws[k][1]},{"t":ws[k+1][0],"e":ws[k+1][1]}],highlight=ws[k][2],say=f'{ws[k][0]} تَبْدَأُ بِـ{ws[k][2]}، وَ{ws[k+1][0]} تَبْدَأُ بِـ{ws[k+1][2]}.'))
    S.append(dict(type='word',title=ws[8][2],emoji=ws[8][1],text=ws[8][0],say=f'حَرْفُ {ws[8][2]}: {ws[8][0]}.'))
    S.append(dict(type='question',title=f'أَيُّهَا تَبْدَأُ بِحَرْفِ {ws[9][2]}؟',items=[{"t":ws[9][0],"e":ws[9][1]},{"t":ws[3][0],"e":ws[3][1]}],say='اخْتَارُوا الصَّحِيحَ.'))
    S.append(dict(type='hero',title='أَحْسَنْتُمْ!',emoji='🌟',text='أُحِبُّ لُغَتِي',say='أَحْسَنْتُمْ يَا أَبْطَالُ!'))
    quiz=[]
    for k in range(5):
        w=ws[k];o=[w[2],ws[(k+3)%10][2],ws[(k+6)%10][2]];p=k%3;rr=o.pop(0);o.insert(p,rr)
        quiz.append(dict(q=f'بِأَيِّ حَرْفٍ تَبْدَأُ «{w[0]}»؟',options=[{"t":x,"e":''} for x in o],answer=p))
    pairs=[{"t":w[2],"e":w[1]} for w in ws[:6]]
    a,b=ws[0][2],ws[1][2]
    sort=dict(groups=[{"t":'حَرْفُ '+a,"e":ws[0][1]},{"t":'حَرْفُ '+b,"e":ws[1][1]}],items=[{"t":x[0],"e":x[1],"g":0} for x in LW if x[2]==a]+[{"t":x[0],"e":x[1],"g":1} for x in LW if x[2]==b])
    sort['items']=sort['items']+[{"t":ws[0][0],"e":ws[0][1],"g":0},{"t":ws[1][0],"e":ws[1][1],"g":1}]
    sort['items']=[dict(t) for t in {json.dumps(i,ensure_ascii=False) for i in sort['items']}] if False else sort['items'][:4]
    tf=[dict(s=f'{ws[k][0]} تَبْدَأُ بِحَرْفِ {ws[k][2] if k%2==0 else ws[k+1][2]}',e=ws[k][1],a=k%2==0) for k in range(5)]
    sc=[dict(caption=t,narration='مَرْحَبًا! أَنَا بُرْعُمٌ، هَيَّا نُرَاجِعُ الْحُرُوفَ.',emoji=['🔤','✨'],motion='grow',bg='sky')]
    for k in range(5):sc.append(dict(caption=f'{ws[k][2]}: {ws[k][0]}',narration=f'{ws[k][0]} تَبْدَأُ بِحَرْفِ {ws[k][2]}.',emoji=[ws[k][1]],motion=MOT[k],bg=['sky','grass','sea','sand','room'][k]))
    sc.append(dict(caption='أَحْسَنْتُمْ',narration='رَائِعٌ يَا أَبْطَالَ الْحُرُوفِ! لُغَتُنَا الْعَرَبِيَّةُ جَمِيلَةٌ.',emoji=['⭐','🌟','✨'],motion='rain',bg='night'))
    Q=[]
    for k in range(4):
        w=ws[k];o=[w[2],ws[(k+4)%10][2],ws[(k+7)%10][2]];p=(k+1)%3;rr=o.pop(0);o.insert(p,rr)
        Q.append({"type":"mcq","q":f'بِأَيِّ حَرْفٍ تَبْدَأُ «{w[0]}»؟',"options":[{"t":x,"e":w[1] if x==w[2] else ''} for x in o],"answer":p})
    Q.append({"type":"match","q":'صِلِ الصُّورَةَ بِالْحَرْفِ الَّذِي تَبْدَأُ بِهِ',"pairs":[{"a":{"t":'',"e":w[1]},"b":{"t":w[2],"e":''}} for w in ws[4:8]]})
    Q.append({"type":"circle","q":f'ضَعْ دَائِرَةً حَوْلَ مَا يَبْدَأُ بِحَرْفِ {ws[0][2]}',"items":[{"t":x[0],"e":x[1],"ok":x[2]==ws[0][2]} for x in [ws[0]]+[y for y in LW if y[2]==ws[0][2] and y!=ws[0]][:1]+ws[5:9]]})
    Q+=[{"type":"tf","q":x['s'],"e":x['e'],"answer":x['a']} for x in tf[:3]]
    return dict(explain=explain,slides=S,games=dict(quiz=quiz,pairs=pairs,sort=sort,tf=tf),video=dict(title=t+' مَعَ بُرْعُمٍ',scenes=sc),test=dict(title='اخْتِبَارُ '+t,questions=Q))

OUT={}
for book,ls in Z.items():
    keys=[c.get('key') for c in ls.values() if c.get('key')]
    OUT[book]={}
    for i,c in sorted(ls.items()):
        if 'num' in c:p=num_pack(c['num'])
        elif 'numrev' in c:p=numrev_pack(c)
        elif c.get('letrev'):p=letrev_pack(c,hash(book)%1000)
        else:
            others=[k for k in keys if k!=c['key'] and len(k)<60];random.Random(i).shuffle(others);p=core_pack(c,others[:2],book)
        p['testCfg']={"subject":"","topic":"","count":len(p['test']['questions']),"age":"5","types":["mcq","tf","match","circle","order","count"],"key":True}
        OUT[book][str(i)]=p
json.dump(OUT,open('zad/packs.json','w'),ensure_ascii=False,separators=(',',':'))
print(sum(len(v) for v in OUT.values()),'lessons')
