# Naming the Winning Technique of 30 Professional Sumo Bouts from Silent Video

The 30 silent clips show bouts from a professional sumo tournament of the Japan Sumo Association. For every clip, name the winning technique (*kimarite*) that the Japan Sumo Association officially recorded for that bout, choosing from the closed list of 9 codes below.

## About the clips

- Clip `bNN.mp4` contains exactly one bout. The clips are in no particular order and are independent of each other.
- Each clip starts shortly before the two wrestlers charge (the *tachiai*). For a long bout it instead starts about seven seconds before the decisive moment, in the middle of the bout. Every clip ends less than a second after the bout is decided.
- The footage is the Japan Sumo Association's own camera feed of the bout, not a replay. The camera pans and zooms.
- The picture is 1280×720 H.264 at 29.97 fps, the source's native frame rate, with no audio. There are no on-screen captions. A small channel logo near the top right corner is covered by a black square at about `[1024, 9, 51, 51]` (`[x, y, width, height]` in pixels).
- Every bout was decided in regular play. None was decided by a judges' conference, a rematch, a win by default, a foul or a non-technique (such as the opponent stepping out on his own).
- The winner of every bout is given in the table under "Winners". You do not need to decide who won, only how.

## Winners

- `L` means the winner is the wrestler on the **left** side of the frame in the first frame of the clip.
- `R` means the winner is the wrestler on the right.
- The colour of the winner's belt (*mawashi*) is given as a second cue. Colour names are approximate.

| Clip | Winner's side in the first frame | Winner's mawashi |
|---|---|---|
| `b01` | R | red |
| `b02` | R | blue |
| `b03` | R | navy |
| `b04` | L | blue |
| `b05` | L | pink |
| `b06` | L | black |
| `b07` | R | teal |
| `b08` | L | navy |
| `b09` | R | red |
| `b10` | L | navy |
| `b11` | R | navy |
| `b12` | L | red |
| `b13` | R | navy |
| `b14` | L | black |
| `b15` | R | navy |
| `b16` | R | navy |
| `b17` | L | dark brown |
| `b18` | L | pink |
| `b19` | L | black |
| `b20` | R | teal |
| `b21` | L | dark navy |
| `b22` | L | dark brown |
| `b23` | R | black |
| `b24` | R | light purple |
| `b25` | R | purple |
| `b26` | R | light blue |
| `b27` | R | purple |
| `b28` | R | teal |
| `b29` | R | red |
| `b30` | L | navy |

## Kimarite codes

Each answer is one of the following 9 lowercase codes. The definitions paraphrase the Japan Sumo Association's official descriptions. "The winner" is the wrestler named in the table above; "the opponent" is the loser.

| Code | Japanese | Definition |
|---|---|---|
| `yorikiri` | 寄り切り | Frontal force-out. In close contact, usually holding the opponent's mawashi, the winner drives forward and forces him out of the ring. The opponent goes out on his feet. |
| `yoritaoshi` | 寄り倒し | Frontal crush-out. The same close-contact force-out, but the opponent is driven down so that he falls, at the edge or outside. |
| `oshidashi` | 押し出し | Push-out. Without holding the mawashi, the winner pushes the opponent out of the ring with his hands or arms against the opponent's chest, armpits, throat or upper body. The opponent goes out on his feet. |
| `oshitaoshi` | 押し倒し | Push-down. The same push without a mawashi grip, but the opponent is knocked down and falls, inside or outside the ring. |
| `okuridashi` | 送り出し | Rear push-out. The winner gets behind the opponent, or to his back side, and pushes him out of the ring from behind. |
| `hatakikomi_or_hikiotoshi` | 叩き込み / 引き落とし | Slap-down or pull-down. As the opponent comes forward, the winner backs away or steps aside and brings him down to the clay, either by slapping down on his back, shoulder or the back of his neck, or by pulling his arm, shoulder or neck towards himself. The opponent may land face down or roll onto his side or back. See the note below the table. |
| `uwatenage` | 上手投げ | Outer-arm throw. The winner throws with an outside grip: the throwing arm passes over the opponent's arm and holds his mawashi. |
| `shitatenage` | 下手投げ | Inner-arm throw. The winner throws with an inside grip: the throwing arm passes under the opponent's arm, from his armpit, and holds his mawashi. |
| `kotenage` | 小手投げ | Arm-lock throw. The winner wraps his arm around the opponent's arm from the outside, without holding the mawashi, and throws him by that arm. |

Note on `hatakikomi_or_hikiotoshi`: the Japan Sumo Association records slap-down (叩き込み, *hatakikomi*) and pull-down (引き落とし, *hikiotoshi*) as two different kimarite. Here they are scored as one class, because the difference between them, a slap versus a pull in the last instant, often cannot be resolved on the broadcast camera. Answer `hatakikomi_or_hikiotoshi` for a bout recorded as either one.

General conventions of the official calls:

- The kimarite describes the winner's decisive action, the one that made the opponent lose.
- A wrestler loses as soon as either of these happens:
  - any part of his body other than the soles of his feet touches the clay;
  - any part of his body touches the ground outside the ring.
- "Falls" means the opponent is brought down so that his body, not only a foot, touches the ground, inside or outside the ring.
- `-kiri` / `-dashi` versus `-taoshi` depends on whether the opponent is still on his feet when he is forced out.
  - `-kiri` / `-dashi` (force-out, push-out): he steps or walks back out of the ring upright and is still on his feet as he leaves it. This holds even if he stumbles or tumbles off the raised ring afterwards, once the attack is over.
  - `-taoshi` (crush-out, push-down): the attack itself knocks him over. He is toppled or driven off his feet at the edge or as he goes out, and lands on his back, side or seat. This holds even if one foot brushes the ground outside the straw bales during that same motion.
- A throw code applies even when the throw sends the opponent out of the ring.

## Input files (all under `/workspace/`)

- `clips/b01.mp4` … `clips/b30.mp4`: 30 clips.

## Output

Write a UTF-8 JSON file to `/workspace/answer.json`.

- It is one JSON object whose keys are exactly the 30 clip IDs `"b01"` … `"b30"`.
- Each value is one JSON string: one of the 9 codes above, written exactly as listed (lowercase ASCII, with underscores).

Example of the format (placeholder values only, truncated):

```json
{"b01": "<code>", "b02": "<code>", "...": "...", "b30": "<code>"}
```

## Scoring

- Binary reward `{0, 1}`.
- `reward = 1` if and only if every one of the 30 values equals the officially recorded kimarite of that bout.
- `reward = 0` for any of the following:
  - a missing, empty, larger than 64 KiB or non-UTF-8 file, or one that is not a regular file (for example a symlink);
  - invalid JSON;
  - a root that is not an object;
  - missing, extra, duplicate or whitespace-colliding keys;
  - a value that is not a string;
  - any value outside the 9 codes, including `hatakikomi` or `hikiotoshi` on their own (case-sensitive, no surrounding spaces);
  - numeric, `NaN` or `Infinity` tokens.
