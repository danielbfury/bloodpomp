# 3D objects

Everything is made in Blood code: no imported models, no pictures. There are three ways.

| Way | Looks like | Cost at 1080p60 | Take it when |
|---|---|---|---|
| **Dots**: `Pen.orb`, `Pen.form` | A body of light, see-through or not | about 30 ms a frame | It is abstract: a model, a cache, an index |
| **Solids**: `Model`, `Pen.solid` | A lit, solid object with real sides | about 15 to 30 ms a frame | It is a thing people know: a server, a coin |
| **Traced**: the engine's `Scene3D` | A photograph: glass, metal, soft shadow | 0.3 to 20 s a frame | One hero shot, with little else on the page |

The first two are drawn in the page: they stand among cards and wires, in rooms, behind or before other
things, packets light them, and they fade with the pen. A traced scene is one opaque picture behind the
whole page, with no light from packets and no motion blur.

**Use depth only where it says something**: what a thing is, that it has an inside (`apart`), that it turns
into something else (`morph`). Text, code, lists and charts stay flat. One or two objects per page.

Names below are as a film writes them. `pt` is `explain.pt` (a point on the page), `v3` is `bloodshot.v3`. In
`glide(t, from, 1100)` and `show`, `from` is a time and the last number is **milliseconds**, not a time.

## Dots

```blood
p.orb(mut stage, mut v, "agent", t, explain.Orb { x: 620.0, y: 265.0, pulse: explain.hit(t, asked) })

let cache = explain.Form.new([explain.Figure.Crate { w: 90.0, h: 90.0, d: 90.0, edges: 0.5 }, explain.Figure.Sheet { w: 210.0, h: 100.0 }], 420)   // once, in build_scene
p.form(mut stage, mut v, "cache", t, film.cache, explain.Stand { x: 650.0, y: 262.0, morph: explain.glide(t, opened, 1100), turn: explain.Turn { yaw: 0.3 * bloodshot.secs(t), pitch: 0.4 } })
```

- Draw an orb **after** the packets and bolts that hit it: it finds their landings and ripples by itself.
  Its wires end on `Orb.body()`; a form's on `film.cache.body(stand)`, which follows the turn and the morph.
- States: `pulse` (use `hit`), `hurt`, `shatter` (backwards: it assembles), `burst: explain.since(t, at)`
  (blows up; needs `shaders`, see [kit](kit.md)).
- All figures of a `Form` share its dots, so it can morph between any two. 300 to 700 dots; more is a fog.

## Solids

```blood
let server = explain.Model.server()          // once, in build_scene; keep it in the Film
p.solid(mut stage, mut v, "server", film.server, explain.Solid {
    x: 480.0, y: 270.0, size: 76.0, ink: .Some(explain.APP_FILL)
    turn: explain.Turn { yaw: -0.45 + 0.05 * std.f32.sin(0.9 * bloodshot.secs(t)), pitch: 0.36 }
    pulse: 0.5 * explain.hit(t, order.lands())
})
```

Ready: `block`, `ball`, `ring`, `coin`, `gear`, `database`, `server`, `laptop`, `cloud()?`. `size` is page points
to one unit; the models are 1.5 to 2.5 units across. `ink` recolors the parts that allow it. `pitch` 0.35 to
0.6 shows the top. `apart` pulls the parts out along their own directions. Take the end of a wire from
`film.server.body(solid)`, with the same `Solid` you draw: it is the silhouette of this frame. Draw the wire **before** the solid.

### A new one

A model is a list of parts. A part is a mesh, a skin, and a place. Units are yours; x is right, **y is up**,
z comes toward the viewer; build it about the middle (0, 0, 0). This is a mug:

```blood
priv fn mug() -> explain.Model {
    let m = explain.Model.new()
    // The cup: a side view turned about the y axis. (radius, height), from the bottom's middle, up the
    // outside, over the lip, down the inside.
    m.add(bloodshot.Mesh3D.lathe_profile([
        bloodshot.profile3d(0.0, -0.8), bloodshot.profile3d(0.55, -0.8), bloodshot.profile3d(0.62, -0.72)
        bloodshot.profile3d(0.62, 0.78), bloodshot.profile3d(0.56, 0.8), bloodshot.profile3d(0.52, 0.76)
        bloodshot.profile3d(0.52, -0.62), bloodshot.profile3d(0.0, -0.66)
    ], bloodshot.LatheOptions { segments: 32u32 }), explain.Skin { gloss: 0.6, tint: true })
    // The handle: a bent bar through points.
    m.add(explain.pipe([
        bloodshot.v3(0.60, 0.42, 0.0), bloodshot.v3(0.98, 0.40, 0.0), bloodshot.v3(1.05, 0.0, 0.0)
        bloodshot.v3(0.92, -0.35, 0.0), bloodshot.v3(0.60, -0.42, 0.0)
    ], 0.09), explain.Skin { gloss: 0.6, tint: true, out: .Some(bloodshot.v3(1.0, 0.0, 0.0)) })
    m
}
```

Then `let cup = mug()` in `build_scene`, a `priv cup: explain.Model` in `Film`, and `p.solid(..)` in `draw`. Build
it in small steps: one part, one still, the next part.

Meshes that suit it, `bloodshot.Mesh3D.` unless named otherwise:

