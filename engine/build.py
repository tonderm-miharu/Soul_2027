"""Deterministic, staging-only build entry point for the local trip engine.

This first engine checkpoint validates and packages the canonical data model.
Dashboard and editorial renderers are intentionally not emitted until implemented.
"""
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


def build(trip_path: Path, output_path: Path) -> Path:
    trip_path = trip_path.resolve()
    output_path = output_path.resolve()
    docs_path = (ROOT / "docs").resolve()
    if output_path == ROOT or output_path == docs_path or docs_path in output_path.parents:
        raise ValueError("Output must be a staging directory outside docs/ and the repository root")
    if trip_path == output_path or output_path in trip_path.parents:
        raise ValueError("Output directory must not contain or overwrite the input trip file")

    # Import the validator from this project-local engine copy.
    from engine.validate import validate_file
    from engine.model import build_model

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
        manifest = {
            "build_kind": "canonical-renderer-model-staging",
            "schema_version": data["schema_version"],
            "engine_version": engine_version,
            "trip_id": data["trip"]["id"],
            "input_sha256": sha256(trip_path),
            "schema_sha256": sha256(ROOT / "schema" / "master-trip.schema.json"),
            "canonical_data_sha256": sha256(canonical),
            "renderer_model_sha256": sha256(model_file),
            "outputs": ["trip.canonical.json", "build-model.json"],
            "renderers": {
                "dashboard": "pending",
                "editorial_guide": "pending",
            },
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
    args = parser.parse_args()
    try:
        result = build(args.trip, args.output)
    except Exception as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 1
    print(f"Validated staging build written to: {result}")
    print("Note: dashboard and editorial guide renderers are not implemented yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
