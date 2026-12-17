import asyncio, edge_tts, os
T="اللَّهُ أَكْبَرُ. قَالَ اللَّهُ تَعَالَى. يَا اللَّهُ. بِسْمِ اللَّهِ. ذَهَبَ عُمَرُ إِلَى الْمَدْرَسَةِ."
V=["ar-SA-HamedNeural","ar-SA-ZariyahNeural","ar-EG-ShakirNeural","ar-EG-SalmaNeural","ar-AE-HamdanNeural","ar-KW-FahedNeural","ar-QA-MoazNeural","ar-JO-TaimNeural","ar-BH-AliNeural","ar-OM-AbdullahNeural","ar-SY-LaithNeural","ar-LY-OmarNeural","ar-YE-SalehNeural","ar-IQ-BasselNeural","ar-DZ-IsmaelNeural","ar-MA-JamalNeural","ar-TN-HediNeural","ar-LB-RamiNeural"]
H={"h_v1":"أَلْلَاهُ أَكْبَرُ. قَالَ أَلْلَاهُ.","h_v2":"اللّٰهُ أَكْبَرُ. قَالَ اللّٰهُ.","h_v3":"ٱللَّٰهُ أَكْبَرُ. قَالَ ٱللَّٰهُ.","h_v4":"الله أكبر. قال الله تعالى."}
os.makedirs("out",exist_ok=True)
async def m():
  for v in V:
    try: await edge_tts.Communicate(T,v).save(f"out/{v}.mp3")
    except Exception as e: print(v,e)
  for k,t in H.items(): await edge_tts.Communicate(t,"ar-SA-HamedNeural").save(f"out/{k}.mp3")
asyncio.run(m())
# child-like (pitch raised; no real Arabic child voices available for free)
C={"child_girl1":("ar-SA-ZariyahNeural","+45Hz","-5%"),"child_girl2":("ar-EG-SalmaNeural","+45Hz","-5%"),"child_girl3":("ar-JO-SanaNeural","+40Hz","-5%"),"child_boy1":("ar-SA-HamedNeural","+70Hz","-5%"),"child_boy2":("ar-QA-MoazNeural","+70Hz","-5%"),"child_boy3":("ar-KW-FahedNeural","+70Hz","-5%")}
async def c():
  for k,(v,p,r) in C.items():
    try: await edge_tts.Communicate(T,v,pitch=p,rate=r).save(f"out/{k}.mp3")
    except Exception as e: print(k,e)
asyncio.run(c())
