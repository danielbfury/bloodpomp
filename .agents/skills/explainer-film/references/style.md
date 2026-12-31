# Style

## The page

960 x 540 points, rendered at 1920 x 1080. Pixel positions from a 1080p frame halve.

| Piece | Where |
|---|---|
| `header`: gold topic, white title | top left, y 48 |
| `tag`: chip naming the current place | top right |
| Picture | x 70 to 890, y 75 to 475 |
| `footer` or `caption`: one short line | bottom left, y 502 |

Frame 0 already shows the header and the main object; never open on black. Keep a real gap (6 pt or
more) between a label and any line. Text is Commit Mono: 14 pt for page text and big code, 12 for cards and
long code, 11 at the least.

## Color means something

| Color | Meaning |
|---|---|
| `AMBER` / `Tone.Accent` | follow this: the row bar, the word that matters |
| `BLUE` / `Tone.Request` | being talked about now; packets |
| `RED` / `Tone.Error` | wrong, removed |
| `GREEN` / `Tone.Success` | right, added |
| `APP_*` blue, `DOMAIN_*` green, `INFRA_*` gray | the three layers of a clean architecture |

One accent at a time. Nothing glows at rest.

## Pacing

- A clip starts about 0.6 s after its picture starts to change, and leaves 1.2 to 1.8 s after its last
  word. The next picture change comes in that gap.
- Light a row on the word that names it. Hold each code state until every row the narrator needs has
  had its turn: 2.5 to 3.5 s for a line of 6 to 9 words.
- Do not change code while explaining it. Finish, dim nothing, breathe, then change.
- Stagger things that arrive together by about 120 ms, or put each on its own word.
- If the voice runs ahead of the picture, split the clip at a pause (`place_part`); do not speed up
  the picture.
- Dives take 2.3 s. Start one on "zoom into" or "look inside", and let nothing else move meanwhile.
- Lines leave a box at the middle of a side and run straight or turn square corners (`bend: 8.0`).
  A slanted wire looks accidental.
- One quiet sound per landing at most, and none is fine.

## Words

Plain spoken English in full sentences, with real names and numbers. No slogans, no "it's not X, it's
Y", no em dashes. Name a thing the same way in speech, code and labels. On-screen notes are a few
words, lower case: `any IPayment will do`. A footer says what the narrator does not: what to look at,
or a fact about the sample.

## Shape

Show the problem, make the change in the same place, then show what got better. For a system: the whole
first, then dive into one room at a time, and come back out to say what it means.
