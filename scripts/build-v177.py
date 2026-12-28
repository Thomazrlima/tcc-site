#!/usr/bin/env python3
"""Reconstruct the exact archived static V177 website; no network or install."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "Halftime-V177-dist.zip"
MANIFEST = "Halftime-V177-dist-manifest.json"
RELEASE = "V177"
SITE_COMMIT = "c0ef023db817091c74e5993721f5039df940dfc4"
PUBLIC_BASE = "03866c6afea6b3e01fd8de9d300f8e80ef0b4aab"
ARCHIVE_SHA = "a9998dfa6354277cea16b288ce293f3344f08a6a9b19f3f8d1d44b6a8d9736dd"
MANIFEST_SHA = "9a855251aaa6a305a4e739427a6d2e352e59ccdde0feded438d81973407420a8"
FILE_COUNT = 3410
TOTAL_BYTES = 255658550

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def validate_path(name):
    posix = PurePosixPath(name)
    if (len(posix.parts) < 2 or posix.parts[0] != "dist" or
        any(p in (".", "..") for p in posix.parts) or
        posix.is_absolute() or "\\" in name or (os.name == "nt" and ":" in name)
        or posix.as_posix() != name):
        raise ValueError(f"Invalid archive member: {name!r}")
    return posix

def discover_archive(explicit=None):
    requested = explicit or os.environ.get("HALFTIME_RELEASE_ZIP")
    if requested:
        p = Path(requested).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Private release archive not found: {p}")
        return p
    candidates = [
        ROOT / ARCHIVE, ROOT / ".halftime-cache" / ARCHIVE,
        ROOT.parent / "tcc" / "reproducao" / "halftime-v177" / ARCHIVE,
        Path.home() / "Downloads" / ARCHIVE,
    ]
    for p in candidates:
        if p.is_file():
            return p.resolve()
    raise FileNotFoundError(f"Private release archive {ARCHIVE} not found. Attach the owner-provided archive and set HALFTIME_RELEASE_ZIP or run npm run build -- --archive /path/{ARCHIVE}. No data are downloaded from production or invented.")

def read_manifest(z, manifest_sha=MANIFEST_SHA, file_count=FILE_COUNT, total_bytes=TOTAL_BYTES,
                  site_commit=SITE_COMMIT):
    infos = z.infolist()
    names = [i.filename for i in infos]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate ZIP members")
    if any(i.is_dir() or stat.S_ISLNK(i.external_attr >> 16) for i in infos):
        raise ValueError("ZIP directories/symlinks are not allowed")
    raw = z.read(MANIFEST)
    if hashlib.sha256(raw).hexdigest() != manifest_sha:
        raise ValueError("Manifest SHA-256 mismatch")
    obj = json.loads(raw)
    if (obj.get("format") != 1 or obj.get("release") != RELEASE or
        obj.get("site_commit") != site_commit or obj.get("total_bytes") != total_bytes or
        obj.get("file_count") != file_count or len(obj.get("files", [])) != file_count):
        raise ValueError("Manifest metadata mismatch")
    rows = obj["files"]
    paths = [r["path"] for r in rows]
    if len(set(paths)) != file_count or set(names) != set(paths) | {MANIFEST}:
        raise ValueError("Archive file set does not match release")
    if sum(r["bytes"] for r in rows) != total_bytes:
        raise ValueError("Manifest size mismatch")
    for r in rows:
        validate_path(r["path"])
        if z.getinfo(r["path"]).file_size != r["bytes"]:
            raise ValueError(f"ZIP length mismatch: {r['path']}")
    return rows

def extract_verified(archive, stage, archive_sha=ARCHIVE_SHA, manifest_sha=MANIFEST_SHA,
                     file_count=FILE_COUNT, total_bytes=TOTAL_BYTES, site_commit=SITE_COMMIT):
    if sha256(archive) != archive_sha:
        raise ValueError("Archive SHA-256 mismatch; obtain the exact owner-provided release.")
    with zipfile.ZipFile(archive) as z:
        rows = read_manifest(z, manifest_sha, file_count, total_bytes, site_commit)
        for r in rows:
            name = r["path"]
            target = stage.joinpath(*validate_path(name).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as inp, target.open("xb") as out:
                shutil.copyfileobj(inp, out)
            if target.stat().st_size != r["bytes"] or sha256(target) != r["sha256"]:
                raise ValueError(f"Asset verification failed: {name}")
        (stage / MANIFEST).write_bytes(z.read(MANIFEST))
    return rows

def verify_tree(build):
    raw = (build / MANIFEST).read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA:
        raise ValueError("Build manifest SHA-256 mismatch")
    rows = json.loads(raw)["files"]
    expected = {r["path"] for r in rows}
    observed = {p.relative_to(build).as_posix() for p in (build / "dist").rglob("*") if p.is_file()}
    if observed != expected:
        raise ValueError(f"Build file set mismatch: {len(expected-observed)} missing, {len(observed-expected)} unexpected")
    for r in rows:
        p = build.joinpath(*validate_path(r["path"]).parts)
        if p.is_symlink() or p.stat().st_size != r["bytes"] or sha256(p) != r["sha256"]:
            raise ValueError(f"Build asset verification failed: {r['path']}")
    return rows

def overlay_public(stage):
    """Only apply source paths modified since the exact public V177 commit.
    The four pre-existing discrepancies stay pinned to the deployed release.
    """
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "-z", PUBLIC_BASE, "--", "dist"], cwd=ROOT
    ).decode().split("\0")
    # Add newly created non-ignored code files for development.
    changed += subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard", "-z", "--", "dist"], cwd=ROOT
    ).decode().split("\0")
    count = 0
    for name in sorted(set(changed) - {""}):
        rel = validate_path(name)
        if Path(name).suffix.lower() not in {".js", ".mjs", ".css", ".html", ".svg", ".woff", ".woff2", ".png", ".webp", ".jpg", ".jpeg"}:
            raise ValueError(f"Refusing automatic overlay of data/other file: {name}")
        src, dst = ROOT.joinpath(*rel.parts), stage.joinpath(*rel.parts)
        if src.is_symlink():
            raise ValueError(f"Refusing symlink overlay: {name}")
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        elif dst.is_file():
            dst.unlink()
        count += 1
    print(f"Development overlay applied: {count} changed source files (not the pinned exact baseline).")

def build(args):
    cache = ROOT / ".halftime-build"
    target = cache / "v177"
    if args.verify_only:
        rows = verify_tree(target)
        print(f"Verified exact V177: {len(rows)} files, {TOTAL_BYTES} bytes")
        return target / "dist"
    archive = discover_archive(args.archive)
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="staging-", dir=cache) as tmp:
        stage = Path(tmp) / "v177"
        stage.mkdir()
        rows = extract_verified(archive, stage)
        if args.overlay_public:
            overlay_public(stage)
        if target.exists():
            # Preserve earlier local builds and any local edits; no deletion.
            backup = cache / ("v177.previous-" + str(time.time_ns()))
            target.rename(backup)
            print(f"Previous build preserved at {backup.relative_to(ROOT)}")
        stage.rename(target)
    print(f"Built V177: {len(rows)} verified baseline files at {target.relative_to(ROOT)}/dist")
    return target / "dist"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", help="Exact private V177 ZIP (or HALFTIME_RELEASE_ZIP)")
    parser.add_argument("--verify-only", action="store_true", help="Verify existing exact build")
    parser.add_argument("--overlay-public", action="store_true", help="Apply public source changes for dev")
    parser.add_argument("--serve", action="store_true", help="Serve only generated local dist")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    try:
        path = build(args)
        if args.serve:
            print(f"Serving locally: http://127.0.0.1:{args.port}", flush=True)
            subprocess.run([sys.executable, "-m", "http.server", str(args.port), "--bind", "127.0.0.1", "--directory", str(path)], check=True)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, subprocess.CalledProcessError) as e:
        print(f"Build failed: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
