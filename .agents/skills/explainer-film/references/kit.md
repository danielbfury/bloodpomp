# The kit

Source: `kit/*.blood`, namespace `explain`. Every public item has a `///` comment; list them with
`grep -n '^pub ' kit/*.blood`. Times are `u64` nanoseconds: write `bloodshot.ms(300)`. Lengths called
`dur` in `show` and `glide`, and `fly_ms`, are **plain milliseconds**: `glide(t, start, 600)`. A time there makes
a move so slow that nothing seems to happen, and the compiler cannot tell.

Everything draws through a **pen**, which carries place, scale and opacity. `explain.Pen {}` is the
page. The camera and rooms hand out others. The same call draws on the page or deep in a room.

```blood
let p = page.faded(explain.show(t, at)).moved(0.0, 8.0 * (1.0 - explain.show(t, at, 450)))
```

Keys (`"editor"`, `"wire"`) must be unique in a frame.

## Which piece

| To show | Use |
|---|---|
| Code, still or changing | `explain.Code` + `page.code` in `page.window` |
| A word or range in code | `code.underline`; `code.note` adds a chip with a few words |
| Which lines are being discussed | `code.light_on`, plus `code.bar = true` for the gold bar |
| A thing in a system | `Pen.card` (on a colored fill set `note_ink: explain.PAPER`); `Pen.box` for anything with its own contents |
| A boundary, or something not built yet | `BoxLook { dashed: true }` |
| Dependency or call | `Pen.line` with `arrow: true`; animate `drawn` 0 to 1 |
| A message or data moving | `Pen.packet` along the same points, with the same `bend`; it lights both boxes itself (see Packets) |
| A kind of thing | `Pen.icon`: files in `kit/icons`; more from phosphoricons.com (regular, MIT) |
| This box, now | `BoxLook.glow`, driven by `explain.hit(t, at)`; 0.4 is plenty for a large box |
| Words that get typed | `explain.typed`; `header(.., t, type_at)` and `footer` do it themselves |
| What is inside a thing | a dive: `Camera`, `Room`, `Visit` |
| A line or rim that draws itself | `drawn: explain.draw_on(t, at, 700)` |
| Fade in, travel | `explain.show` (eases out), `explain.glide` (soft at both ends), `explain.during` |

And past the basics. Each has a page of its own in `films/showroom`; copy from `space.blood` and `words.blood`.

| To show | Use |
|---|---|
| Something that thinks: a model, an agent | `Pen.orb` ([3D objects](objects.md)) |
| An abstract thing with a body, or one that turns into another | `Pen.form` |
| A thing people know: server, database, laptop, coin | `Pen.solid` |
| An attack, a fault | `Pen.bolt` from one `Body` to another; `hum` holds it on; `Pen.crackle` for a box under strain |
| Protected | `Pen.shield` round it; end the wire on its edge |
| Read or checked, wrong for a moment, deleted for good | `Pen.scan`, `Pen.glitch`, `Pen.burn` |
| It fails badly; back in time | `Orb.burst` with `Pen.wave` and `shaken`; `Pen.rewind` with `backwards` |
| Steady traffic; a bent wire; a wire that breaks | `Pen.flow`; `curve(a, b)`; `Pen.snapped` |
| A note tied to a point | `Pen.callout` (on code: `Code.note`) |
| A type or a doc comment | `Pen.hover` |
| Look closer | `Pen.loupe` |
| Running, done, failed, skipped | `Pen.spinner`; a list of them: `Pen.checklist` |
| A state in words, a value | `Pen.saying`, `Pen.number` (it rolls; feed it `track`) |
| How full, how much time is left | `Pen.dial`, `Pen.level`, `Pen.hoop` with `drawn` |
| Someone clicks | `Pen.mouse` |
| Commands, a pull request, JSON, a talk, calls in order | `Pen.terminal`, `changed_files`, `tree`, `chat`, `sequence` |
| Before and after, a curve, what runs when | `Pen.bars`, `plot`, `lanes` |
| Success, at most once in a film | `Pen.confetti`, beside words, not over them |
| Who speaks; watched without sound | `Pen.name_line`; `Subtitles.new(voice.spoken())` with `Pen.subtitles` |
| The next section | `Swap` (below), `Into`, `Dip` |

Every psychopomp component, and what stands for it here: `COMPONENTS.md` in the repository root.

## Packets

```blood
let order = explain.Packet { at: said, fly_ms: 700, bend: 8.0 }   // light gathers for 340 ms, then it flies
page.line(mut v, "wire", wire, explain.LineLook { arrow: true, bend: 8.0 })
page.packet(mut stage, mut v, "order", t, wire, order)
let next = explain.Packet { at: order.lands() + bloodshot.ms(120) }  // on from there
```

