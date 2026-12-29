# Provenance and authoring notes: `art-print-technique-001`

## Positioning

- **Task.** Printmaking-technique identification from the marks alone: 38 real museum prints, one 17.9 mm close-up crop each, assigned to 8 techniques. 60 labelled reference crops (6–8 per class) come from 30 other prints.
- **Grading.** All 38 must be correct. Random guessing passes with probability (1/8)^38 ≈ 4.8e-35; the constant majority answer gets 6/38.
- **Novelty.** No released VLE task or open VLE pull request classifies printmaking technique. The nearest art tasks use prints for other purposes: `art-interlace-trace-001` traces paths through a woodcut, and the closed pull request `art-halftone-screen-001` measured a photomechanical halftone screen.
- **Skill.** Distinguishing intaglio, relief and planographic prints, and the techniques within each, is a core connoisseurship skill for print curators and conservators. It is done with a loupe on the shape of single marks: how a line ends, whether it carries burr, whether tone is grain, dots or crayon specks, and whether lines are black on white or white on black.
- **Domain/capability.** D10 Arts & Media; I. Micro-Perception (line terminals, burr halos and grain structure a few pixels wide).

## Source and licence

- **Sources.**
  - National Gallery of Art, Washington: open-data CSVs (`objects.csv`, `published_images.csv`, `objects_dimensions.csv`) from github.com/NationalGalleryOfArt/opendata; full-resolution regions read through the NGA IIIF image API (`https://api.nga.gov/iiif/{uuid}/{x},{y},{w},{h}/full/0/default.jpg`). 43 prints.
  - The Cleveland Museum of Art: Open Access API (`https://openaccess-api.clevelandart.org/api/artworks/`, `type=Print`, `cc0=1`, `has_image=1`); full-resolution regions read from the published `_full.tif` files with HTTP range requests (uncompressed or LZW strips; headers parsed with `struct`, strips decoded with Pillow). 25 prints.
- **Licence.** CC0 for every image. `licence_evidence.txt` lists, per print, the NGA `openaccess=1` flag of the image record (with the image-to-object ID check) or the CMA `share_license_status=CC0` field. Attribution and changes are recorded in `NOTICE`.
- **Access.** No account or API key; requests used a generic User-Agent, retries with back-off and at most 4 parallel connections.
- **Content.** Crops of prints only. Windows showing human faces were rejected (see below); no personal data.

## Ground truth

- **Origin of labels.** The technique field of each museum's catalogue record (NGA `medium`, CMA `technique`). Only records with a single technique were used, e.g. "etching", "etching on laid paper", "drypoint in black", "stipple engraving", "wood engraving on China paper". Records naming combined or added processes ("etching and engraving", "with drypoint", "and aquatint", hand-coloured, chiaroscuro, "restrike", mounted or matted items) were excluded.
- **Mapping.** Paper and ink phrases were dropped ("on laid paper", "in black", "on China paper"); "stipple engraving" → `stipple`, "wood engraving" → `wood_engraving`. All lithograph items were drawn with crayon; pen-and-tusche lithographs were excluded so that the class has one visible signature.
- **Second-museum records of the same print** (same artist, title and date; `scripts/gt_corroborate.py`, confirmed by hand):

  | item | this record | other museum's record of the same print |
  |---|---|---|
  | q12 Hubert Robert, *The Statue in Front of Ruins* | CMA 1930.548, etching | NGA 1971.11.3, etching |
  | q11 Jan van de Velde II, *Roman Ruins in Wooded Surroundings* | CMA 1996.320, etching | NGA 1971.63.1.82, etching |
  | q15 Édouard Vuillard, *Folding the Linen* | CMA 1997.190, lithograph | NGA 1952.8.536, lithograph |
  | q08 Ernest Haskell, *Amelia* | NGA 1980.45.802, stipple engraving | CMA 1932.158, stipple engraving |
  | q04 Hans Burgkmair, *Samson and Delilah* (1519) | CMA 1960.71, woodcut | NGA 1941.7.20 and 1943.3.2127, woodcut |
  | q35 Hans Baldung, *Adam and Eve* (1519) | CMA 1966.6, woodcut | NGA 1943.3.925, woodcut |
  | q27 Hendrik Goltzius, *Young Man Standing with a Cane* | NGA 1950.1.69, woodcut | CMA 1926.459, woodcut on blue paper |
  | reference Israhel van Meckenem, *The Dance at the Court of Herod* | CMA 1952.79, engraving | NGA 1943.3.138, engraving |
  | reference William Blake, *Pastorals of Virgil* | CMA 1934.145, wood engraving | NGA 1943.3.1867, wood engraving (proof sheet of the series) |

  For the other prints, the artist-and-title search found no record of the same print in the other collection. One candidate whose two records disagree (CMA 1971.30 Rodin, *Bust of Bellone*: "drypoint"; NGA 1942.5.41: "etching and drypoint") was removed.
