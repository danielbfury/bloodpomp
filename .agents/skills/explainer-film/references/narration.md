# Narration: from script to beats

The voice comes first and the picture follows it. You write the script as short clips, get audio plus the
time of every word, and then tell the film "do this when she says *that*". Nothing is timed by hand, so a
new take moves the picture with it.

Bloodshot has no text-to-speech. `./film narrate` makes the clips with ElevenLabs, or bring
[your own recording](#other-sources).

```
script.json --./film narrate--> takes/*.wav + lock.json --./film voice--> voice.json --Voice.load--> beats
```

All of it lives in `films/<film>/voice/`, which git ignores: narration stays private unless you decide otherwise.

## 1. Write the script

`films/my_film/voice/script.json` (make the folder):

```json
{
  "voice": "YOUR_VOICE_ID",
  "clips": [
    {"id": "intro", "text": "[calm] Here is the order class. Anyone can set its total."},
    {"id": "change", "text": "So we check it first. The total must be positive, or there is no order."}
  ]
}
```

- One idea per clip, 5 to 25 seconds. Short clips are cheap to redo and easy to space out.
- An id is lower case, digits and dashes. Keep it when you reword the clip.
- Write what is said, as it is said: "ten percent", not "10%". The film finds phrases by the words in this
  text, so "I Payment" and "IPayment" are different phrases.
- End sentences with a full stop. A phrase never runs across one, and captions break there.
- Every moment that must light something needs words of its own that are said once in the clip.
- `eleven_v4`, the default, takes direction in square brackets: `[calm]`, `[whispers]`, `[sighs]`. These are not
  spoken and never become words. Pace and pauses come from punctuation ("...") and from such directions:
  v4 has no speed setting and ignores `<break>` tags.

## 2. Key and voice

ElevenLabs is a paid service with your own account and key. Speech costs credits by the character, directions
in brackets included. At the time of writing its free plan is for non-commercial use with attribution;
check [their pricing](https://elevenlabs.io/pricing) before you publish.

1. Make a key at <https://elevenlabs.io/app/developers/api-keys>. It needs text to speech only; give it a
   credit limit.
2. Put it in the environment, never in a file of this repository. In zsh this keeps it out of the history:
   `read -rs ELEVENLABS_API_KEY && export ELEVENLABS_API_KEY`
3. Pick a voice and copy its id: in *My Voices*, **More actions**, **Copy voice ID**. Put it in the script, or
   in `ELEVENLABS_VOICE_ID`. Choose a calm one, and hear it say a line of code before you buy a whole film.

## 3. Generate

```sh
./film narrate my_film                      # says what is missing and how many characters; sends nothing
./film narrate my_film --pay                # generates that, then imports everything
./film narrate my_film --pay --only intro   # another take of a clip whose text did not change
```

**`--pay` spends money. An agent uses it only when the user asked for new speech.**

For each clip this calls `POST /v1/text-to-speech/{voice}/with-timestamps`, which answers with the audio and
the start and end of every *character*. The tool joins characters into words, leaves out directions, and evens
the loudness to -16 LUFS. Clips that did not change are never bought twice, and no take is deleted:
`voice/takes/` holds `intro.1.mp3`, `intro.2.mp3` and so on, and `lock.json` names the current ones.

Optional in the script, next to `voice`: `"model"`, `"settings"` (default
`{"stability": 0.5, "similarity_boost": 0.75}`) and `"format"` (default `mp3_44100_128`, which every plan has).
Changing any of these, or the voice, makes every clip count as changed.

## 4. Import

`./film narrate --pay` does this for you. From another source, run it yourself:

```sh
./film voice my_film path/to/lock.json intro change
```

It writes a 48 kHz WAV per clip and `voice.json`, and prints each clip's length and full text. That text is what
the film searches. Name **every** clip each time: `voice.json` is written new.

`voice.json` holds, per clip, `nanos` (its length) and `words`, each with `text`, `from` and `to` in nanoseconds
from the start of that clip.

## 5. Time the film to the voice

There are two clocks. A word's time is in its **clip**. `place` puts the clip on the **film's** clock, and
from then on `at` answers in film time: `place time + word time`.

```blood
let voice = explain.Voice.load("my_film")?
let said = voice.place("intro", bloodshot.ms(600))?            // starts at 0.6 s; returns when it ends
let next = voice.place("change", said + bloodshot.ms(1900))?   // a gap of 1.9 s, then the next clip

let open = voice.at("intro", "Anyone can set")?                // when that phrase starts, film time
let rule = voice.at("change", "must be positive")?
let change = said + bloodshot.ms(600)                          // the code changes in the gap

// code: an explain.Code whose second state comes at `change`, see the template
code.light_on(open, ["Total"])?
code.light_on(rule, ["total <= 0"])?

let sound = explain.Sound.new()
sound.say(voice)                                               // or say(voice, 2.0) for +2 dB
sound.cue(explain.Cue.Click, rule)

seq.seek(next + bloodshot.ms(1800))                            // the film ends after the last word
// in the Scene: duration_ns: seq.now(), audio: sound.clips
```

- **Beats.** Take every time in the film from `voice.at`, or from another beat plus a little. It ignores case
  and punctuation, wants whole words, and stays within one sentence. It fails, and the film does not
  build, when the phrase is missing or said twice: use a longer phrase. Place a clip before you ask about it.
- **Lead, never trail.** A mark lands on its word. One that draws on slowly may start up to 100 ms before.
  A packet that must land on a word leaves earlier, by its flying time.
- **Gaps.** Start a clip about 0.6 s after its picture starts to change, and leave 1.2 to 1.8 s after its last word.
  Change the picture in that gap.
- **Holds.** To let the picture catch up in the middle of a clip, cut it at a pause; no new take is needed:

  ```blood
  let cut = voice.within("change", "The total")? - bloodshot.ms(60)   // clip time, just before the phrase
  let first = voice.place_part("change", start, 0, cut)?              // up to the cut
  let _ = voice.place_part("change", first + bloodshot.ms(1500), cut)?   // the rest, 1.5 s later
  ```

  Place such a clip in parts only, not whole as well. `at` then finds a phrase in the part that says it.
- **Captions.** `voice.captions()` gives short lines on the film's clock. Keep them in your `Film` and draw them
  with `page.caption(mut stage, mut v, t, film.caps)` instead of `footer`. For two lines with the spoken word on a chip:
  `explain.Subtitles.new(voice.spoken())` with `Pen.subtitles`. Ask for either after the last `place`.

`films/abstraction/story.blood` shows a whole chapter timed this way. `films/code_walk` has its times written
in as numbers, because it also plays without its voice; do not copy that for a new film.

## 6. When a line is recorded again

Change the text, then `./film narrate my_film` and, once the cost is fine, `--pay`. Only that clip is made. Then build:

- Clips placed after it, beats from `voice.at`, gaps, captions and the film's length all move by themselves.
- A phrase you reworded stops the build with its name. Change it in the film to the new words.
- Times typed as numbers do **not** move. Look for `bloodshot.ms(...)` that is not a short offset from a beat.
- Look at those beats again: a faster take may leave two things too close together.

To go back to an earlier take, put the old text back and pay again, or point `file` and `words` in `lock.json` at it by
hand (`intro.1.mp3.json` has its character times) and run `./film voice`.

## 7. Check the sync

1. Read what the import printed: is every word there, and is each length plausible?
2. `./film verify my_film`. A phrase that is not found stops it here.
3. Stills around a few beats, frame = seconds x 60: one just before the word, one 0.3 s after.
   `./film stills my_film out/my_film --at f240,f264`
4. Render a short range with sound and watch it: `./film render my_film out/bit.mp4 --from f200 --to f500`. Draw
   the captions while you check: they come from the same word times, so a caption that is late shows that the
   times are wrong, and a mark that is late against a good caption shows that the beat is wrong.
5. Check one beat early and one late in a long clip. Right at first and later off means the word times drift:
   take the clip again, or time it with an aligner.
6. Loudness of the finished film: -16 LUFS, peak under -1.5 dBTP. Measure with
   `ffmpeg -i out/x.mp4 -af ebur128=peak=true -f null -` and set the gain in `say`.

Numbers cannot tell you that it feels right. Say so if nobody listened to it.

## Other sources

`./film voice` takes any audio `ffmpeg` can read, with this file next to it. `file` is relative to the JSON, and
times are in seconds from the start of the audio:

```json
{"resources": {"intro": {"file": "intro.mp3", "words": [["Here", 0.0, 0.21], ["is", 0.24, 0.3]]}}}
```

- **Your own voice, or another speech service.** You only need word times. Whisper finds them on an Apple silicon Mac
  at no cost, with [uv](https://docs.astral.sh/uv/) installed (the first run downloads a model):

  ```sh
  uvx --from mlx-whisper mlx_whisper --model mlx-community/whisper-large-v3-turbo \
    --word-timestamps True --output-format json --output-name intro intro.wav
  python3 tools/whisper_lock.py intro.wav > lock.json      # one recording per clip; name them all
  ./film voice my_film lock.json intro
  ```

  Whisper writes what it heard, so read the words and correct names in the lock before you import. It also starts
  words early, most of all after a pause; `whisper_lock.py` moves those to where the sound begins, which needs a quiet
  recording. In our one test, words were then still 0.14 s early on average and 0.5 s at worst, against ElevenLabs' own
  times. So check each beat (step 7), and nudge one that leads too much: `voice.at(..)? + bloodshot.ms(150)`. ElevenLabs also sells
  [forced alignment](https://elevenlabs.io/docs/overview/capabilities/forced-alignment), which times a text you give it.
- **psychopomp.** Its `media.lock.json` already has this shape. It uses the same ElevenLabs endpoint; this
  tool's word reading is ported from it.
