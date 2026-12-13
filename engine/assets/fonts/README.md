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

The full license texts are included next to the files. Do not remove or separate the license files when copying or redistributing these fonts.

The staging builder copies this directory into the generated site, records SHA-256 hashes for every asset in `build-manifest.json`, and includes the files in the project-scoped service-worker precache.

The editorial guide currently uses local Inter plus system serif/monospace fallbacks for Playfair Display, Noto Serif JP and JetBrains Mono. Those three typefaces are not yet bundled locally; exact typography parity and fully self-contained CJK/serif font rendering remain open work.
