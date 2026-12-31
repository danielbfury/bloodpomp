# bloodpomp

A skill and a small kit for making explainer films about code and architecture with
[Bloodshot](https://github.com/anomalyco/bloodshot): code that changes word by word, diagrams, and a
camera that flies into rooms.

- `.agents/skills/explainer-film/` is the skill: style, order of work, kit guide, checks.
- `kit/` is the Blood kit (namespace `explain`), with its font and icons.
- `films/` holds the examples: `csharp_change`, `rooms`, `code_walk`, `abstraction`, `objects` (3D objects made in
  code) and `showroom` (every other component, one page each).
- `COMPONENTS.md` lists every component of psychopomp and what stands for it here.
- `./film` builds, checks and renders. It works on a clone of Bloodshot in `.engine/`, unmodified and
  pinned to `db32b92e` with Blood 0.0.23.

## Setup

You need an Apple silicon Mac with macOS 15 or later, Xcode Command Line Tools, Python 3 and `ffmpeg`.
Contact sheets also need Pillow.

```sh
git clone https://github.com/danielbfury/bloodpomp && cd bloodpomp
./film setup            # clones the engine and installs its Blood inside .engine/
./film verify rooms     # ends in CLEAN
./film render rooms out/rooms.mp4
```

Nothing is installed outside this folder. `./film` alone lists the commands.

## Use the skill

Agents that read `.agents/skills` or `.claude/skills` find it when they work in this repository. To have
it everywhere, link it into your agent's skill folder, for example:

```sh
ln -s "$PWD/.agents/skills/explainer-film" ~/.claude/skills/explainer-film
```

Then ask for a film: "Make a 30 second film that shows why Checkout should ask for an IPayment."

## Narration

Bloodshot does not make speech. `./film narrate` makes it with ElevenLabs (paid, with your own key; it
sends nothing until you add `--pay`), and `./film voice` imports any other recording that has word times.
The film then takes its beats from the spoken words. The
[narration guide](.agents/skills/explainer-film/references/narration.md) goes from script to synced film.
Narration lands in `films/<name>/voice/`, which git ignores. `code_walk` renders silent
without its narration; `abstraction` takes its beats from the words and does not build without it.

## Licenses

MIT, see [LICENSE](LICENSE). The font, icons and ported work have their own: see [NOTICES.md](NOTICES.md).
