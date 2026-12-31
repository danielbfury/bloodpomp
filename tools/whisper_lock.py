#!/usr/bin/env python3
"""Turn Whisper word times into the file that ./film voice reads.

usage: tools/whisper_lock.py intro.wav change.wav ... > lock.json

Reads the JSON that Whisper wrote next to each recording (intro.json) and names the clips after the files.
Whisper starts words early, most of all after a pause: a word that starts inside a pause is moved to where the
sound begins. Others can still be some tenths of a second early.
"""
import json, pathlib, re, subprocess, sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
clips = {}
for audio in map(pathlib.Path, sys.argv[1:]):
    heard = json.loads(audio.with_suffix(".json").read_text())["segments"]
    words = [[w["word"].strip(), w["start"], w["end"]] for s in heard for w in s["words"]]
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", "silencedetect=n=-38dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    for sound in map(float, re.findall(r"silence_end: ([\d.]+)", log)):
        for w in words:
            if w[1] < sound < w[2]:
                w[1] = sound
                break
    clips[audio.stem] = {"file": str(audio.resolve()), "words": words}
print(json.dumps({"resources": clips}, indent=1, ensure_ascii=False))
