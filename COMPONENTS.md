# Components

Every component and effect of psychopomp, and where it is here. **Kit**: the call in `kit/` (namespace
`explain`). **Engine**: Bloodshot has it, use that. **Out**: not here, with the reason.
`films/showroom` shows them moving, one page each.

## Things on the page

| psychopomp | What for | Here |
|---|---|---|
| orb | Something that thinks or decides: a model, an agent | Kit `Pen.orb` |
| form (sphere, box, plane, lattice, cylinder, torus, helix, knot) | An abstract thing made of dots, that can turn into another | Kit `Pen.form` |
| (none) | A real object: server, database, laptop, gear, coin | Kit `Pen.solid`, meshes in code |
| card, shape | A part of a system | Kit `Pen.card`, `Pen.box`, `Pen.app_window`; free shapes: engine `draw_svg` |
| beam, path | A wire | Kit `Pen.line`; `curve` for a bent one |
| beam and path `flow`, `surge` | Steady traffic | Kit `Pen.flow` (a surge: raise `speed`) |
| `disconnect` | A wire that breaks | Kit `Pen.snapped` |
| packet, `send`, `relay`, `land` | A message | Kit `Pen.packet` |
| icon | A kind of thing | Kit `Pen.icon` |
| ring, `ring_timer`, `halo` | A timer, a ripple that says "here" | Kit `Pen.hoop` |
| label, text, typewriter text | Words | Kit `Pen.text`, `typed` |
| `swap_status`, `swap_labels` | One word gives way to the next | Kit `Pen.saying` |
| backdrop, paint fills | A ground | Engine: backgrounds and gradients. The house page is black |
| title card | An opening title | Kit `Pen.text`, large |
| kinetic type | Display type that moves by letter | Engine: `Stage.kinetic_text` and its kin |
| art | SVG that draws or morphs | Engine: `draw_svg`, `trim_path`; morphing out: no use yet |
| image, video, footage | Pictures and clips | Engine: `Scene.images`, video plates |
| group, clip mattes | Move or cut several things as one | Kit `Camera.open`, `Pen.cut`; shaped mattes: engine `LayerEffect.mask` |
| custom shader layer | A picture from a shader | Engine: `Scene.shaders`; `kit/fire.blood` shows how |

## Light and force

| psychopomp | What for | Here |
|---|---|---|
| surface response | A message lands on an orb or a shield | Kit: orb and shield do it by themselves |
| orb burst, pressure wave | It fails, badly | Kit `Orb.burst`, `Pen.wave` |
| shatter | It comes apart, or together | Kit `Orb.shatter`, `Stand.shatter` |
| bolt, lightning, `zap`, `hum` | An attack, a fault, a live link | Kit `Pen.bolt` |
| charge crackle | Under strain | Kit `Pen.crackle` |
| shield | Protected | Kit `Pen.shield` |
| dissolve, materialize | Deleted for good; run `age` backwards to bring it in | Kit `Pen.burn` |
| scan | Being read or checked | Kit `Pen.scan` |
| glitch | Wrong for a moment | Kit `Pen.glitch` |
| card `cool`, `damage`, `cut`, `ghost` | Other ways to delete a card | Out: `burn`, `glitch` and a dashed box say the same |
| rewind | Back in time | Kit `Pen.rewind`, `backwards` |
| confetti | Done | Kit `Pen.confetti` |
| bloom, grain, vignette, chroma, exposure | Look of the whole frame | Engine: `Scene` film looks. The house page has none |
| `hit`, `glide`, `ease`, `bounce`, `connect` | Motion | Kit `hit`, `glide`, `show`, `draw_on`, `track`; springs: engine |

## Marks, notes and words

| psychopomp | What for | Here |
|---|---|---|
| spinner, effect task | Running, then done, failed or skipped | Kit `Pen.spinner` |
| rolling number, readout | A value that changes | Kit `Pen.number` |
| meter | How full, how much time is left | Kit `Pen.dial`, `Pen.level` |
| callout | A note tied to a point | Kit `Pen.callout`; on code `Code.note` |
| hover card | A type or a doc comment | Kit `Pen.hover` |
| diagnostic, underline | This part of the code | Kit `Code.underline`; gutter icon out |
| lens (loupe) | Look closer | Kit `Pen.loupe` |
| pointer | A person clicks | Kit `Pen.mouse` |
| cursor, selection | Editing in code | Out: `typed` and code states show edits |
| lower third | Who speaks | Kit `Pen.name_line` |
| subtitles | Watched without sound | Kit `Subtitles`, `Voice.spoken` |
| caption, header, chip, footer | The page's own words | Kit `Pen.caption`, `header`, `tag`, `footer` |
| glass chip | Words over a busy ground | Out: refraction costs a pass and the page is black. `Callout.chip` |

## Code, lists and data

| psychopomp | What for | Here |
|---|---|---|
| editor, stepped diff, line marks, inline reveal | Code that changes | Kit `Code` |
| terminal | Commands and what they say | Kit `Pen.terminal` |
| checklist | Steps that run | Kit `Pen.checklist` |
| changed files | A pull request | Kit `Pen.changed_files` |
| tree | JSON and other nested data | Kit `Pen.tree` |
| chat | People or agents talk | Kit `Pen.chat`; reactions and composer out |
| sequence | Who calls whom, in order | Kit `Pen.sequence`; notes: `callout` |
| bars | Before and after | Kit `Pen.bars` |
| plot, axis | A curve | Kit `Pen.plot` |
| lanes | What runs when | Kit `Pen.lanes`; keys and sparklines out |
| keyed grid, value token | Sets and products, for data modelling | Out: large, and no film here needs it |
| rune surfaces | Notes and diffs from the Rune app | Out: needs the app's renderer |
| lipsync, sprite sheet | Talking heads | Out: the engine has characters of its own |
| prototypes (typeset, collection, connector, rich text, header, Venn) | Trials | Out: psychopomp calls them provisional |

## Camera and changes of section

| psychopomp | What for | Here |
|---|---|---|
| pan, push, pull back, frame, establish | Look here | Kit `Camera.glide`, `Camera.dive`, `Room` |
| jolt, kick, punch, handheld | A blow; a held camera | Kit `shaken` |
| orbit, roll, dolly zoom, focus, whip, follow | A film camera in space | Engine: `Scene.camera`, `Camera3D`. Out of the kit: flat pages do not need it |
| cut, crossfade | Next | Kit: a `Swap` by `How.Fade`, or none |
| dip, zoom | Next chapter; into a box | Kit `Dip`, `Into` |
| push, slide, whip, wipe, iris, flip, cube, flash | See [the kit guide](.agents/skills/explainer-film/references/kit.md) | Kit `Swap` |
| glitch cut | A cut that breaks | Kit: `Pen.glitch` over the whole page, on a cut |
| match, match round | One box becomes another | Out: `Into` and a box that moves do it |
| ink, light leak | Film looks | Out: they do not suit a flat page |
| J cut, L cut | Sound leads or trails the picture | `Sound` places clips freely, so just place them so |
