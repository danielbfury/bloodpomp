#!/usr/bin/env python3
"""Import narration for a film: 48 kHz WAVs plus voice.json (words with nanosecond times).

usage: ./film voice <film> <lock.json> <clip>...

<lock.json> is a psychopomp media.lock.json, or any file shaped like
  {"resources": {"intro": {"file": "intro.mp3", "words": [["Hello", 0.0, 0.31], ...]}}}
with `file` relative to the lock and word times in seconds from the start of that file.
"""
import json, pathlib, subprocess, sys

if len(sys.argv) < 4:
    sys.exit(__doc__)
out, lock = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
have = json.loads(lock.read_text())["resources"]
missing = [c for c in sys.argv[3:] if c not in have]
if missing:
    sys.exit(f"voice: not in {lock}: {', '.join(missing)}\nit has: {', '.join(sorted(have))}")
out.mkdir(parents=True, exist_ok=True)
clips = []
for name in sys.argv[3:]:
    wav = out / f"{name}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", lock.parent / have[name]["file"],
                    "-ar", "48000", "-ac", "2", wav], check=True)
    seconds = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
    words = [{"text": w, "from": round(a * 1e9), "to": round(b * 1e9)} for w, a, b in have[name]["words"]]
    if not words:
        sys.exit(f"voice: {name} has no word times")
    clips.append({"id": name, "file": wav.name, "nanos": round(seconds * 1e9), "words": words})
    print(f"{name}: {seconds:.2f} s, {len(words)} words: {' '.join(w['text'] for w in words)}")
(out / "voice.json").write_text(json.dumps({"clips": clips}, indent=1, ensure_ascii=False))
