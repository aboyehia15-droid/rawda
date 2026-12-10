"""حزمة صوت حامد لمحتوى الدروس الجاهزة (zad/packs.json): كل عبارة يقولها البرنامج في الشرح والعرض والألعاب والفيديو والاختبار.
تُولَّد مجانًا بـ edge-tts (ar-SA-HamedNeural) وتُستورد تلقائيًا على كل الشاشات بجانب voices/edge-hamed.json."""
import asyncio, base64, json, os, subprocess, sys, tempfile
import edge_tts
items = json.load(open("tools/voice-items-dars.json", encoding="utf-8"))
VOICE, PID = "ar-SA-HamedNeural", "edge-hamed-dars"
sem = asyncio.Semaphore(6)
async def one(key, text, td, out):
    async with sem:
        raw, mp3 = os.path.join(td, f"{len(out)}-{abs(hash(key))}.mp3"), os.path.join(td, f"o-{abs(hash(key))}.mp3")
        for attempt in range(5):
            try:
                await edge_tts.Communicate(text, VOICE, rate="-12%").save(raw)
                if os.path.getsize(raw) > 500: break
            except Exception as e:
                print("retry", attempt, e, file=sys.stderr)
            await asyncio.sleep(2 + attempt * 3)
        else:
            print("failed:", key, file=sys.stderr); return
        p = await asyncio.create_subprocess_exec("ffmpeg", "-loglevel", "error", "-y", "-i", raw,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.12",
            "-ac", "1", "-ar", "24000", "-b:a", "32k", mp3)
        await p.wait()
        out[key] = {"type": "audio/mpeg", "b64": base64.b64encode(open(mp3, "rb").read()).decode()}
        os.remove(raw); os.remove(mp3)
        if len(out) % 100 == 0: print(len(out), "/", len(items), flush=True)
async def main():
    out = {}
    with tempfile.TemporaryDirectory() as td:
        await asyncio.gather(*(one(k, t, td, out) for k, t in items))
    if len(out) < len(items) * 0.95: sys.exit(f"only {len(out)}/{len(items)}")
    pack = {"format": "rawda-voice-pack", "version": 1, "id": PID, "voice": "حامد (الدروس الجاهزة)", "label": "ذكر · سعودي · Microsoft", "items": out}
    json.dump(pack, open(f"voices/{PID}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{PID}: {len(out)}/{len(items)} clips, {os.path.getsize(f'voices/{PID}.json')/1e6:.1f} MB")
asyncio.run(main())
