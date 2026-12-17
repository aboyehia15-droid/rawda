"""حزمة صوت حامد لبرنامج «أقرأ وأكتب» (qiraa/voice.json).
تُعاد مقاطع الحروف الموجودة في voices/edge-hamed*.json كما هي، ويُولَّد الباقي مجانًا بـ edge-tts (ar-SA-HamedNeural)."""
import asyncio, base64, json, os, sys, tempfile
import edge_tts
ITEMS = os.environ.get("ITEMS", "tools/voice-items-qiraa.json"); OUT = os.environ.get("OUT", "qiraa/voice.json"); PID = os.environ.get("PID", "qiraa-hamed")
items = json.load(open(ITEMS, encoding="utf-8"))
VOICE = "ar-SA-HamedNeural"
have = {}
for f in ("voices/edge-hamed.json", "voices/edge-hamed-dars.json", "qiraa/voice.json"):
    try: have.update(json.load(open(f, encoding="utf-8")).get("items", {}))
    except Exception as e: print("skip", f, e)
sem = asyncio.Semaphore(6)
async def one(key, text, td, out):
    if key in have: out[key] = have[key]; return
    async with sem:
        raw, mp3 = os.path.join(td, f"r{abs(hash(key))}.mp3"), os.path.join(td, f"o{abs(hash(key))}.mp3")
        for attempt in range(5):
            try:
                await edge_tts.Communicate(text, VOICE, rate="-15%").save(raw)
                if os.path.getsize(raw) > 500: break
            except Exception as e: print("retry", attempt, e, file=sys.stderr)
            await asyncio.sleep(2 + attempt * 3)
        else: print("failed:", key, file=sys.stderr); return
        p = await asyncio.create_subprocess_exec("ffmpeg", "-loglevel", "error", "-y", "-i", raw,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.12",
            "-ac", "1", "-ar", "24000", "-b:a", "32k", mp3)
        await p.wait()
        out[key] = {"type": "audio/mpeg", "b64": base64.b64encode(open(mp3, "rb").read()).decode()}
async def main():
    out = {}
    with tempfile.TemporaryDirectory() as td:
        await asyncio.gather(*(one(k, t, td, out) for k, t in items))
    reused = sum(1 for k, _ in items if k in have)
    if len(out) < len(items) * 0.97: sys.exit(f"only {len(out)}/{len(items)}")
    json.dump({"format": "rawda-voice-pack", "version": 1, "id": PID, "voice": "حامد", "items": out},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{OUT}: {len(out)}/{len(items)} clips ({reused} reused), {os.path.getsize(OUT)/1e6:.2f} MB")
asyncio.run(main())
