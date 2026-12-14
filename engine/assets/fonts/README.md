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

**Preferred experiment:** generate a guide-specific WOFF2 subset from the exact text of the final guide using a pinned official source font and pinned fontTools/brotli versions. Include only the generated font in the project output and service-worker precache. Verify that Chromium embeds it in the A4 PDF and that the guide remains correct offline. No runtime CDN should be introduced.

A local, uncommitted proof-of-concept was run against the current Japan-reference and Seoul PDF text plus representative cover labels. The container's Noto Serif CJK Regular TTC was Version 2.003 (26 MB; face index 0 = JP, 1 = KR). With fontTools 4.63.0 and brotli 1.2.0, per-guide WOFF2 subsets were generated at about 80 KB for JP and 80 KB for KR for this small character set. Chromium loaded both from data URLs with no network request and embedded both subsets in the resulting PDF; the PDF text remained extractable. The PDF used Type 3 embedded glyph fonts, and any character omitted from the subset fell back to another installed font. This confirms technical feasibility, not yet a production-ready build pipeline: the exact source font, toolchain, final rendered text extraction, missing-glyph detection and offline precache behavior must be pinned and tested.

Noto CJK uses the SIL Open Font License 1.1. Preserve the full license and copyright notices with any redistributed source or generated font. The build-time source-font acquisition and reproducible offline-build strategy remain unresolved, so no font binary has been added.

References:
- [RJC Noto Serif JP measurements and pyftsubset experiment](https://www.r-jc.jp/news-blog/7564/noto-serif-jp%E3%81%AE%E4%BD%BF%E3%81%84%E6%96%B9noto-sans-jp%E3%81%AE%E8%AA%AD%E3%81%BF%E8%BE%BC%E3%81%BF%E3%81%A8%E8%BB%BD%E9%87%8F%E5%8C%96%E3%82%92%E5%AE%9F%E6%B8%AC/)
- [Official Noto CJK OFL license](https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE)
- [Official Noto Serif CJK JP variable font](https://github.com/notofonts/noto-cjk/blob/main/Serif/Variable/TTF/NotoSerifCJKjp-VF.ttf)
- [Third-party partial subset and documented character coverage](https://github.com/hiz8/Noto-Serif-CJK-JP.min)
