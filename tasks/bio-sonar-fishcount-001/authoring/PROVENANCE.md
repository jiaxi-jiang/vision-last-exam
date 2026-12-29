# bio-sonar-fishcount-001: provenance and calibration

## Ground-truth audit

A second reviewer, who did not build the task, audited the GT against the delivered mp4s:
- **Every graded track is a real echo in the delivered video.** Of the 176 graded tracks, 159 are clearly distinct and 17 are resolved by frame stepping (faint, or touching a neighbour on one side of the line). Per clip: c1 25/1, c2 13/1, c3 24/1, c4 17/0, c5 28/8, c6 17/2, c7 35/4.
- **Compression removes nothing.** Per-track contrast and the number of frames in which each track forms its own blob are the same in the CRF-23 mp4s as in the half-resolution originals.
- **One clip removed.** The original c1 (2018-08-01_091000_6600_6900) contained an unannotated short echo crossing the line leftward. That clip was removed and the rest relabelled c1–c7 in their original order (old c2 → new c1, …, old c8 → new c7). No other clip has an unannotated leftward crossing.

Baseline numbers in "Classical baselines" were computed on the 8-clip set and keep its labels; the best setting had 4/8 clips exact, so at most 4/7 now.

## Source
- **Dataset:** Caltech Fish Counting Dataset (CFC), Kay et al., ECCV 2022.
- **Frames:** `nushagak.tar` (raw 1-channel ARIS frames) from CaltechDATA record `g945x-41103` (DOI 10.22002/g945x-41103).
- **Annotations:** `fish_counting_annotations.tar.gz` (MOTChallenge `gt.txt`, md5 `34c6bbd5e9187f05bfc0be72df002b19`) and `fish_counting_metadata.tar.gz` (md5 `152286bd6f25f965aadf41e8a0c44140`) from CaltechDATA record `1y23m-j8r69` (DOI 10.22002/D1.20198).
- **Published baselines:** `fish_counting_results.tar.gz` (md5 `ef8d517ad45419edce7af2e7dc5016be`).
- **Licence:** MIT. Both CaltechDATA records declare `mit`, and the repository `visipedia/caltech-fish-counting` `CFC/LICENSE` reads "MIT License, Copyright (c) 2022 Justin Kay". The downloaded archives contain no licence file. The full text is in `NOTICE`.
- **Location:** Nushagak River, right-bank ARIS sonar (test split), 2018. Frames are 1084–1095 × 2120–2142 px at 13.333 fps, with 300-frame clips.

## Clips
The clips were shuffled with `random.Random(20261228)`.

| Label | CFC clip name | GT leftward crossings | GT rightward (not graded) | Annotated tracks | Min line margin of leftward tracks (delivered px) |
|---|---|---|---|---|---|
| c1 | RB_Nusagak_Sonar_Files_2018_RB_2018-07-30_091000_600_900 | 26 | 0 | 28 | 39.5 |
| c2 | RB_Nusagak_Sonar_Files_2018_RB_2018-07-30_191000_2400_2700 | 14 | 0 | 14 | 57.5 |
| c3 | RB_Nusagak_Sonar_Files_2018_RB_2018-07-30_091000_300_600 | 25 | 0 | 26 | 27.5 |
| c4 | RB_Nusagak_Sonar_Files_2018_RB_2018-08-01_091000_1200_1500 | 17 | 0 | 21 | 28.2 |
| c5 | RB_Nusagak_Sonar_Files_2018_RB_2018-07-30_191000_1200_1500 | 36 | 1 | 40 | 19.2 |
| c6 | RB_Nusagak_Sonar_Files_2018_RB_2018-07-30_191000_6300_6600 | 19 | 0 | 20 | 31.2 |
| c7 | RB_Nusagak_Sonar_Files_2018_RB_2018-08-01_091000_1500_1800 | 39 | 1 | 42 | 32.0 |

The clips contain 176 graded crossings in total. (The original clip c1, 2018-08-01_091000_6600_6900 with 19 crossings, was excluded; see the ground-truth audit.)

## Media processing (`scripts/stream_extract.py`, `scripts/encode_clip.sh`)
1. The tar was streamed from CaltechDATA, and only the selected clips' JPEG frames were kept.
2. Each frame was downsampled 2× (PIL `reduce(2)`, area average) and re-saved as JPEG q95.
3. Each clip was cropped to a 320×560 window, `x0 = W_half/2 − 160`, rows 500–1059 of the half-resolution frame. This window is the near-range part of the fan and is centred on the beam axis, so the crop's centre column is the CFC centre line. Every annotated box of the seven clips lies inside the crop.
4. Clips were encoded with libx264 `-preset slow -crf 23`, yuv420p (grayscale content) at 40/3 fps with 300 frames. The encoding has no audio, metadata, chapters or SEI NAL units (`filter_units=remove_types=6`), and handler and language tags are blank.
5. The resulting assets total 28.6 MiB.

GT frame `f` (1-indexed) corresponds to image `f−1`. This was checked by maximising mean foreground inside the GT boxes over offsets −3…+3, and offset 0 wins on two clips.

