"""Build deterministic guide-specific CJK WOFF2 subsets from a supplied Noto Serif source font."""
from __future__ import annotations

import hashlib
import shutil
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

JP_RANGES = (
    (0x2E80, 0x2EFF), (0x2F00, 0x2FDF), (0x2FF0, 0x2FFF),
    (0x3000, 0x303F), (0x3040, 0x30FF), (0x31F0, 0x31FF),
    (0x3190, 0x319F), (0x3200, 0x32FF), (0x3300, 0x33FF),
    (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF),
    (0xFF00, 0xFFEF), (0x20000, 0x2FA1F),
)
KR_RANGES = (
    (0x1100, 0x11FF), (0x3130, 0x318F), (0xA960, 0xA97F),
    (0xAC00, 0xD7AF), (0xD7B0, 0xD7FF),
    (0x2E80, 0x2EFF), (0x2F00, 0x2FDF), (0x2FF0, 0x2FFF),
    (0x3000, 0x303F), (0x3190, 0x319F), (0x3200, 0x32FF),
    (0x3300, 0x33FF), (0x3400, 0x4DBF), (0x4E00, 0x9FFF),
    (0xF900, 0xFAFF), (0xFF00, 0xFFEF), (0x20000, 0x2FA1F),
)
HANGUL_RANGES = ((0x1100, 0x11FF), (0x3130, 0x318F), (0xA960, 0xA97F), (0xAC00, 0xD7AF), (0xD7B0, 0xD7FF))
DECORATIVE_TEXT = "文化概要目次旅"


class _VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._ignored = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript", "template"}:
            self._ignored += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript", "template"} and self._ignored:
            self._ignored -= 1

    def handle_data(self, data: str) -> None:
        if not self._ignored:
            self.parts.append(data)


def extract_guide_text(guide_html: str) -> str:
    """Extract rendered HTML text, excluding code/style, plus fixed CSS-generated Japanese labels."""
    parser = _VisibleTextParser()
    parser.feed(guide_html)
    parser.close()
    return unicodedata.normalize("NFC", " ".join(parser.parts) + " " + DECORATIVE_TEXT)


def _in_ranges(codepoint: int, ranges: tuple[tuple[int, int], ...]) -> bool:
    return any(start <= codepoint <= end for start, end in ranges)


def _family_name(font: Any) -> str:
    name_table = font["name"]
    return str(name_table.getDebugName(1) or name_table.getDebugName(16) or "")


def _open_source_faces(source: Path) -> tuple[list[tuple[str, Any]], Any | None]:
    from fontTools.ttLib import TTCollection, TTFont

    if source.suffix.lower() in {".ttc", ".otc"}:
        collection = TTCollection(str(source), lazy=False)
        faces: list[tuple[str, Any]] = []
        for face in collection.fonts:
            family = _family_name(face).upper()
            if "JP" in family:
                faces.append(("jp", face))
            elif "KR" in family:
                faces.append(("kr", face))
        if not faces:
            collection.close()
            raise ValueError("CJK font collection must expose a Noto Serif JP and/or KR face name")
        return faces, collection

    face = TTFont(str(source), lazy=False)
    family = _family_name(face).upper()
    if "JP" not in family:
        face.close()
        raise ValueError("A single-file CJK source font must identify itself as a JP face; use a JP/KR TTC for both")
    return [("jp", face)], None


def _subset_face(font: Any, codepoints: list[int], output: Path, label: str) -> None:
    from fontTools import subset

    cmap = font.getBestCmap() or {}
    missing = [codepoint for codepoint in codepoints if codepoint not in cmap]
    if missing:
        sample = ", ".join(f"U+{value:04X}" for value in missing[:12])
        raise ValueError(f"Noto Serif {label.upper()} source is missing {len(missing)} guide glyph(s): {sample}")

    options = subset.Options()
    options.flavor = "woff2"
    options.glyph_names = True
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6]
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=codepoints)
    subsetter.subset(font)

    # Freeze OpenType timestamps so the same source, text and toolchain produce stable bytes.
    font.recalcTimestamp = False
    if "head" in font:
        # Fixed OpenType-epoch timestamp (2020-01-01), avoiding wall-clock drift.
        font["head"].created = 3660681600
        font["head"].modified = 3660681600
    font.flavor = "woff2"
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(str(output))
    if output.read_bytes()[:4] != b"wOF2":
        raise RuntimeError(f"Generated CJK font is not a WOFF2 file: {output}")


def generate_cjk_subsets(
    guide_html: str,
    source_font: Path,
    license_file: Path,
    destination: Path,
) -> list[Path]:
    """Generate only the Japanese/Korean glyphs used by this guide and retain the font license."""
    source_font = source_font.resolve()
    license_file = license_file.resolve()
    if not source_font.is_file():
        raise FileNotFoundError(f"CJK source font not found: {source_font}")
    if not license_file.is_file():
        raise FileNotFoundError(f"CJK font license not found: {license_file}")

    text = extract_guide_text(guide_html)
    jp_codepoints = sorted({ord(char) for char in text if _in_ranges(ord(char), JP_RANGES)})
    kr_codepoints = sorted({ord(char) for char in text if _in_ranges(ord(char), KR_RANGES)})
    has_hangul = any(_in_ranges(value, HANGUL_RANGES) for value in map(ord, text))
    faces, collection = _open_source_faces(source_font)
    generated: list[Path] = []
    found_jp = False
    found_kr = False
    try:
        for language, face in faces:
            # Shared Han/Kana ranges are also present in the KR face map; only emit a Korean subset when Hangul is actually used.
            if language == "kr" and not has_hangul:
                continue
            codepoints = jp_codepoints if language == "jp" else kr_codepoints
            if not codepoints:
                continue
            if language == "jp":
                found_jp = True
                filename = "noto-serif-jp-subset.woff2"
            else:
                found_kr = True
                filename = "noto-serif-kr-subset.woff2"
            target = destination / filename
            _subset_face(face, codepoints, target, language)
            generated.append(target)
    finally:
        if collection is not None:
            collection.close()
        else:
            for _, face in faces:
                face.close()

    if jp_codepoints and not found_jp:
        raise ValueError("The guide contains Japanese/CJK glyphs but no Noto Serif JP face was supplied")
    if has_hangul and not found_kr:
        raise ValueError("The guide contains Hangul; supply an official Noto Serif JP/KR TTC with a KR face")
    if not generated:
        return []

    destination.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(license_file, destination / "noto-serif-cjk-OFL.txt")
    return generated + [destination / "noto-serif-cjk-OFL.txt"]


def generated_font_hashes(paths: list[Path]) -> dict[str, str]:
    result = {}
    for path in paths:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        result[path.name] = digest
    return result