- **Catalogue versus visible marks.** Every selected print was compared with its catalogue technique at full resolution. Eleven candidates whose marks contradicted or did not clearly show the catalogued technique were excluded:
  - NGA 1950.14.32 ("mezzotint", shows line engraving);
  - NGA 1950.14.935 and 1950.14.697 ("engraving", show tonal grain or dots);
  - NGA 1969.15.894, 1951.11.459 and 1950.14.78 ("etching", lines swell and taper like burin work);
  - NGA 2019.156.7 ("etching", lines carry burr);
  - CMA 1931.205 ("engraving", dotted manner close to stipple);
  - CMA 1997.5 ("wood engraving", broad black-line cutting like a woodcut);
  - NGA 1951.11.925 and 1991.154.10 ("woodcut", cutting not clearly plank-grain).
- **Per-item records.** `selection_manifest.json` lists, for every crop: file, class, role, museum, accession number, object ID, object URL, artist, title, display date, catalogued medium and dimensions, licence, image URL and pixel size, native µm/px with the method used, crop centre in native pixels and second-museum records.

## Physical scale

- **Common scale.** 35 µm/px, 512 × 512 px (17.9 mm). Native museum images range from 11.6 to 34.2 µm/px for the selected prints; each crop was read at native resolution and reduced with a Lanczos filter, never enlarged.
- **Native scale per print** (`scripts/scale_measure3.py`, method stored per print in the manifest).
  - Candidate rectangles on a 1200-px overview: the paper sheet separated from the photographic background, the whole photograph, and the bounding box of the ink.
  - Each rectangle was matched to the catalogued sheet, plate mark or image/block dimensions, in both orientations.
  - A hypothesis was accepted only if the x and y scales agreed within 2% (|log ratio| < 0.02) and the matched rectangle was confirmed visually on the overview. 63 of 68 prints were measured this way.
  - Five prints were read by hand from gridded overviews: NGA 1980.45.802 (plate mark, 27.6 µm/px on both axes), NGA 1950.14.936 (photograph edges at the plate, 14.7), NGA 1950.14.1083 (photograph inside the sheet, upper bound 24.0 used), CMA 1947.445 (printed border, 29.2), NGA 2002.98.78 (block edges, 21.9).
  - 42 measured candidates whose scale could not be pinned down this way, or whose native scale was coarser than 35 µm/px, were excluded.
- **Classes dropped for resolution.** Aquatint, soft-ground etching and crayon manner had too few single-technique CC0 images at ≤ 35 µm/px (one aquatint), so they are not in the class list.

## Selection and crop placement

- **Candidate pools.** NGA prints with a single-technique medium and an open-access image (8,553 records after the medium filter), and CMA prints of the same techniques with `share_license_status = CC0`. Prints by the most widely reproduced printmakers were excluded at sampling time (`scripts/sample_common.py`: Dürer, Rembrandt, Goya, Piranesi, Hogarth, Mantegna, Schongauer, Lucas van Leyden, Marcantonio, Holbein, Cranach, Picasso, Munch, Toulouse-Lautrec, Gauguin, Hokusai, Hiroshige, Bruegel, Callot, Canaletto, Tiepolo, Kollwitz, Kirchner, Manet, Matisse, van Gogh, Whistler).
- **Window proposals.** Six windows per print, ranked by local edge density on the overview, excluding the top 6% and bottom 14% of the image area where lettering usually sits (`scripts/make_proposals.py`); 184 prints were previewed this way.
- **Exclusions at preview stage** (in addition to the label and scale exclusions above): pen-and-tusche lithographs (6 prints), matted or partly framed photographs (8 prints), and windows with signatures, lettering, collector stamps, plate edges or faces.
- **Full-resolution inspection of every query crop.**
  - First pass, 38 crops: 3 rejected. NGA 2022.69.1, the chosen window contained a face (replaced by another window of the same print). NGA 1950.14.1082, every window showed either the sitter's face or a ruled border around a mechanically regular dot ground (print dropped). CMA 1934.146 (Blake), the block is 3.5 × 7.4 cm so the crop covers a large, recognisable part of the composition (moved to the references).
  - The two replacement queries (NGA 1950.14.1083, window moved 7 mm off the border rules; NGA 2002.98.78) were inspected in the same way.
  - Second pass on the final 38 crops after the final contrast normalisation: 0 rejected.
