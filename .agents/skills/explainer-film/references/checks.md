# Checks

Do these in order. Each is far cheaper than the next.

1. **`./film verify my_film`** reads every frame on the CPU in about a second, after a build of 10 to
   80 s. Aim for `CLEAN`. For the list of findings with frame numbers:
   `./film verify my_film --json | python3 tools/findings.py 12`.
2. **Stills**: `./film stills my_film out/my_film --at f0,f120,f138`. Frame = seconds x 60. Take one
   settled frame per beat, and three or more inside every morph, dive and draw-on.
   `python3 tools/sheet.py out/sheet.png 3 out/my_film/*.png` (needs Pillow) makes a contact sheet to
   find the bad ones; then open those at full size.
3. **A short range** over the busiest move: `./film render my_film out/bit.mp4 --from f600 --to f780`.
4. **The full render**: `./film render my_film out/my_film.mp4`. Expect 35 to 140 frames a second on an
   M-series Mac. Then `ffprobe` it (1920x1080, 60 fps, right length, one audio stream) and measure
   loudness.

Look for: a label touching a line, an arrow that starts or ends in the wrong place, a mark that outlives its line, two
things moving at once, a result before its cause, a room showing while its layer is still opaque.
Stills cannot prove that motion or sound is good; say so if nobody watched it.

## What findings mean

A finding names a frame, not a piece. To see what changed there, compare
`./film run my_film --dump-layout f1394 --json` with the next frame. The `audit` part of `--lint --json`
also counts `word_collisions`, which `verify` lets pass; look at those frames.

| Finding | Usual cause and fix |
|---|---|
| A packet lands and its box stays dark (no finding: look 0.15 s after `lands()`) | The wire ends more than 8 pt from the edge, or box and wire are on different planes |
| `pop-in`, `pop-out` | Something appears at full strength. Fade it with `show`, on a pen from `faded` |
| `jump`, `blur_strobe_risk` during a dive | The dive is not in `Scene.whips` |
| `contrast_low` | `MUTED` is for lines; use `QUIET` for words |
| Off-page box named `lost_<key>_short` | A bolt starts or ends at a `spot` just short of a box. Give it the `body` of that box |
| `clip`, off-page box named `lost_...` | A piece dropped strokes or an icon name is not loaded |
| `overflow`, `clip` | Text or box past the page. Move it, or shorten it |
| `gpu_cap_exceeded` | Too many strokes or triangles in one frame. Fewer dots or branches, or not at the same time |
| `oscillation`, `text_subpixel_jiggle` in a `shaken` page or a rolling number | Meant to be. List the time in `Scene.whips`, and look at stills there yourself |
| `contrast_low` where paper or a solid passes behind words | The check ignores what covers what. Move one of them |
| `pop-out` at a hard cut | List the time in `Scene.cuts` |
| `text_jitter` | Text scaled by hand each frame. Draw it inside `Camera.open`, which scales a layer |
| `audio_gate` | Too quiet or clipping. A silent film should have `audio: []`, not lone cues |

## Traps

- **256 strokes.** A canvas silently drops strokes past 256; dashes and waves use them quickly.
  `Pen.line` and `explain.paint` split the work. A frame as a whole has 4,096.
- **Linear light.** Alpha 0.35 looks like 65 %. Use opaque colors and `explain.DIM` for unlit things.
- **Layers cover everything outside them.** Draw header, tag and footer after the last `close`; they
  stay visible because nothing in a room reaches them. Icons draw above every box in their group.
- **Effects from the graphics card are invisible to `verify`.** Look at stills of each.
- **Never call `v.tris` yourself.** The engine then draws the triangles in every layer. Use `explain.faces`,
  `Pen.solid` or `Pen.slab`.
- **Every `open` needs its `close`**, even when the group is invisible.
- **One film is built at a time.** `./film` copies the kit and that film into the clone. Edit files here,
  never in `.engine`.
- **Blood**: no `/* */` comments; a parameter you only read must be cloned to be stored (`xs.clone()`);
  a list for a struct field may need its type (`let feet: Vec<explain.Foot> = [...]`); constants outside
  `build_scene` need a type; in a string, `$name` and `${expr}` interpolate, so write `\$` for a dollar.
