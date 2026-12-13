# Custom Home Screen icon

This is optional. If you leave this folder as it is, the generator draws white mountains on a background using the `accent` colour from `trip.json`.

To use your own artwork, export the same square image at each of the three sizes below. An opaque background and some space around the artwork work best.

- `icon-180.png` — 180 × 180 px, for the iPhone and iPad Home Screen.
- `icon-192.png` — 192 × 192 px, for the browser, the dashboard header and the print guide cover.
- `icon-512.png` — 512 × 512 px, for installation in supported browsers.

Run `python build.py` after adding the icons. If your iPhone still shows the old name or artwork, remove the shortcut, open the updated page in Safari and add it to the Home Screen again.
