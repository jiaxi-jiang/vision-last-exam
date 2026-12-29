# Decoding Every Jump Element of Five Figure-Skating Free Skates from Silent Video

The 30 silent clips show the jump elements of five senior singles free skates from international competitions. For every clip, list the jumps it contains in the order they are performed, giving each jump's type and number of revolutions.

## About the clips

- There are five programs, `p1` … `p5`. Each was skated by a different skater, and each has exactly six jump elements.
- Clip `pN/eK.mp4` contains the K-th jump element of program N. The six clips of a program are in performance order.
- The clips are short segments cut from the continuous broadcast of each program. Everything between the jump elements has been removed, including spins, step sequences, choreographic sequences and the gaps between elements.
- Each clip contains one complete jump element. It starts in the approach, a few seconds before the first take-off, and ends shortly after the landing of the element's last jump.
- A jump element is a solo jump, a jump combination or a jump sequence of up to four jumps.
- Inside a clip, every jump with one revolution or more belongs to that clip's element. Moves of less than one revolution are never part of the answer: hops, waltz jumps, split or ballet leaps, steps, turns and spirals.
- The footage is the live broadcast camera feed of the competition, not replays.
  - The camera pans, zooms and sometimes cuts to another camera.
  - The frame rate is 25 fps, the broadcast's native frame rate. The 30 fps upload was converted back by removing its duplicated frames.
  - The picture is 1280×720 H.264, with no audio.
- Broadcast graphics are hidden by two black rectangles, in 1280×720 pixel coordinates `[x, y, width, height]`: `[0, 0, 373, 180]` at the top left and `[1107, 613, 147, 73]` at the bottom right. Text on the rink boards and in the arena is part of the scene.
- The skater's rotation direction is not given.

## Jump codes

Each jump is written as one string: the number of revolutions (`1`–`4`) followed by the jump type.

| Type | Code | Take-off (for a counter-clockwise skater; mirror for clockwise) |
|---|---|---|
| Toe loop | `T` | back outside edge of the right foot, assisted by the left toe pick |
| Salchow | `S` | back inside edge of the left foot, no toe pick |
| Loop | `Lo` | back outside edge of the right foot, no toe pick |
| Flip | `F` | back inside edge of the left foot, assisted by the right toe pick |
| Lutz | `Lz` | back outside edge of the left foot, assisted by the right toe pick |
| Axel | `A` | forward outside edge of the left foot |

- All of these jumps land on the back outside edge of the right foot (for a counter-clockwise skater).
- The Axel takes off forward, so it has an extra half revolution: `1A` = 1½ revolutions, `2A` = 2½, `3A` = 3½, `4A` = 4½.
- `1Eu` is the Euler (half loop): one revolution from a back outside edge, landing on the back inside edge of the other foot. It appears only between two other jumps of the same element, never as an element on its own.
- Allowed codes are the 25 strings `1T 2T 3T 4T 1S 2S 3S 4S 1Lo 2Lo 3Lo 4Lo 1F 2F 3F 4F 1Lz 2Lz 3Lz 4Lz 1A 2A 3A 4A 1Eu`.

## Ground truth

- The ground truth is the technical panel's official call for each element, from the competition's published judges' details.
- Calls are copied as printed, with two changes: the Euler, printed `Eu`, is written `1Eu`; and the combination, sequence and bonus markers (`+`, `SEQ`, `x`) are dropped.
- Only clean calls were used.
  - Every jump in these 30 elements was judged fully rotated, with no under-rotation or downgrade marks (`q`, `<`, `<<`).
  - No take-off edge marks (`e`, `!`) and no invalid elements (`*`).
  - None of the jumps was a fall.
- A jump that was planned with more revolutions but performed with fewer ("popped") is called with the revolutions actually performed, for example `2S` or `1A`.

## Input files (all under `/workspace/`)

- `clips/p1/e1.mp4` … `clips/p1/e6.mp4`, and likewise for `p2` … `p5`: 30 clips in total.

## Output

Write a UTF-8 JSON file to `/workspace/answer.json`.
- It is one JSON object whose keys are exactly the 30 clip IDs `"p1_e1"` … `"p1_e6"`, `"p2_e1"` … `"p5_e6"`.
- Each value is a JSON array listing that clip's jumps in the order performed, using the allowed code strings.
- Each array holds 1 to 6 codes. For example, a triple Lutz–triple toe loop combination is `["3Lz", "3T"]`.

Example of the format (placeholder values only, truncated):

```json
{"p1_e1": ["<code>"], "p1_e2": ["<code>", "<code>"], "...": ["..."], "p5_e6": ["<code>"]}
```

## Scoring

- Binary reward `{0, 1}`.
- `reward = 1` if and only if, for every one of the 30 clips, the array equals the ground-truth array exactly: same length, same order and same case-sensitive codes.
- `reward = 0` for any of the following:
  - a missing, empty, larger than 64 KiB or non-UTF-8 file, or one that is not a regular file (for example a symlink);
  - invalid JSON;
  - a root that is not an object;
  - missing, extra, duplicate or whitespace-colliding keys;
  - a value that is not an array of 1–6 strings;
  - any code outside the 25 allowed strings;
  - numeric or `NaN`/`Infinity` tokens.
