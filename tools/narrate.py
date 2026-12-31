#!/usr/bin/env python3
"""Make narration with ElevenLabs and import it into a film.

usage: ./film narrate <film> [script.json] [--pay] [--only clip,clip]

Without --pay it only says what is missing and how many characters that is: no key, no request, no cost.
With --pay it sends those clips to ElevenLabs, which charges your account, then runs ./film voice.
--only takes the named clips again although their text did not change.

The script is films/<film>/voice/script.json unless you name another:
  {"voice": "YOUR_VOICE_ID", "clips": [{"id": "intro", "text": "[calm] Here is the checkout."}]}
Optional next to "voice": "model" (eleven_v4), "settings" ({"stability": 0.5, "similarity_boost": 0.75})
and "format" (mp3_44100_128). The key comes from ELEVENLABS_API_KEY, the voice from ELEVENLABS_VOICE_ID
when the script has none. Every take is kept in films/<film>/voice/takes/, and lock.json there names the current ones.

The reading of words from character times is ported from psychopomp (MIT, see NOTICES.md).
"""
import argparse, base64, hashlib, json, os, pathlib, re, subprocess, sys, urllib.error, urllib.parse, urllib.request

API = "https://api.elevenlabs.io/v1/text-to-speech"


def spoken(alignment):
    """[word, from, to] in seconds. [Directions] and lone pauses such as "..." are not words."""
    words, now, depth = [], None, 0
    for c, a, b in zip(alignment["characters"], alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]):
        if c == "[":
            depth, now = depth + 1, None
        elif c == "]":
            depth = max(depth - 1, 0)
        elif depth:
            continue
        elif c.isspace():
            now = None
        elif now:
            now[0], now[2] = now[0] + c, b
        else:
            now = [c, a, b]
            words.append(now)
    return [w for w in words if any(c.isalnum() for c in w[0])]


def speak(key, voice, spec, text):
    url = f"{API}/{urllib.parse.quote(voice, safe='')}/with-timestamps?output_format={spec['format']}"
    body = {"text": text, "model_id": spec["model"], "voice_settings": spec["settings"]}
    ask = urllib.request.Request(url, json.dumps(body).encode(), {"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(ask, timeout=300) as reply:
            return json.load(reply), reply.headers.get("character-cost")
    except urllib.error.HTTPError as e:
        sys.exit(f"narrate: ElevenLabs says {e.code}: {e.read().decode(errors='replace')[:300]}")
    except urllib.error.URLError as e:
        sys.exit(f"narrate: cannot reach ElevenLabs: {e.reason}")


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("out", type=pathlib.Path)
    p.add_argument("script", type=pathlib.Path, nargs="?")
    p.add_argument("--pay", action="store_true")
    p.add_argument("--only", default="")
    a = p.parse_args()
    path = a.script or a.out / "script.json"
    if not path.exists():
        sys.exit(f"narrate: no {path}\n{__doc__}")
    script = json.loads(path.read_text())
    spec = {"model": script.get("model", "eleven_v4"), "format": script.get("format", "mp3_44100_128"),
            "settings": script.get("settings", {"stability": 0.5, "similarity_boost": 0.75})}
    voice = script.get("voice") or os.environ.get("ELEVENLABS_VOICE_ID", "")
    clips = script["clips"]
    ids, only = [c["id"] for c in clips], set(filter(None, a.only.split(",")))
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", i) for i in ids):
        sys.exit("narrate: clip ids are unique, in lower case, digits and dashes")
    if only - set(ids):
        sys.exit(f"narrate: not in the script: {', '.join(sorted(only - set(ids)))}")

    takes = a.out / "takes"
    lock = takes / "lock.json"
    have = json.loads(lock.read_text())["resources"] if lock.exists() else {}
    key_of = lambda c: hashlib.sha256(json.dumps([voice, spec, c["text"]], sort_keys=True).encode()).hexdigest()[:16]
    ready = lambda c: c["id"] in have and have[c["id"]]["key"] == key_of(c) and (takes / have[c["id"]]["file"]).exists()
    todo = [c for c in clips if c["id"] in only or (not only and not ready(c))]
    for c in todo:
        print(f"{'generate' if a.pay else 'would generate'} {c['id']}: {len(c['text'])} characters")
    print(f"{len(todo)} of {len(clips)} clips, {sum(len(c['text']) for c in todo)} characters, {spec['model']}")
    if todo and not a.pay:
        return print("nothing sent; add --pay to generate them")

    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if todo and not key:
        sys.exit("narrate: set ELEVENLABS_API_KEY")
    if todo and voice in ("", "YOUR_VOICE_ID"):
        sys.exit('narrate: put a voice id in the script ("voice") or in ELEVENLABS_VOICE_ID')
    takes.mkdir(parents=True, exist_ok=True)
    for c in todo:
        reply, cost = speak(key, voice, spec, c["text"])
        n = 1
        while list(takes.glob(f"{c['id']}.{n}.*")):
            n += 1
        ext = spec["format"].split("_")[0]
        raw, wav = takes / f"{c['id']}.{n}.{ext}", takes / f"{c['id']}.{n}.wav"
        if ext == "wav":
            raw = takes / f"{c['id']}.{n}.raw.wav"
        raw.write_bytes(base64.b64decode(reply["audio_base64"]))  # first of all: it is paid for
        raw.with_name(raw.name + ".json").write_text(json.dumps(reply.get("alignment")))
        words = spoken(reply["alignment"]) if reply.get("alignment") else []
        if not words:
            sys.exit(f"narrate: ElevenLabs sent no word times for {c['id']}; the audio is {raw}")
        # One loudness for every clip.
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", wav], check=True)
        have[c["id"]] = {"key": key_of(c), "file": wav.name, "words": words}
        lock.write_text(json.dumps({"resources": have}, indent=1, ensure_ascii=False))
        print(f"{c['id']}: {wav.name}" + (f", {cost} credits" if cost else ""))
    stale = [c["id"] for c in clips if not ready(c)]
    if stale:
        sys.exit(f"narrate: not imported, still to generate: {', '.join(stale)}")
    sys.stdout.flush()
    here = pathlib.Path(__file__).parent
    sys.exit(subprocess.run([sys.executable, here / "voice.py", a.out, lock, *ids]).returncode)


if __name__ == "__main__":
    main()
