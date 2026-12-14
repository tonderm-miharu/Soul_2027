"""Deterministic, staging-only build entry point for the local trip engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE_DIR = Path(__file__).resolve().parent
VERSION_FILE = ENGINE_DIR / "ENGINE_VERSION"
DEFAULT_OUTPUT = ROOT / ".build" / "staging"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def replace_directory(staged: Path, target: Path) -> None:
    backup = target.with_name(target.name + ".previous")
    if backup.exists():
        shutil.rmtree(backup)
    had_target = target.exists()
    if had_target:
        os.replace(target, backup)
    try:
        os.replace(staged, target)
    except Exception:
        if had_target and backup.exists():
            os.replace(backup, target)
        raise
    if backup.exists():
        shutil.rmtree(backup)


def offline_assets(trip_id: str, engine_version: str, asset_paths: list[str] | None = None) -> tuple[str, str]:
    """Return a trip-scoped offline worker and manifest with all pinned assets precached."""
    cache_version = f"{trip_id}-{engine_version}"
    precache = [
        "./itinerary.html", "./guide.html", "./manifest.webmanifest", "./trip.canonical.json",
        *[f"./{path}" for path in (asset_paths or [])],
    ]
    precache_json = json.dumps(precache, ensure_ascii=False)
    worker = f"""// Generated per trip and engine version; never deletes unrelated origin caches.
const SCOPE = self.registration.scope;
const PREFIX = "trip-engine:" + SCOPE + ":{cache_version}:";
const CACHE = PREFIX + "offline";
const PRECACHE = {precache_json};
const HOME = new URL("./itinerary.html", SCOPE).href;

self.addEventListener("install", event => {{
  event.waitUntil((async () => {{
    const cache = await caches.open(CACHE);
    try {{
      await cache.addAll(PRECACHE.map(path => new Request(new URL(path, SCOPE), {{cache:"reload"}})));
      await self.skipWaiting();
    }} catch (error) {{
      await caches.delete(CACHE);
      throw error;
    }}
  }})());
}});

self.addEventListener("activate", event => {{
  event.waitUntil((async () => {{
    const keys = await caches.keys();
    await Promise.all(keys.filter(key => key.startsWith("trip-engine:" + SCOPE + ":") && key !== CACHE).map(key => caches.delete(key)));
    await self.clients.claim();
  }})());
}});