| Mesh | For |
|---|---|
| `slab_segs(v3(w, h, d), round, segs)` | Boxes, plates, keys, screens. `segs` 1 or 2 |
| `lathe_profile(points, LatheOptions { segments })` | Anything turned: cans, bottles, wheels, coins |
| `icosphere(radius, detail)` | Balls and lamps; detail 2 or 3, for a small lamp 0 |
| `cylinder(radius, height, sides, true)` | Plain rods and posts, sharp at the rim |
| `explain.pipe(points, radius)` | Handles, cables, frames |
| `extrude_polygon(outline, holes, ExtrudeOptions { depth, bevel })` | A flat outline with a thickness: an arch, a gear, an arrow. See below |
| `bloodshot.mesh_torus(radius, thickness, 32, 10)` | Rings, lying flat |
| `bloodshot.sdf_mesh(..)?` | Soft joined blobs (see `Model.cloud`) |

An outline is a `Vec<bloodshot.Point2>` of `bloodshot.pt2(x, y)`, **counterclockwise** with y up; a hole goes
clockwise. It is thick along z, half to each side of 0. A mailbox's body, a box with a round top:

```blood
let edge: Vec<bloodshot.Point2> = [bloodshot.pt2(-0.7, -0.6), bloodshot.pt2(0.7, -0.6)]
for i in 0..33 { let a = 3.1415927 * i.to_f32() / 32.0; edge.push(bloodshot.pt2(0.7 * std.f32.cos(a), 0.2 + 0.7 * std.f32.sin(a))) }
m.add(bloodshot.Mesh3D.extrude_polygon(edge, [], bloodshot.ExtrudeOptions { depth: 1.8, bevel: 0.05 }), explain.Skin { gloss: 0.5, tint: true })
```

Lathes, cylinders and tori stand on the y axis. All but `pipe` and `extrude_polygon` outlines are built about
(0, 0, 0). A turn is about the part's own middle; turn first, then place. A positive `Turn.yaw` shows the right side
(+x), a positive `pitch` the top.

Place a part with `bloodshot.Transform3D.at(v3(x, y, z))`, with `.yaw(a)`, `.pitch(a)` or `.rotated_about(axis, a)` on it.

`Skin`: `ink`, `gloss` (0 chalk, 1 polished), `glow` (its own light), `tint` (`Solid.ink` recolors it), `on` and
`out`.
**Set `on` for whatever lies on a flat side**: a slot, a lamp, a button, a screen. It is the way that side
looks, such as `.Some(bloodshot.v3(0.0, 0.0, 1.0))` for the front. The part belongs to the last
part before it that has no `on`: add a body, then all that lies on it, then the next body.

**A part that moves** (a lid, a door, a flag) gets a `hinge`: a point and an axis. `Solid.swing` turns all such
parts of the model, so do not build one model per angle:

```blood
let right: Option<bloodshot.V3> = .Some(bloodshot.v3(1.0, 0.0, 0.0))       // a `.Some` in a `let` needs its type
m.add(bloodshot.Mesh3D.slab_segs(bloodshot.v3(0.06, 0.7, 0.1), 0.02, 1), explain.Skin { ink: explain.RED, out: right, hinge: .Some((bloodshot.v3(0.7, 0.0, 0.0), bloodshot.v3(1.0, 0.0, 0.0))) }, bloodshot.Transform3D.at(bloodshot.v3(0.7, 0.3, 0.0)))
// in draw: Solid { swing: 1.57 * (1.0 - explain.glide(t, mail.lands(), 550)), .. }
```

Rules that save time:

- **Parts are sorted by depth, not tested per pixel**, so two parts that run through each other show wrong
  pieces. For whatever stands out from another part (handle, foot, antenna, knob), set `out` to the way it
  stands out, as the mug's handle does; it may then touch or run in. A rod right through a box: two rods, one
  `out` each way.
- **Few triangles.** A frame holds 4,096 in all, and about half of a model's face away. `m.triangles()`
  tells; keep one under 1,500. Halve `segments` before you cut detail.
- **Large flat sides need no more triangles, round ones do**: 24 to 32 segments for a can.
- **Turn it a little, always.** A slow `yaw` shows that it is solid. A full spin only for a coin or a gear.
- Stills at three yaws, one from behind, show what is missing. `apart: 0.6` shows a part in the wrong place.

## Traced

`films/objects` has a gold knot and a glass jar in its last second and a half. The engine's own notes are
`.engine/bloodshot/skills/bloodshot/references/` `geometry.md`, `materials.md`, `lighting.md`, `rendering.md`.

- One camera and one `stage.scene3d.begin(..)` a frame. The root must paint **no** background then, or it hides it.
- 32 samples, 4 bounces and `denoise_passes: 2` do for most shots; 64 and 6 for a close look at glass.
- Put it in its own section with a cut before it, and list that time in `Scene.cuts`.
- **Render three frames and count before you plan more.** On an M1 Pro, a scene whose floor fills the
  frame took 7 s a frame at 32 samples and 4 bounces, and 19 s at 64 and 6: a second of film is 7 to 19 minutes.
  Small objects on black take 0.3 s. Fewer triangles or lights hardly help; samples, bounces and covered
  pixels count.
- A traced copy of the orb took 11 times as long as the dots, and looked less like it.
