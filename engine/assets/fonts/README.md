# Pinned local font assets

The reusable engine keeps its font files beside the renderer so generated trip sites do not depend on a CDN or on files outside the copied engine.

These files are pinned copies of the corresponding assets already maintained in `docs/fonts/` in this repository:

| Family | Local files | License |
|---|---|---|
| Inter | `inter.woff2`, `inter-latin-ext.woff2` | SIL Open Font License 1.1 (`inter-OFL.txt`) |
| Oxanium | `oxanium.woff2`, `oxanium-latin-ext.woff2` | SIL Open Font License 1.1 (`oxanium-OFL.txt`) |
| Orbitron | `orbitron.woff2` | SIL Open Font License 1.1 (`orbitron-OFL.txt`) |
| Electrolize | `electrolize.woff2` | SIL Open Font License 1.1 (`electrolize-OFL.txt`) |
| DSEG7 Classic | `DSEG7Classic-Bold.woff2` | SIL Open Font License 1.1 (`dseg-OFL.txt`) |
| Playfair Display | `PlayfairDisplay[wght].ttf`, `PlayfairDisplay-Italic[wght].ttf` | SIL Open Font License 1.1 (`playfairdisplay-OFL.txt`) |
| JetBrains Mono | `JetBrainsMono[wght].ttf` | SIL Open Font License 1.1 (`jetbrainsmono-OFL.txt`) |

The Inter, Oxanium, Orbitron, Electrolize and DSEG7 files are copied from this repository's `docs/fonts/` directory. Playfair Display and JetBrains Mono are pinned from the Google Fonts repository (`google/fonts`, `ofl/playfairdisplay` and `ofl/jetbrainsmono`); the exact upstream file blobs are preserved in Git history.

The full license texts are included next to the files. Do not remove or separate the license files when copying or redistributing these fonts.

The staging builder copies this directory into the generated site, records SHA-256 hashes for every asset in `build-manifest.json`, and includes the files in the project-scoped service-worker precache.

The editorial guide uses local Inter, Playfair Display and JetBrains Mono. Noto Serif JP is not yet bundled; Japanese/Korean serif text currently uses available system CJK fallbacks. Exact offline CJK typography parity remains open work; see the feasibility notes below.


## Noto Serif JP: feasibility and current decision

Noto Serif JP is not bundled yet. The full official Japanese variable TTF is about 57.2 MB. A self-hosted Fontsource package splits the variable font into 124 WOFF2 shards (about 7.47 MB total). A measured build-time `pyftsubset` approach produced a single WOFF2 of about 256 KB for a guide/article containing 594 distinct characters, from a 16.7 MB static source font. A 134-character sample produced about 40 KB. These are sample measurements, not guaranteed sizes for every trip.

A 1.17 MB third-party variable subset is also available, but its documented glyph coverage is ASCII, kana, JIS Level-1 kanji and only part of JIS Level-2. Do not use it as the sole font for arbitrary Japanese trip data without a missing-glyph fallback test.

**Implemented optional build path:** pass an official Noto Serif JP TTF or JP/KR TTC plus its matching OFL license to the staging builder:

```bash
python -m engine.build --trip schema/master-trip.example.json --output /tmp/trip-staging \
  --cjk-font-source /path/to/NotoSerifCJK-Regular.ttc \
  --cjk-font-license /path/to/OFL.txt
```

The build extracts text from the final rendered guide HTML (excluding scripts and styles), adds the Japanese labels emitted by CSS pseudo-elements, checks that the supplied face contains every required CJK code point, and generates a WOFF2 subset. A TTC is identified by its internal JP/KR family names; Japanese and Korean subsets are emitted only when those scripts occur in the guide. The full license is copied beside the generated font. The build manifest records source/license hashes and generated font hashes; the generated fonts are included in the existing asset hash list and service-worker precache. No runtime CDN or source-font binary is added to the repository.

The source font is deliberately an explicit build input rather than downloaded at runtime. A suitable official static collection is Noto Serif CJK Version 2.003, release tag `Serif2.003`, pinned to upstream commit `9b0f1436e455d902de067a2501422e5dc71ad16b`:

- [Official regular JP/KR/SC/TC/HK TTC](https://raw.githubusercontent.com/notofonts/noto-cjk/9b0f1436e455d902de067a2501422e5dc71ad16b/Serif/OTC/NotoSerifCJK-Regular.ttc) (26,411,360 bytes; upstream Git blob `e72653a3a41fc9a8930e0cb40af310c4472a753b`).
- [Matching official OFL license](https://raw.githubusercontent.com/notofonts/noto-cjk/9b0f1436e455d902de067a2501422e5dc71ad16b/Serif/LICENSE).

Download those exact pinned files into the local build environment or CI artifact/cache, then pass them to the CLI. Keep the downloaded file's SHA-256 with the build record; the build manifest records the actual source and license hashes. The TTC contains multiple language faces; the builder selects JP and KR by their internal family names and ignores the other language faces. The current CLI also supports a single-file JP TTF/OTF; a standalone KR file is not yet accepted.

A local, uncommitted proof-of-concept was run against the current Japan-reference and Seoul PDF text plus representative cover labels. The container's Noto Serif CJK Regular TTC was Version 2.003 (26 MB; face index 0 = JP, 1 = KR). With fontTools 4.63.0 and brotli 1.2.0, per-guide WOFF2 subsets were generated at about 80 KB for JP and 80 KB for KR for this small character set. Chromium loaded both from data URLs with no network request and embedded both subsets in the resulting PDF; the PDF text remained extractable. The PDF used Type 3 embedded glyph fonts, and any character omitted from the subset fell back to another installed font. This confirms technical feasibility, not yet a production-ready build pipeline: the exact source font, toolchain, final rendered text extraction, missing-glyph detection and offline precache behavior must be pinned and tested.

Noto CJK uses the SIL Open Font License 1.1. Preserve the full license and copyright notices with any redistributed source or generated font. The build-time source-font acquisition and reproducible offline-build strategy remain unresolved, so no font binary has been added.

References:
- [RJC Noto Serif JP measurements and pyftsubset experiment](https://www.r-jc.jp/news-blog/7564/noto-serif-jp%E3%81%AE%E4%BD%BF%E3%81%84%E6%96%B9noto-sans-jp%E3%81%AE%E8%AA%AD%E3%81%BF%E8%BE%BC%E3%81%BF%E3%81%A8%E8%BB%BD%E9%87%8F%E5%8C%96%E3%82%92%E5%AE%9F%E6%B8%AC/)
- [Official Noto CJK OFL license](https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE)
- [Official Noto Serif CJK JP variable font](https://github.com/notofonts/noto-cjk/blob/main/Serif/Variable/TTF/NotoSerifCJKjp-VF.ttf)
- [Third-party partial subset and documented character coverage](https://github.com/hiz8/Noto-Serif-CJK-JP.min)
