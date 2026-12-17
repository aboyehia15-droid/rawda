"""حزم صوت كاملة لروضة الدروس بصوت آخر غير حامد (اختيار المعلم من صفحة «اختيار الصوت»).
FAM=salma|sana … يولّد بنفس مفاتيح حامد تمامًا:
  voices/edge-FAM.json (الحروف ورحلة القراءة) · voices/edge-FAM-dars.json (الدروس الجاهزة)
  qiraa/voice-FAM.json (أقرأ وأكتب) · qiraa/voice-noor-FAM.json (التدريبات العامة)
مجانًا بـ edge-tts، وكل عبارة تُولَّد مرة واحدة ثم تُوزَّع على الحزم."""
import asyncio, base64, json, os, sys, tempfile
import edge_tts
FAMS = {
    "salma": ("ar-EG-SalmaNeural", "+0Hz", "-10%", "سلمى", "أنثى · فصحى"),
    "sana": ("ar-JO-SanaNeural", "+40Hz", "-10%", "صوت طفلة", "طفلة · فصحى"),
}
FAM = os.environ["FAM"]; VOICE, PITCH, RATE, NAME, LABEL = FAMS[FAM]
L = lambda f: json.load(open("tools/" + f, encoding="utf-8"))
PACKS = [
    (f"voices/edge-{FAM}.json", f"edge-{FAM}", L("voice-items.json") + L("voice-items-read.json"), NAME),
    (f"voices/edge-{FAM}-dars.json", f"edge-{FAM}-dars", L("voice-items-dars.json"), NAME + " (الدروس الجاهزة)"),
    (f"qiraa/voice-{FAM}.json", f"qiraa-{FAM}", L("voice-items-qiraa.json"), NAME),
    (f"qiraa/voice-noor-{FAM}.json", f"noor-{FAM}", L("voice-items-noor.json"), NAME),
]
U = {}
for _, _, items, _ in PACKS:
    for k, t in items: U.setdefault(k, t)
sem = asyncio.Semaphore(8); out = {}
async def one(i, key, text, td):
    async with sem:
        raw, mp3 = os.path.join(td, f"r{i}.mp3"), os.path.join(td, f"o{i}.mp3")
        for attempt in range(6):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(raw)
                if os.path.getsize(raw) > 500: break
            except Exception as e: print("retry", attempt, e, file=sys.stderr)
            await asyncio.sleep(2 + attempt * 3)
        else: print("failed:", key, file=sys.stderr); return
        p = await asyncio.create_subprocess_exec("ffmpeg", "-loglevel", "error", "-y", "-i", raw,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.12",
            "-ac", "1", "-ar", "24000", "-b:a", "32k", mp3)
        await p.wait()
        out[key] = {"type": "audio/mpeg", "b64": base64.b64encode(open(mp3, "rb").read()).decode()}
        os.remove(raw); os.remove(mp3)
        if len(out) % 250 == 0: print(FAM, len(out), "/", len(U), flush=True)
async def main():
    with tempfile.TemporaryDirectory() as td:
        await asyncio.gather(*(one(i, k, t, td) for i, (k, t) in enumerate(U.items())))
    if len(out) < len(U) * 0.97: sys.exit(f"only {len(out)}/{len(U)}")
    for path, pid, items, name in PACKS:
        pack = {"format": "rawda-voice-pack", "version": 1, "id": pid, "voice": name, "label": LABEL,
                "items": {k: out[k] for k, _ in items if k in out}}
        json.dump(pack, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(path, len(pack["items"]), "/", len(items), f"{os.path.getsize(path)/1e6:.1f} MB")
asyncio.run(main())
