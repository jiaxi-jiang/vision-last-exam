Seven imaging-sonar clips from a salmon-counting station on a river are stored as `/workspace/clips/c1.mp4` through `/workspace/clips/c7.mp4`. Each clip is silent and grayscale. It is `320×560` px and has `300` frames, indexed `0` to `299`, at `40/3 ≈ 13.333` fps (`22.5 s`). The clips are independent; count each one separately.

**Image geometry.** Each frame shows the near-range part of the sonar's fan-shaped beam, viewed from above. The sonar sits at the bottom centre, at the apex of the wedge. Distance from the sonar increases upward, and the horizontal axis is cross-range. Pixels outside the wedge are black. The river flows across the image, so fish passing the station move roughly horizontally. Fish appear as bright, elongated echoes. They can be faint, can flicker in and out as they move through the thin beam, and can overlap and pass one another. They also cast dark acoustic shadows at longer range. The frames also contain speckle noise and other non-fish echoes.

**Counting line.** Pixel x-coordinates run from `0` at the left edge of the frame to `320` at the right edge. The counting line is the vertical line `x = 160`: the boundary between pixel columns `159` and `160`, which is the centre line of the wedge.

**Counting rule (identical for all clips).**
- Treat each fish as one track. The track runs from the first frame of the clip in which the fish is visible to the last frame in which it is visible. A fish already visible in frame `0` starts there, and a fish still visible in frame `299` ends there. A dropout of a few frames, while the same fish keeps moving, does not end its track.
- A fish's position in a frame is the centre of its echo: the midpoint of the tightest axis-aligned box around that fish's echo.
- A fish is a **leftward crossing** if and only if its position in its first visible frame is at `x ≥ 160` and its position in its last visible frame is at `x < 160`.

It follows that:
- Fish moving from left to right are never counted.
- Fish that enter and leave on the same side of the line are not counted.
- Fish whose position is still at `x ≥ 160` in frame `299` are not counted.
- Fish whose position is already at `x < 160` in frame `0` are not counted.
- A fish that crosses, turns back and crosses again is judged only by its first and last positions.
- Two fish that swim close together or overlap are two fish.
- Non-fish echoes are never counted.

For each clip, report the number of leftward crossings.

**Output.** Write `/workspace/answer.json` as a single JSON object with exactly the seven keys `"c1"` through `"c7"`. Each value must be a non-negative JSON integer, not a string, float or boolean:

```json
{"c1": <int>, "c2": <int>, "c3": <int>, "c4": <int>, "c5": <int>, "c6": <int>, "c7": <int>}
```

The answer passes only if all seven counts are exactly correct. Missing keys, extra keys, duplicate keys or any non-integer value score `0`.
