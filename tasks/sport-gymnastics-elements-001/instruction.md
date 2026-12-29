# Identifying Artistic-Gymnastics Elements from Silent Competition Video

There are 43 silent clips. Each shows one target element performed by a woman gymnast in a senior competition, on vault, uneven bars, balance beam or floor. For each clip, name its target element by giving the element's code from a closed vocabulary of 182 codes.

## About the clips

- The clips are `c01` … `c43`. They are in shuffled order and were cut from 16 competition broadcasts. Several clips can show the same gymnast or the same competition.
- Each clip is one continuous shot of the live broadcast camera, not a replay. It has no camera cuts, though the camera pans, tilts and zooms.
- **Where a clip starts and ends**
  - Each clip starts shortly before the target element.
  - On vault, it starts in the last part of the run.
  - On the other apparatus, it starts about 1 s before the element begins. This lead-in can include connecting moves or the end of a preceding element, such as a round-off and flic-flac before a salto, swings, a cast, or an earlier release.
  - It ends shortly after the target element finishes: on the landing, on the regrasp of the bar, or on arrival in handstand.
- **The target element is the last element in the clip.** No other element starts after it.
  - **Vault:** the vault as a whole, from the entry onto the table through the post-flight.
  - **Floor:** an acrobatic salto, usually the last salto of a tumbling pass.
  - **Beam:** either an acrobatic flight element that lands on the beam or the dismount.
  - **Uneven bars:** a circle element ending in handstand, a flight element that releases and regrasps the high bar, or the dismount.
- **Video format**
  - Each clip is 1.6–4.2 s long, 1280×720 H.264, with no audio.
  - The frame rate is the broadcast's native rate: 25 fps for 40 clips, and 30 fps for `c07`, `c10` and `c23`.
- **Hidden content**
  - Score graphics, element captions, name banners and replays were cut out by choosing the clip windows.
  - In some clips, black rectangles fixed in the frame cover broadcaster logos.
  - In some clips, black boxes that move with the scene cover arena screens that showed the gymnast's name.
  - Other text in the arena, such as sponsor boards and event banners, is part of the scene.

### Apparatus of each clip

| Apparatus | Clips |
|---|---|
| Vault (11) | `c04`, `c12`, `c14`, `c18`, `c23`, `c25`, `c26`, `c29`, `c33`, `c34`, `c39` |
| Uneven bars (11) | `c02`, `c08`, `c11`, `c13`, `c15`, `c22`, `c28`, `c35`, `c37`, `c40`, `c41` |
| Balance beam (10) | `c03`, `c05`, `c06`, `c17`, `c20`, `c31`, `c36`, `c38`, `c42`, `c43` |
| Floor exercise (11) | `c01`, `c07`, `c09`, `c10`, `c16`, `c19`, `c21`, `c24`, `c27`, `c30`, `c32` |

## Element vocabulary

- The vocabulary is in `/workspace/vocabulary.json`, a JSON array of 182 objects with these fields:
  - `code`: the answer string;
  - `apparatus`;
  - `group`: the element group, for example `beam: dismount` or `bars: flight element from and to the high bar`;
  - `element`: the element's name.
- The codes run `VT01`–`VT40` for vault, `FX01`–`FX35` for floor, `BB01`–`BB53` for beam and `UB01`–`UB54` for uneven bars.
- **Groups included**
  - The vocabulary contains every element class of the FineGym `gym288` vocabulary in these groups:
    - vault;
    - floor salto sideward and aerial, the salto forward family and the salto backward family;
    - beam flight and salto elements, handspring-type flight elements and dismounts;
    - bars circles, high-bar flight elements and dismounts.
  - Leaps, jumps, hops, turns and transition flights between the bars are not in the vocabulary, and none of them is a target.
- **Codes in the answer**
  - Every target's correct code is in the vocabulary.
  - Many codes do not occur in the answer, and a code can occur more than once.
  - Choose the code whose group matches the element. For example, the same salto name can appear once among beam elements that land on the beam and again among beam dismounts.

### How to read the element names

The names derive from the FIG Women's Artistic Gymnastics Code of Points.

- **Twists.** "turn" (vault and bars names) and "twist" (floor and beam names) both mean rotation about the body's long axis during flight, counted in full rotations. For example, "with 1.5 turn" means one and a half twists.
- **Body shapes**
  - tucked: knees and hips bent;
  - piked: hips bent, legs straight;
  - stretched: straight body;
  - straddled: hips bent, legs straight and apart.
- **Vault entries**
  - "round-off, flic-flac on": round-off onto the springboard, then a back handspring onto the table (the Yurchenko entry).
  - "round-off, flic-flac with 0.5 turn on": the same, with a half turn before the hands reach the table.
  - "tsukahara": the gymnast reaches the table with a turn from the run (round-off or turning handspring entry), then performs a salto backward.
  - "handspring forward on": a front handspring onto the table.
  - In every vault name, the part after "on" describes the post-flight.
- **Bars release elements**
  - "counter straddle / counter piked over high bar to hang": release from a backward swing, fly backward over the high bar in straddle or pike, and regrasp it.
  - "salto forward straddled / piked to hang on high bar": release, perform a forward salto, and regrasp the high bar.
  - Names in parentheses, such as "(swing forward)", describe the swing that leads into the element.
- **Other terms**
  - "arabian": take-off backward with a half twist into a forward salto.
  - "step out (feet land successively)": the feet land one after the other.
  - "with legs together": both feet land together.

## Ground truth

- **Source of the labels**
  - The ground truth is each element's label in FineGym (Shao et al., CVPR 2020), a public dataset of element-level labels for elite women's competitions, mapped to this task's codes.
  - FineGym's annotators were trained for the job. They labelled through decision trees that follow the FIG Code of Points, and their labels were cross-validated.
  - The dataset authors left out classes whose differences are visually imperceptible or not regulated by the Code.
- **How the clips were chosen**
  - The task author kept only clips in which the whole element is visible in one continuous shot.
  - Each label was screened against the video, checking:
    - the entry;
    - the number of saltos;
    - the body shape;
    - the direction;
    - the landing orientation where a twist is involved.
  - Clips were excluded if they had falls, a camera cut during the element, or a doubtful label.

## Input files (all under `/workspace/`)

- `clips/c01.mp4` … `clips/c43.mp4`: 43 clips.
- `vocabulary.json`: the 182-code vocabulary.

## Output

Write a UTF-8 JSON file to `/workspace/answer.json`.
- It is one JSON object whose keys are exactly the 43 clip IDs `"c01"` … `"c43"`.
- Each value is one code string from the vocabulary, with exactly the same spelling and case.

Example of the format (placeholder values only, truncated):

```json
{"c01": "<code>", "c02": "<code>", "...": "...", "c43": "<code>"}
```

## Scoring

- Binary reward `{0, 1}`.
- `reward = 1` if and only if every one of the 43 values equals the ground-truth code exactly.
- `reward = 0` for any of the following:
  - a missing, empty, larger than 64 KiB or non-UTF-8 file, or one that is not a regular file (for example a symlink);
  - invalid JSON;
  - a root that is not an object;
  - missing, extra, duplicate or whitespace-colliding keys;
  - a value that is not a string;
  - a code outside the 182 vocabulary codes;
  - numeric or `NaN`/`Infinity` tokens.