- **Reference crops.** Eleven windows were replaced or moved: four containing faces or eyes (CMA 1971.30, NGA 1941.1.130 ×2, NGA 2002.98.78), four with eye-like details or from portrait areas (NGA 1950.14.1293, NGA 2022.65.1, NGA 2020.149.20, NGA 2021.66.2), both windows of CMA 1923.736 (creature heads; print replaced by CMA 2001.212), and one moved off ruled background lines (NGA 1950.14.77).
- **Query order.** Shuffled with seed 20261229 (`scripts/build_task.py`).

## Composition

| class | references (prints / crops; museum; dates) | queries (prints; museum; dates) |
|---|---|---|
| engraving | 4 / 8; CMA; c. 1500, c. 1570, c. 1589, 1937 | 6; NGA; c. 1490–1500, 1548, 1606, 1610, two undated (16th and 19th c. engravers) |
| etching | 4 / 8; NGA; 1633, 1640/45, 1668/70, c. 1815–17 | 6; CMA; 1521–22, c. 1610, 1616, 1642–64, 1763–64, 1880 |
| drypoint | 3 / 8; CMA ×2, NGA ×1; 1844, 1889, 1889 | 4; NGA; c. 1876, 1897, 1916, c. 1918–25 |
| mezzotint | 4 / 8; NGA; 1681/88, 1723, two undated (17th–18th c. engravers) | 4; NGA; 1706, 1776, two undated (17th–18th c. engravers) |
| stipple | 3 / 6; NGA; mid 19th c., two undated | 4; NGA; c. 1912, three undated |
| lithograph | 4 / 8; NGA; c. 1816, 1818, 1827, 1910 | 5; CMA; 1835, 1836, 1843, 1865, 1893 |
| woodcut | 4 / 7; NGA; c. 1513, 1522, c. 1710, 1918 | 5; CMA ×2, NGA ×3; 1519, 1519, c. 1588, 1918, one undated (18th c. cutter) |
| wood_engraving | 4 / 7; CMA; 1821, 1821, 1888, 1901 | 4; CMA ×2, NGA ×2; c. 1811–18, 1887, 1888, 1935 |

No print appears twice, and no query print is another impression of a reference print. The largest query class has 6 of 38 items (16%).

## Shortcut controls

- **Recognisable images.** Each crop covers 17.9 mm of a print, placed away from lettering and faces; the most reproduced printmakers were excluded, and the one small, well-known block among the query candidates was moved to the references.
- **Museum cues.** All images share one pipeline: luminance grayscale, Lanczos reduction to 35 µm/px, a per-image linear stretch of the 0.5th/99.5th percentiles to grey levels 20/235, and metadata-free 8-bit PNG (IHDR/IDAT/IEND only). For engraving, etching and lithograph, all queries come from the museum that supplied none of that class's references, so matching queries to references by museum style points away from the correct class.
  - Classifying each query with references of its own museum only gives 7/38.
- **Period.** Dated items span about 80 years (drypoint) to about 450 years (engraving) per class, and references and queries of a class overlap in period; dates are not visible in the crops.
- **Trivial features** (`scripts/baselines.py`). Mean grey level, grey-level spread, dark-pixel fraction, skeleton density of the binarised marks, and mean gradient overlap strongly across classes (per-class mean ± SD in `audit_and_baselines.json`; e.g. mean grey level 121–141 ± 12–30 for seven classes, 99 ± 20 for wood engraving). Reference-only classifiers on mean and spread of tone reach at most 13/38; on dark fraction and skeleton density at most 14/38.

## Why a crop is expert-identifiable

Annotated side-by-side 2× zooms of task crops are in `evidence/` (one file per confusable pair; the circled region shows the deciding mark).

