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

The editorial guide uses local Inter, Playfair Display and JetBrains Mono. Noto Serif JP is not yet bundled because the full upstream variable font is large; Japanese serif text uses available system CJK Mincho/serif fallbacks. Exact CJK typography parity remains open work.