## Ground truth (`scripts/gt_build.py`)
- **CFC counting rule** (from `CFC/evaluate.py`, class `nMAE`): take the box centre of the first and last annotated frame of each track. If the first centre has `x < W/2` and the last has `x ≥ W/2`, the track counts as moving right. If the first has `x ≥ W/2` and the last has `x < W/2`, it counts as moving left. Tracks with normalised start–end displacement below 0.05 are dropped. That filter changes no count here, because every counted track moves at least 0.12 of the normalised frame.
- The task grades only the **leftward** (upstream) count, at the delivered line `x = 160`, which is full-resolution `x = W_full/2`. Counts are identical in full-resolution and crop coordinates and with or without the 0.05 filter.
- **Why only leftward crossings are graded:** in at least one candidate clip (2018-07-30_091000_4200_4500, frames 266–290) a compact echo drifts rightward across the line and was not annotated. It is most likely debris carried by the current. Rightward counts therefore depend on a fish-versus-debris judgement that the video cannot settle objectively, so they are excluded. Nothing in the seven clips moves leftward across the line without an annotation (see the audit below).
- **Who made the annotations:** per the CFC paper, a third-party annotation service boxed every visible fish in every frame using vatic.js, with multi-annotator review. Stationary fish were boxed every 5th frame and interpolated. The labels come from experts. They are not an independent sensor.

## Clip selection and GT audit
From 72 Nushagak clips, a clip was kept only if it met all of these:
1. All annotated boxes lie inside the 320×560 crop.
2. Every track endpoint on a leftward-moving track is at least 19 delivered px (≈0.4 fish lengths) from the line. Tracks that start in frame 0 or end in frame 299 count here, because their position at the clip edge decides them. Rightward tracks are exempt because they are never graded: c6 has one 9-frame rightward track that starts 9.5 px from the line.
3. No pair of tracks looks like one fish split across the line: no track ends right of the line with another starting left of it within 30 frames at a similar range and at plausible speed.
4. No annotated track crosses the line and returns.
5. Visual audit (`scripts/gate_view.py`): in the background-subtracted y–t slice at `x = 160`, every visible blob has a GT crossing mark; a few GT crossings (merged or faint at that column) show only a weak blob in the slice and are recoverable from their x–y paths (see the ground-truth audit). See `evidence/gate_c5.png` and `evidence/gate_c7.png` (labelled c6 and c8 inside the images, from the original numbering), where red marks are leftward GT crossings and green marks are rightward.

The audit also covered close track pairs (median separation under 30 full-res px). Two pairs were found, c5 tracks 10/11 and c7 tracks 24/25 (c6 and c8 in the original numbering). Zoomed frames show two distinct fish that converge, overlap for about 10 frames and separate again. They are real overlaps, not duplicate annotations.

Clips dropped at this stage:
- 2018-07-30_091000_4200_4500: a counted track fades in 13 px from the line.
- 2018-08-01_091000_3600_3900: an uncounted track fades out 16.5 px before the line.
- 2018-08-01_091000_0_300 and 07-12_121000_4500_4800: a fish straddles the line in frame 0.
- 2018-08-01_101000_7200_7500: clip-edge fish near the line.
- 07-03, 07-12_5100, 07-30_6900 and 08-01_3900: fish outside the crop.

## Classical baselines
*(Computed on the original 8-clip set; labels below are the original ones: old c2–c8 = new c1–c7.)*
The baselines were run on the delivered H.264 assets. All grids were scored against GT, so the best setting is an oracle-tuned upper bound that a solver could not select without the answers.

- **A. Blob tracker** (`baseline_cv.py`, `sweep.py`): temporal-median background, robust z-score, Gaussian smoothing, threshold, connected components, constant-velocity Hungarian tracking with gap bridging, CFC line rule. The grid was 7 thresholds × 3 σ × 5 minimum areas × 5 gates × 5 gaps × 5 minimum lengths, giving 13,125 settings.
  - Best: 4/8 clips exact (c1, c3, c4, c7). Under that setting c2 26→29, c5 17→20, c6 36→29 and c8 39→35.
  - Lowest total |error|: 12 of 195 fish, with 2/8 exact.
- **B. Peak tracker** (`baseline_cv2.py`): anisotropic smoothing, local-maximum detection (splits merged fish), anisotropic gating, giving 3,645 settings.
  - Best: 3/8 exact.
  - Lowest total |error|: 25.
- **C. Virtual gate** (`baseline_cv2.py`): local maxima in the y–t slice at the line, with direction from the lag between slices ±6/12 px either side, giving 1,296 settings.
  - Best: 4/8 exact (c4, c5, c7, c8). Under that setting c1 19→27, c2 26→32, c3 14→13 and c6 36→26.
  - Lowest total |error|: 14, with 2/8 exact.
- **Overall:** none of the 18,066 settings gets all 8 clips exact, and none gets more than 4. GT-free consensus (median or mode over each family's grid) gets at most 1/8. The densest clips (c6 and c8, with fish overlapping and passing one another) are exact in at most 0.8% and 3.2% of settings.
- **On the 13-clip candidate pool** (CRF 22): best single setting 6/13 exact, and no setting all-exact.
- **CFC published baselines** (learned YOLOv5 + tracker trained on Kenai; not available to the solver), exact on both directions on Nushagak clips: Baseline 5/72 and Baseline++ 17/72.

## Draft Solvability Reason
Every graded salmon is a bright, elongated echo that moves right to left across the near-range sonar wedge and crosses column `x = 160` within the 300 frames. In a background-subtracted y–t slice at that column, each crossing is a separate blob, and fish that merge in the slice are told apart by their full x–y trajectories before and after the overlap. Subtracting the per-pixel temporal median, following each echo frame by frame, and applying the stated first-/last-position rule against `x = 160` gives one integer per clip. The answer is unique because the GT is the CFC expert track annotation scored with the same rule. Clips were chosen so that every leftward track starts and ends at least 19 px (≈0.4 fish length) from the line, with no fragmented tracks (box jitter of at most 3.5 px back across the line after a first crossing does not change the first/last rule) and, per an independent audit, no unannotated leftward crossing, so no count depends on sub-fish-length placement or on the exact frame a faint fish is first noticed. Integer counts need no tolerance.