- The box it leaves glows around the point where the wire starts and cools over 2 s. The box it reaches
  floods from the point of contact, over 1.2 s, while its whole rim flashes toward white and fades in
  0.8 s. For a quiet landing: `Packet { flash: false, .. }`, which keeps the flood. Nothing to wire up, in any draw order, for every
  `Pen.box` and `Pen.card` with a rim, on the page and in rooms.
- **Do not type the ends of a wire.** Take them from what it joins, and they sit on the rims at any size:

  ```blood
  let wire = explain.wire(explain.body(SHOP), explain.body(BANK))            // straight if they face, else a soft S
  let bent = [explain.body(SHOP).right(), explain.pt(430.0, 260.0), explain.pt(430.0, 290.0), explain.body(BANK).left(30.0)]
  p.bolt(mut stage, mut v, "zap", t, explain.body(SHOP), film.orb.body(), explain.Bolt { at: said })
  ```

  `explain.body(rect)`, `Card.body()`, `Orb.body()`, `Shield.body()`, `film.form.body(stand)` and
  `film.model.body(solid)` give a `Body`; it has `left`, `right`, `top`, `bottom` (each with an offset along the side) and `aimed`,
  which sets two lines apart. For a box or solid that moves, make the body from this frame's rect or `Solid`, each frame.
- No gap at either end, also not before an arrow. A wire that ends more than 8 pt off lights nothing: the light only grazes the
  rim. A box that holds the end of the wire deep inside stays dark, so a group around a card is safe.
- Boxes and packet must be on the same plane: both on the page's pen, or both from `Camera.open`, or
  both in one room. Light does not pass from the page into a room.
- Do not add a flash of your own at `lands()`; the hit would read as two.
- `packet(.., k, "Pay(50)", said)` carries words above the dot. Where they would cross a label on the wire,
  fade that label, or lower `said`.
- Draw the target box after the packet if the dot should go behind it.

## Code

```blood
let code = explain.Code.new(explain.CodeSpec {
    lang: explain.Lang.CSharp
    states: [BEFORE, AFTER]                  // whole files as plain text; four-space indents
    steps: [explain.Step { at: change }]     // one fewer than states
    x: 139.0, y: 142.0                       // column 0, middle of row 0
    size: 14.0, row: 22.0                    // or 12 and 17 for more than 14 lines
    left: 107.0, right: 853.0                // the window's sides; washes and the bar span these
    bottom: 442.0                            // the window's bottom edge
})?
code.light_on(said, ["order.Total <= 0"])?   // rows holding this text; the rest dims
code.light(later, [])                        // light everything
let total = code.find(said, "decimal Total")?   // a Span, in the state shown at `said`
code.underline(said, until, total)
code.note(said, until, total, ["", "positive", " or it throws"])  // every second piece is colored
```

- Lines and words are matched between states for you. Shared words slide; the rest fades. If a step is
  a new file rather than an edit, set `swap: true`. `plus: false` leaves out the green wash and `+`.
- To write code as it is explained, make each state the code so far.
- `find` takes the first match. To pick another, say what comes before it: `"class @@Order"` is
  the `Order` after `class `.
- A step lights every row again. Marks belong to the state they were found in and are gone by the next
  step, whatever their `until`.
- `Code.new` fails if any state is too wide or too long for the window.
- Columns: `(853 - 139) / (0.6 * size)`, so 85 characters at 14 pt. Rows at 22 pt: 15 in a full window.
- In a room or on a moving pen, call `.code` on that pen; its coordinates are then the room's.

## Rooms and dives

A room lies behind a layer (a box in the world) and is written in page points, as if it were the page.
Flying forward grows the layer until it dissolves and the room is life size.

```blood
let shop = explain.Room { x: 580.0, y: 270.0 }     // center of the layer's box
let deeper = shop.inner(670.0, 260.0)              // center of a box in the shop's room
let camera = explain.Camera {}
let visit = camera.dive(shop, at)                  // at rest at visit.arrived()
visit = camera.surface(visit, later)               // back out; at rest at visit.back()
```

Draw in groups, back to front, each opened and closed, and the page's own header last:

```blood
let around = film.camera.open(mut stage, v, t, film.visit.outside(t))   // all but the layer
...
explain.close(mut stage, v)
let skin = film.camera.open(mut stage, v, t, film.visit.layer(t))       // the box it flies through
...
explain.close(mut stage, v)
let room = film.shop.open(film.camera, mut stage, v, t, film.visit.room(t))
room.walls(mut stage, mut v, "room", explain.DOMAIN_ROOM, 1)            // 1: the middle layer
...
explain.close(mut stage, v)
page.header(...)
```

