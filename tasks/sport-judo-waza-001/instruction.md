# Naming the Scoring Throw in Silent Judo Contest Video

There are 30 silent clips. Each shows one throw that scored ippon in an international judo contest of the International Judo Federation (IJF) World Judo Tour in 2026. For each clip, name the technique of the throw by giving its code from a closed vocabulary of 68 throwing techniques (nage-waza).

## About the clips

- The clips are `c01` … `c30`. They are in shuffled order and come from 9 IJF events (World Championships, World Masters, Grand Slams and Grand Prix). They show men and women in several weight categories. Several clips can show the same athlete or the same event.
- **What a clip shows**
  - Each clip shows one scoring throw. All of its shots show that same throw; in a counter they also show the opponent's attack that was countered.
  - A clip has 1 to 3 shots of the same throw, joined by 4 black frames. A shot is either the live broadcast camera or a replay of the throw from another camera angle. Replays run at normal speed or in slow motion.
  - Each shot starts shortly before the throw, during gripping or the entry. It ends around uke's landing; a few slow-motion replays end just before it.
- **Video format**
  - Each clip is 2.3–8.1 s long, 1280×720 H.264 at the broadcast's native 25 fps, with no audio.
- **Hidden content**
  - Name banners at the start of some live shots are covered by fixed black rectangles in the lower-left part of the frame.
  - The arena's electronic scoreboards, including those of neighbouring mats, show athlete names, countries, scores and the clock. They are covered by black boxes that follow the scene. A box can be larger than the board it covers.
  - Other text in the arena is part of the scene: the athletes' back patches, sponsor boards and event banners.

### Who throws

In judo, **tori** is the athlete who performs the technique and **uke** is the athlete who is thrown. One athlete wears a white judogi and the other a blue judogi. The table gives the colour of the scoring athlete, who is tori.

- In a counter, the scoring athlete stops or evades the opponent's attack and throws them. The answer is the technique of the counter, not of the attack it answered.

| Scoring athlete | Clips |
|---|---|
| White judogi (18) | `c01`, `c04`, `c05`, `c08`, `c09`, `c11`, `c14`, `c15`, `c16`, `c17`, `c19`, `c20`, `c21`, `c23`, `c24`, `c26`, `c27`, `c29` |
| Blue judogi (12) | `c02`, `c03`, `c06`, `c07`, `c10`, `c12`, `c13`, `c18`, `c22`, `c25`, `c28`, `c30` |

## Technique vocabulary

- The vocabulary is in `/workspace/vocabulary.json`, a JSON array of 68 objects with these fields:
  - `code`: the answer string, the technique's name in lower case, for example `o-soto-gari`;
  - `name`: the technique's name;
  - `group`: its Kodokan group;
  - `definition`: a one-line description of the technique written for this task.
- **Groups**
  - The vocabulary contains the 68 nage-waza of the Kodokan classification, the classification used by the IJF:
    - te-waza (hand techniques, 16);
    - koshi-waza (hip techniques, 10);
    - ashi-waza (foot and leg techniques, 21);
    - ma-sutemi-waza (rear sacrifice techniques, 5);
    - yoko-sutemi-waza (side sacrifice techniques, 16).
  - Groundwork (holds, strangles and arm locks) is not in the vocabulary, and none of the clips shows a groundwork score.
- **Codes in the answer**
  - Every throw's correct code is in the vocabulary.
  - Many codes do not occur in the answer, and a code can occur more than once.
  - Counters and evasions have their own codes, for example `o-soto-gaeshi` (a counter to o-soto-gari) and `uchi-mata-sukashi` (evading uchi-mata and throwing).

## Ground truth

- **Source of the labels**
  - The ground truth is the technique the IJF officially recorded for the score. It is taken from the IJF results database (judobase), which logs every score of every contest with the scoring athlete and the technique.
  - The task author matched each throw to its contest by event, weight category, athletes and the score's time.
- **How the clips were chosen**
  - Scores were left out if:
    - they were changed or cancelled on video review;
    - they were not throws, such as holds, penalties or submissions;
    - the throw was occluded or too small or blurred to see.
  - The task author watched every remaining throw frame by frame. Clips were kept only if the footage clearly shows the features that tell the recorded technique apart from its neighbours: for example, which leg reaps and from which side, and how tori's hips and arms load uke.

## Input files (all under `/workspace/`)

- `clips/c01.mp4` … `clips/c30.mp4`: 30 clips.
- `vocabulary.json`: the 68-code vocabulary.

## Output

Write a UTF-8 JSON file to `/workspace/answer.json`.
- It is one JSON object whose keys are exactly the 30 clip IDs `"c01"` … `"c30"`.
- Each value is one code string from the vocabulary, with exactly the same spelling and case.

Example of the format (placeholder values only, truncated):

```json
{"c01": "<code>", "c02": "<code>", "...": "...", "c30": "<code>"}
```

## Scoring

- Binary reward `{0, 1}`.
- `reward = 1` if and only if every one of the 30 values equals the ground-truth code exactly.
- `reward = 0` for any of the following:
  - a missing, empty, larger than 64 KiB or non-UTF-8 file, or one that is not a regular file (for example a symlink);
  - invalid JSON;
  - a root that is not an object;
  - missing, extra, duplicate or whitespace-colliding keys;
  - a value that is not a string;
  - a code outside the 68 vocabulary codes;
  - numeric or `NaN`/`Infinity` tokens.
