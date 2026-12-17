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