- **engraving vs etching** (`evidence/engraving_vs_etching.png`). A burin line is cut by pushing a lozenge-section tool, so it swells and thins and ends in a sharp tapered point; an etched line is bitten to an even depth, so it keeps its width and ends bluntly or rounded, and its course is freer.
- **etching vs drypoint, engraving vs drypoint** (`evidence/etching_vs_drypoint.png`, `evidence/engraving_vs_drypoint.png`). A drypoint scratch throws up a burr that prints as a soft, dark, velvety halo along the line, often on one side, with tapering thin strokes and plate tone between them; etched and engraved lines have crisp edges.
- **stipple vs lithograph** (`evidence/stipple_vs_lithograph.png`). Stipple tone is made of separate, individually placed dots and flicks of similar size on clean paper; crayon on stone gives irregular specks of varying size clustered along the direction of the stroke and broken by the grain of the stone.
- **mezzotint vs lithograph, mezzotint vs stipple** (`evidence/mezzotint_vs_lithograph.png`, `evidence/mezzotint_vs_stipple.png`). A rocked mezzotint ground prints as a dense, uniform mesh of tiny pits with soft scraped lights and no stroke direction or separate dots.
- **woodcut vs wood engraving** (`evidence/woodcut_vs_wood_engraving.png`). In a woodcut the knife leaves black lines standing, broad and angular, with white cleared between them; in a wood engraving the graver cuts fine white lines and dots into a black ground, often as regular tint lines.

## Baselines (solver-accessible information only unless stated)

- **Random guess.** Mean 4.75/38; P(all correct) = 4.8e-35.
- **Constant majority class** (`engraving`). 6/38.
- **Reference-only classical baselines** (`scripts/baselines.py`). Features: tone histogram (32 bins), mean and spread of tone, gradient-magnitude statistics, magnitude-weighted orientation histogram, radial log power spectrum (16 bands), dark fraction and skeleton density, uniform LBP histograms (R = 1, 3). Classifiers: 1-NN, nearest centroid, logistic regression and linear SVM, fitted on the 60 references only; 32 combinations.
  - Best: **15/38 (39%)**, all features with 1-NN, logistic regression or linear SVM (post-hoc best of 32).
  - Tone histogram + gradient statistics: at most 14/38; radial spectrum alone: at most 13/38; LBP alone: at most 14/38.
  - All-correct: 0 of 32.
  - Most frequent errors of the best model: woodcut → etching (3), engraving → etching (3), lithograph → engraving (2), etching → engraving (2).
- **Raw outputs.** `audit_and_baselines.json` (per-item predictions of the best reference-only model, all combinations and per-class statistics).

## Solvability Reason

Each query is a 17.9 mm close-up of a real print at a stated common scale of 35 µm/px, fine enough to resolve single burin lines, etched line ends, drypoint burr, mezzotint grain, stipple dots, crayon specks and graver cuts, and 6–8 labelled reference crops per technique show the same marks under the same processing. The technique follows from how a single mark was made: tapered swelling line versus even blunt line versus burr-haloed scratch for the three line intaglio methods; rocked grain versus placed dots versus stroke-following crayon specks for the tonal methods; black lines left standing versus white lines cut into black for the two relief methods. These are discrete physical signatures used by print curators, not matters of style, so each crop has one answer, robust to the grayscale conversion and contrast normalisation. The ground truth is each museum's catalogued single technique; seven query prints and two reference prints have a record of the same print or series with the same technique in the other museum, and every selected print was checked by eye against its catalogued technique.

## Checks run (2026-12-29)

- `scripts/validate_tasks.py tasks/art-print-technique-001`: PASSED, 0 errors, 0 warnings.
- `scripts/prescreen_media.py`: prompt audit OK (no label series, no example leaks); 98 images, 19.24 MiB.
- `scripts/audit_prompt_examples.py --task art-print-technique-001`: 0 matching examples, 0 periodic series.
- `scripts/audit_asset_identity.py`: one-sided (new task, no earlier asset identity).
- `scripts/check_verifier_robustness.py`: all probes pass (empty file, malformed JSON, null and wrong root, NaN/±Infinity, duplicate key, unpaired surrogate → reward 0, exit 0).
- `authoring/scripts/test_malformed.py`: 40 malformed or wrong answers score 0 with exit 0; the oracle (`solution/solve.sh`) and the ground truth as answer score 1; a missing answer scores 0 with exit 0.
- Assets: 98 PNG files, 8-bit grayscale 512 × 512, IHDR/IDAT/IEND chunks only, 19.24 MiB; no filename contains answer information.