self.addEventListener("fetch", event => {{
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin || !url.href.startsWith(SCOPE)) return;
  const isNavigation = request.mode === "navigate";
  if (!isNavigation && !PRECACHE.some(path => new URL(path, SCOPE).href === url.href)) return;
  event.respondWith((async () => {{
    const cache = await caches.open(CACHE);
    if (!isNavigation) return (await cache.match(request)) || fetch(request);
    try {{
      const response = await fetch(request, {{cache:"no-cache"}});
      if (response.ok) return response;
      return (await cache.match(request)) || (await cache.match(HOME)) || response;
    }} catch (error) {{
      return (await cache.match(request)) || (await cache.match(HOME)) || Response.error();
    }}
  }})());
}});
"""
    manifest = {
        "id": f"./?trip={trip_id}",
        "name": trip_id.replace("-", " ").title() + " Travel Itinerary",
        "short_name": trip_id[:20],
        "start_url": "./itinerary.html",
        "scope": "./",
        "display": "standalone",
        "background_color": "#0a0a0a",
        "theme_color": "#0a0a0a",
        "icons": [{
            "src": "./assets/icons/travel-itinerary.svg",
            "sizes": "any",
            "type": "image/svg+xml",
            "purpose": "any"
        }]
    }
    return worker, json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def build(
    trip_path: Path,
    output_path: Path,
    cjk_font_source: Path | None = None,
    cjk_font_license: Path | None = None,
) -> Path:
    trip_path = trip_path.resolve()
    output_path = output_path.resolve()
    if (cjk_font_source is None) != (cjk_font_license is None):
        raise ValueError("CJK font source and license must be supplied together")
    if cjk_font_source is not None:
        cjk_font_source = cjk_font_source.resolve()
        cjk_font_license = cjk_font_license.resolve()
        if not cjk_font_source.is_file() or not cjk_font_license.is_file():
            raise FileNotFoundError("CJK font source and license must both exist")
    docs_path = (ROOT / "docs").resolve()
    if output_path == ROOT or output_path == docs_path or docs_path in output_path.parents:
        raise ValueError("Output must be a staging directory outside docs/ and the repository root")
    if trip_path == output_path or output_path in trip_path.parents:
        raise ValueError("Output directory must not contain or overwrite the input trip file")

    from engine.validate import validate_file
    from engine.model import build_model, dashboard_context, guide_context
    from engine.renderers.dashboard import render_dashboard
    from engine.renderers.guide import render_guide

    validate_file(trip_path)
    data = json.loads(trip_path.read_text(encoding="utf-8"))
    engine_version = VERSION_FILE.read_text(encoding="utf-8").strip()
    if data.get("engine_version") != engine_version:
        raise ValueError(
            f"trip.json engine_version {data.get('engine_version')!r} "
            f"does not match local engine {engine_version!r}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=output_path.name + ".tmp-", dir=output_path.parent))
    try:
        canonical = temporary / "trip.canonical.json"
        canonical.write_text(
            json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        renderer_model = build_model(data)
        model_file = temporary / "build-model.json"
        model_file.write_text(
            json.dumps(renderer_model, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        dashboard_html = render_dashboard(dashboard_context(renderer_model))
        guide_html = render_guide(guide_context(renderer_model))
        assets_source = ENGINE_DIR / "assets"
        if assets_source.is_dir():
            shutil.copytree(assets_source, temporary / "assets")
        cjk_font_manifest = None
        if cjk_font_source is not None and cjk_font_license is not None:
            from engine.cjk_fonts import generate_cjk_subsets, generated_font_hashes

            font_output = temporary / "assets" / "fonts"
            generated = generate_cjk_subsets(guide_html, cjk_font_source, cjk_font_license, font_output)
            if generated:
                font_css = []
                for font_path in generated:
                    if font_path.name == "noto-serif-jp-subset.woff2":
                        family = "Noto Serif JP"
                    elif font_path.name == "noto-serif-kr-subset.woff2":
                        family = "Noto Serif KR"
                    else:
                        continue
                    font_css.append(
                        f"@font-face{{font-family:'{family}';"
                        f"src:url('./assets/fonts/{font_path.name}') format('woff2');"
                        "font-style:normal;font-weight:400;font-display:block}"
                    )
                if font_css:
                    guide_html = guide_html.replace("</style>", "\n".join(font_css) + "\n</style>", 1)
                cjk_font_manifest = {
                    "source_sha256": sha256(cjk_font_source),
                    "license_sha256": sha256(cjk_font_license),
                    "generated": generated_font_hashes(generated),
                }
        asset_files = sorted(
            path for path in (temporary / "assets").rglob("*")
            if path.is_file()
        ) if (temporary / "assets").is_dir() else []
        asset_paths = [path.relative_to(temporary).as_posix() for path in asset_files]
        asset_hashes = {path.relative_to(temporary).as_posix(): sha256(path) for path in asset_files}
        worker_text, web_manifest = offline_assets(data["trip"]["id"], engine_version, asset_paths)
        dashboard_html = dashboard_html.replace(
            "</head>",
            '<link rel="icon" type="image/svg+xml" href="./assets/icons/travel-itinerary.svg"><link rel="manifest" href="./manifest.webmanifest"></head>',
        ).replace(
            "</body>",
            '<script>if ("serviceWorker" in navigator && window.isSecureContext) navigator.serviceWorker.register("./service-worker.js").catch(() => {});</script></body>',
        )
        dashboard_file = temporary / "itinerary.html"
        guide_file = temporary / "guide.html"
        dashboard_file.write_text(dashboard_html, encoding="utf-8")
        guide_file.write_text(guide_html, encoding="utf-8")
        (temporary / "service-worker.js").write_text(worker_text, encoding="utf-8")
        (temporary / "manifest.webmanifest").write_text(web_manifest, encoding="utf-8")
        manifest = {
            "build_kind": "renderer-foundation-staging",
            "schema_version": data["schema_version"],
            "engine_version": engine_version,
            "trip_id": data["trip"]["id"],
            "input_sha256": sha256(trip_path),
            "schema_sha256": sha256(ROOT / "schema" / "master-trip.schema.json"),
            "canonical_data_sha256": sha256(canonical),
            "renderer_model_sha256": sha256(model_file),
            "dashboard_sha256": sha256(dashboard_file),
            "guide_sha256": sha256(guide_file),
            "asset_sha256": asset_hashes,
            "cjk_fonts": cjk_font_manifest,
            "outputs": ["trip.canonical.json", "build-model.json", "itinerary.html", "guide.html", "service-worker.js", "manifest.webmanifest", *asset_paths],
            "renderers": {"dashboard": "foundation", "editorial_guide": "foundation"},
            "parity_status": "dashboard_parity_in_progress_a4_reviewed",
        }
        (temporary / "build-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        replace_directory(temporary, output_path)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trip", type=Path, default=ROOT / "schema" / "master-trip.example.json")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--cjk-font-source", type=Path, help="Optional official Noto Serif JP TTF or JP/KR TTC source font")
    parser.add_argument("--cjk-font-license", type=Path, help="Matching SIL Open Font License text for the supplied CJK font")
    args = parser.parse_args()
    try:
        result = build(args.trip, args.output, args.cjk_font_source, args.cjk_font_license)
    except Exception as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 1
    print(f"Renderer foundation staging build written to: {result}")
    print("A4 guide composition has been reviewed against Japan 2026; complete dashboard visual/interaction parity remains in progress.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
