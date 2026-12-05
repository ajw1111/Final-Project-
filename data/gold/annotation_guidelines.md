# Gold standard annotation guidelines

These rules govern the manual transcription of the ten sampled pages. They exist so
that the gold standard is reproducible and so that the comparison with the two engines
is fair. Every rule below was applied to p.1–p.3 and is recorded here before the
remaining seven pages are transcribed.

---

## 1. Sampling

Ten pages, stratified by ink density and page type. The strata are:

| Stratum | Density | Pages selected |
|---|---|---|
| Blank | < 0.2% | p.59, p.11 |
| Sparse | 0.2–0.9% | p.2, p.49 |
| Normal | 0.9–1.7% | p.3, p.20, p.45 |
| Dense | ≥ 1.7% | p.58, p.31, p.1 |

p.1 is the handwritten dedication and is treated as its own stratum regardless of
density. The selection is recorded in `data/pages/manifest.json`.

---

## 2. What counts as the text

The gold standard transcribes **what the page bears**, not what the author meant.

This is the single most important rule, and it is the rule on which the two engines
diverge. Where the typescript contains an error, the error is preserved.

| Page | Typescript | Gold standard | Not |
|---|---|---|---|
| p.2 | `curing` | `curing` | ~~`during`~~ |
| p.2 | `Bryan` | `Bryan` | ~~`Ryan`~~ |
| p.2 | `Apendix` | `Apendix` | ~~`Appendix`~~ |
| p.3 | `fetters` | `fetters` | ~~`fathers`~~, ~~`settlers`~~ |
| p.3 | `The Rook` | `The Rook` | ~~`The Rock`~~ |

Where the correct form is known and differs from the page, it is recorded in a
separate note, never substituted into the text.

---

## 3. Layers

The document has two layers, and they are transcribed separately.

**Typewritten layer.** The body text as struck by the typewriter. This is the base
text.

**Manuscript layer.** Handwritten corrections, insertions, underlinings, arrows, and
deletions. These record the author's later judgement about what could be said.

Manuscript material is marked inline and never merged into the body:

| Mark | Meaning | Example |
|---|---|---|
| `[[MS: text]]` | handwritten insertion | `the two [[MS: fathers]]` |
| `[[DEL: text]]` | struck through | `[[DEL: the records]]` |
| `[[MS-DEL: text]]` | handwritten deletion | `[[MS-DEL: and]]` |
| `[[UL: text]]` | underlined | `[[UL: NEUTRAL]]` |

Where a handwritten correction replaces a typewritten word, both are recorded:

```
the two fetters[[MS: fathers]]
```

The typewritten reading comes first because it is the base text. The manuscript
reading follows because it is the later judgement. Neither is discarded.

---

## 4. Layout

**Headers and page numbers** are marked, not absorbed:

```
[[HEADER: SUFFERING NEUTRAL IN TROUBLED WATERS HONGKONG 1941 - 1945]]
[[PAGE: 2]]
```

**Paragraph breaks** are preserved as blank lines. A new paragraph is any indentation
of the first line, or any clear vertical gap.

**Line breaks** within a paragraph are not preserved. The gold standard is a reading
text at paragraph level, not a diplomatic transcript at line level. This is a
deliberate choice: line-level fidelity would make the gold standard incomparable with
the engines' output, which is also paragraph-level.

**Hyphenation at line end** is preserved as typed, including the hyphen:

```
on the main- land
```

It is not merged to `mainland`. The hyphen is evidence of the line break, and merging
it would erase a difference between the engines.

---

## 5. Orthography

**Long s** (`ſ`) is normalised to `s`, and the normalisation is recorded in the page
note. This affects only a few pages.

**Curly quotes** are normalised to straight quotes. The distinction is not
historically meaningful here and is not reliably recoverable from the scan.

**Apostrophes** are preserved as typed. Where the typescript omits an apostrophe
(`writers own`), the omission is preserved. Where it supplies one (`writers' own`),
the apostrophe is preserved. The gold standard does not add or remove apostrophes.

**Capitalisation** is preserved as typed, including inconsistent capitalisation
(`Hongkong` / `Hong Kong`, `Landlord` / `landlord`).

**Spacing** is normalised to single spaces. Multiple spaces, tabs, and leading
indentation are not recorded.

---

## 6. Illegibility

| Mark | Use |
|---|---|
| `[?]` | one character or word that cannot be read |
| `[?word]` | a reading that is probable but not certain |
| `[illegible]` | a passage of more than one word that cannot be read |
| `[illegible: n words]` | as above, with an estimate of length |

Guessing is not permitted. Where a word is probable but not certain, it is marked
`[?word]` rather than given unmarked. This matters because the engines also guess, and
an unmarked guess in the gold standard would make the comparison unfair.

---

## 7. What is not transcribed

- Binding, staple marks, and paper damage
- Scanner artefacts, including the vertical streaks visible on several pages
- Marginalia that are not text (ticks, crosses, arrows without words)
- The reverse of the page, where show-through is visible

These are recorded in the page note if they affect legibility, but they are not part
of the text.

---

## 8. Page notes

Every transcribed page carries a note recording:

- the stratum and the measured ink density
- the layers present (typewritten only, or typewritten plus manuscript)
- any normalisation applied (long s, curly quotes)
- any passage marked `[illegible]` and why
- the date of transcription and the transcriber

The note is stored alongside the transcription as `pNN.note.md`.

---

## 9. Scoring

Character error rate is computed by edit distance over normalised text, with the
markup removed. Word error rate is computed over whitespace-delimited tokens.

Bootstrap confidence intervals are resampled at page level, 1,000 iterations, seed
20261204. The seed is fixed so that the intervals are reproducible.

Errors are classified by token type: personal names, place names, dates and numerals,
Latin abbreviations, and ordinary vocabulary. The classification is applied to the
gold standard, not to the engine output, so that a token is counted in the same
category for both engines.

---

## 10. Version record

| Date | Change |
|---|---|
| 2026-12-04 | Initial protocol. Applied to p.1–p.3. |
