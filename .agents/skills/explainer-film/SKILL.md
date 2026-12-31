---
name: explainer-film
description: Make narrated code and architecture explainer films in the house style (dark page, morphing code, rooms the camera dives into, charts, effects, 3D objects made in code) with Bloodshot and this repository's Blood kit. Use when asked to script, time, build, check or render an explainer about code, a refactor, a design pattern or a system; to make a 3D object in code for such a film; or to turn existing narration into one.
---

# Explainer films

A film here is one quiet dark page on which **the thing being said is the thing that is lit**. Code
changes by word, a system is a few boxes, and the camera flies into a box to show what is inside.

This skill covers the style, the kit and the order of work. The engine has its own skill at
`.engine/bloodshot/skills/bloodshot/SKILL.md` (after setup): read it only when you need something the
kit lacks. The Blood language itself is in
`.engine/bloodshot/.toolchain/*/bin/share/skill/references/language.md`.

`./film` is in the repository root: the folder that holds `film`, `kit/` and `films/`. If you reached
this skill through a link, resolve the link first. Run everything from that root.

## Order of work

1. **Set up once.** `./film setup`, then `./film verify rooms` should end in `CLEAN`.
2. **Script.** One idea per clip, 5 to 25 s each. For each sentence write down what is lit or moves.
   A sentence with nothing to show gets cut or gets a picture. See [style](references/style.md).
3. **Narration.** It is made outside Bloodshot, which has no speech. You need an audio file per clip and
   the time of every word. `./film narrate` makes both with ElevenLabs; `./film voice` imports
   any other recording. See [narration](references/narration.md).
   Never pay for new speech (`--pay`) without being asked to.
4. **Beats.** `./film new my_film`, then write `build_scene`: place the clips, and take every time from
   `voice.at("clip", "phrase")?`. Typed-in times rot when a clip changes.
5. **Picture.** Draw from the kit: [every piece and when to use it](references/kit.md). Copy the nearest
   example: `films/csharp_change` (code), `films/rooms` (diagram, dives), `films/code_walk` (long,
   narrated), `films/abstraction` (a whole chapter: icons, a zoom into code, a dip), `films/showroom` (one page
   for every other piece: orb, effects, charts, lists, changes of section), `films/objects` (solids, a traced shot).
   For something with a body, or a 3D object the kit lacks: [3D objects](references/objects.md).
6. **Check, cheapest first.** `verify`, then stills at each beat and in the middle of each move, looked
   at full size, then a short range, then the full render. See [checks](references/checks.md).

## The five rules people break

- **Say it, then light it, at the same instant.** Marks land on the spoken word, not at the start of
  the clip.
- **One thing moves at a time.** Hold still while the viewer reads.
- **Cause before effect.** Start a result at `packet.lands()` or `visit.arrived()`, never earlier.
- **Colors are opaque literals from `explain.*`.** Opacity blends in linear light, so 0.13 reads as
  about 40 %. Do not copy an alpha from a design tool.
- **Lines go through `Pen.line` or `explain.paint`.** One canvas keeps 256 strokes and silently drops
  the rest.
