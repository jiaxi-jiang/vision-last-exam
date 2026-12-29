# Identifying the Printmaking Technique from 38 Print Close-ups

Each query image is a close-up crop of one real print on paper from a museum collection. Name the printmaking technique that made the marks in the crop. There are eight possible techniques.

## Classes

Use exactly these class strings:

| class string | technique | what the marks look like |
|---|---|---|
| `engraving` | line engraving on metal (intaglio) | Lines cut with a burin. A line swells and thins smoothly and usually ends in a sharp point. Hatching is regular and controlled; short burin flicks and dots may appear. |
| `etching` | etching on metal (intaglio) | Lines drawn with a needle through a ground and bitten by acid. A line keeps nearly the same width along its length and ends bluntly or rounded; strokes can be free, wiry or slightly ragged. |
| `drypoint` | drypoint on metal (intaglio) | Lines scratched straight into the plate with a sharp point. The raised burr holds ink and prints a soft, velvety, often one-sided halo along the line; thin lines taper, and plate tone may be present. |
| `mezzotint` | mezzotint on metal (intaglio) | The whole plate is roughened with a rocker and lights are scraped or burnished back. Tone is a dense, fine, even grain with soft transitions, not lines or separate dots. |
| `stipple` | stipple engraving on metal (intaglio) | Tone built from many small separate dots and short flicks, varied in density and size, with clean paper between them. Some lines may also occur. |
| `lithograph` | lithograph (planographic), drawn with crayon | Greasy crayon on stone or plate. The grain of the printing surface breaks each stroke into irregular specks and clusters that follow the stroke; marks are flat, without cut or bitten edges. |
| `woodcut` | woodcut (relief, plank grain) | The block is cut with knives so that black lines are left standing. Lines are fairly broad, with angular, knife-cut edges; cross-hatching, where present, leaves white lozenge-shaped gaps. |
| `wood_engraving` | wood engraving (relief, end grain) | Hard end-grain wood is cut with gravers. Tone is made of very fine, closely spaced white lines and dots cut into black, often in regular tint lines. |

## About the queries

- There are 38 queries, `q01` … `q38`, in random order. Each comes from a different print.
- No query print appears among the references. The images come from two museums; for engraving, etching and lithograph the queries and the references come from different museums.
- Every query print is catalogued by its museum with a single technique from the list above (no mixed or combined techniques).
- Class frequencies among the queries are arbitrary. A class may appear several times, once, or not at all.
- Crops were placed on areas with marks, away from signatures, inscriptions and plate edges. The prints date from the late 15th to the 20th century.

## Image preprocessing

All images, queries and references, were processed in the same way:

- **Common physical scale: 35 µm per pixel** (within about ±10%). Each image is 512 × 512 px, a square of about 17.9 mm on the print. The native scale of each museum photograph was computed from the catalogued sheet, plate or image dimensions, and every image was reduced (Lanczos, never enlarged) to 35 µm/px.
- Converted to 8-bit grayscale (luminance).
- Contrast was normalised per image by a linear stretch that maps the 0.5th and 99.5th grey-level percentiles to 20 and 235.
- Saved as PNG with no metadata.

## Reference material

- `references/<class>/<class>_<k>.png`: 6–8 labelled crops for each of the eight classes, e.g. `references/drypoint/drypoint_2.png`.
- Each class's references come from 3–4 prints, with 1–3 crops per print.
- Reference labels are the museums' catalogued techniques.

## Input files (all under `/workspace/`)

- `queries/q01.png` … `queries/q38.png`: the 38 query crops.
- `references/…`: as described above.

## Output

Write a UTF-8 JSON file to `/workspace/answer.json`: a single JSON object whose keys are exactly the 38 query IDs `"q01"` … `"q38"`. Each value is a JSON string, one of the eight class strings listed above, written exactly as shown.

Example of the format (placeholder values only, truncated):

```json
{"q01": "<class>", "q02": "<class>", "...": "...", "q38": "<class>"}
```

## Scoring

- Binary reward `{0, 1}`. `reward = 1` if and only if all 38 queries are assigned exactly their ground-truth class.
- The ground truth is the technique recorded for each print in the museum's catalogue.
- `reward = 0` in any of these cases:
  - a missing, empty or non-UTF-8 file;
  - invalid JSON, or a root that is not an object;
  - missing, extra, duplicate or whitespace-colliding keys;
  - a non-string value, or a value outside the eight class strings.