- Leave the room empty but for its walls until `visit.arrived()`, then bring things in with `show`.
  Contents drawn earlier shine through the layer's name while it dissolves.
- Change the footer at `visit.enter`, so it never describes the place just left.
- Put `whips: [visit.passing()]` in the `Scene` (and `passing_back()` if you come out). The camera
  goes through the layer too fast for `verify`, on purpose.
- Fade a group with `open`'s last argument, not piece by piece.
- `Camera.glide(at, dur_ms, explain.Cam.at_scale(x, y, 1.4))` pushes in without a dive.
- To come out of a nested room, surface to its parent: `camera.surface(v, at, shop.cam())`.

## Effects

Shield, scan, burn, glitch, blast, wave, rewind and loupe are painted by the graphics card. **Put
`shaders: explain.shaders()?` in the `Scene`**, or it refuses to draw them.

- They paint over what is already drawn **in their group**, so draw them after the thing they belong to. A card
  drawn later in the same group does not cover them.
- Those that bend the picture (`glitch`, `wave`, `rewind`, `loupe`) change their own group only. With no layers on
  the page, call them last. To bend a page made of layers, open one more with `explain.on_top` and call them there.
- A burn ends in nothing: fade the card out under it in the last 0.25 s before `age` 1.1, and draw it no more.
- For a rewind, draw the scene at `explain.backwards(t, at, from, to)` and the tape at the real `t`.
- A frame holds 4,096 strokes. An orb takes 1,100 to 2,500 of them, a bolt about 1,000: one orb and one bolt at a
  time, not an orb and two bolts. `verify` says `gpu_cap_exceeded`.
- An effect is a word, not a decoration: one in a scene, and each means one thing for the whole film.

## The next section, without a dive

```blood
let cut = explain.Swap { at: later, how: explain.How.Push }      // 700 ms; `way`, `ms`; an iris opens at `x`, `y`
if t < cut.done() { let p = cut.leave(mut stage, mut v, t); film.one(p, mut stage, mut v, t); explain.close(mut stage, v) }
if t >= cut.at { let p = cut.enter(mut stage, mut v, t); film.two(p, mut stage, mut v, t); explain.close(mut stage, v) }
```

| `How` | Says |
|---|---|
| `Fade` | Next. The one to use when in doubt |
| `Push` | The next thing in a row; `way: Up` for one level down |
| `Slide` | A new sheet on top; the old one is still there |
| `Whip` | Meanwhile, elsewhere |
| `Wipe` | Before and after, in the same place |
| `Iris` | Out of this point |
| `Flip` | The other side of the same thing |
| `Cube` | The next face of one thing |
| `Flash` | A cut on a hit. Call `cut.flash(..)` after both sections; fade words above it by `glare` |

- Use one or two kinds in a film, each for one meaning.
- Layers do not nest: a section must not open layers (camera, `shaken`, `on_top`) while the change runs.
- Both sections are drawn during the change, so their keys must differ.
- Put `Span.new(cut.at, cut.done() + ms(50))` in `Scene.whips`.

## Several sections in one film

`films/abstraction` joins a diagram, a code walk and the diagram again.

```blood
let into = explain.Into { at: CODE, dur: bloodshot.ms(1150), focus: card }   // zoom in through a box...
let story = explain.Camera { exit: .Some(into) }                             // ...with the scene's camera
let dip = explain.Dip { at: outro, dur_ms: 700 }                             // or a dip through black
```

- Zoom: draw the old section while `t < into.done()`; its header and footer go between `into.open` and
  `close`, the new section between `into.enter` and `close`.
- Dip: pass `dip.alpha(t)` to `Camera.open` and `explain.fade_page`; swap sections at half its length.
- Put each section in its own `v.stack("name", ..)`: both have a header, and keys must be unique.
- A zoom is drawn as a few still sizes so that words stay sharp. Push `camera.redraws()` and
  `into.redraws()` onto `Scene.whips`, or `verify` reports each change of size.
- To share a section with another film, link its file: `films/abstraction/walk.blood` points at
  `films/code_walk`. It then needs a `load`, a `draw(pen, .., t, ..)` and no clock of its own.

## Page and sound

`header`, `tag`, `footer(t, feet)`, `caption(t, caps)`, `window(key, rect, file)` (`quiet: true` on a page that is all code). A `Foot` types itself
in at its time and stays until the next; `more: [..]` colors every other piece. `Sound` holds narration and cues: see
[narration](narration.md).
