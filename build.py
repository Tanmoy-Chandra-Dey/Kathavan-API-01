#!/usr/bin/env python3
"""Build the kathavan-api release artefact.

Usage (from the repository root):

    python build.py

Output:

    dist/kathavan-api-<version>.tar.gz

The servers unpack this file into /opt/kathavan-api/releases/<version>/ and the
deploy script points /opt/kathavan-api/current at it.
"""
import datetime
import getpass
import hashlib
import io
import json
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import uuid
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
SRC = os.path.join(ROOT, "src")
STAGING = os.path.join(ROOT, "build", "staging")
SKIP_NAMES = {"Thumbs.db", "desktop.ini"}
TIDY_EXTENSIONS = {".html", ".css", ".js"}
BINARY_EXTENSIONS = {".png"}


def read_version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def syntax_check(files):
    # Fail early on a syntax error, without writing __pycache__ into the source tree.
    for rel, src in files.items():
        if rel.endswith(".py"):
            with open(src, "rb") as f:
                compile(f.read(), src, "exec")


def collect_files():
    """Return {path inside the artefact: source path}. Paths always use '/'."""
    found = {"VERSION": os.path.join(ROOT, "VERSION")}
    for dirpath, dirnames, filenames in os.walk(os.path.join(SRC, "kathavan_api")):
        dirnames[:] = [d for d in dirnames if d != "__pycache__" and not d.startswith(".")]
        for name in filenames:
            if name.startswith(".") or name.endswith((".pyc", "~")) or name in SKIP_NAMES:
                continue
            path = os.path.join(dirpath, name)
            found[os.path.relpath(path, SRC).replace(os.sep, "/")] = path
    return found


def normalise(rel, data):
    """Give text files LF line endings and tidy the front-end files."""
    ext = os.path.splitext(rel)[1]
    if ext in BINARY_EXTENSIONS:
        return data
    data = data.replace(b"\r\n", b"\n")
    if ext in TIDY_EXTENSIONS:
        # Tidy front-end files: drop trailing spaces at the end of lines.
        lines = data.decode("utf-8").split("\n")
        if lines[-1] == "":
            lines.pop()
        data = "".join(line.rstrip() + "\n" for line in lines).encode("utf-8")
    return data


def stage(files):
    if os.path.exists(STAGING):
        shutil.rmtree(STAGING)
    for rel, src in sorted(files.items()):
        dst = os.path.join(STAGING, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, "rb") as f:
            data = f.read()
        with open(dst, "wb") as f:
            f.write(normalise(rel, data))


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_metadata(version, files):
    info = {"name": "kathavan-api", "version": version, "source_date": source_date(version)}
    write_json(os.path.join(STAGING, "BUILD-INFO.json"), info)
    files = list(files) + ["BUILD-INFO.json"]
    manifest = {"files": {rel: sha256_of(os.path.join(STAGING, rel)) for rel in files}}
    write_json(os.path.join(STAGING, "MANIFEST.json"), manifest)


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, sort_keys=True)


def source_date(version):
    """SOURCE_DATE_EPOCH if set, otherwise the release date in CHANGELOG.md."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        return datetime.datetime.fromtimestamp(int(epoch), datetime.timezone.utc).date().isoformat()
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        for line in f:
            match = re.match(r"## (\S+) - (\d{4}-\d{2}-\d{2})\s*$", line)
            if match and match.group(1) == version:
                return match.group(2)
    sys.exit(f"build: no release date for {version} in CHANGELOG.md")


def git_commit():
    if not os.path.exists(os.path.join(ROOT, ".git")):
        return None
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def write_build_record(artefact):
    """Who built it and when. Kept next to the artefact, never inside it."""
    try:
        user = getpass.getuser()
    except (OSError, KeyError, ImportError):
        user = "unknown"
    write_json(os.path.join(DIST, "build-record.json"), {
        "artefact": os.path.basename(artefact),
        "sha256": sha256_of(artefact),
        "git_commit": git_commit(),
        "built_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "build_id": str(uuid.uuid4()),
        "builder": f"{user}@{platform.node()}",
        "python": sys.version,
        "source_root": ROOT,
    })


def make_tarball(version, files):
    os.makedirs(DIST, exist_ok=True)
    prefix = f"kathavan-api-{version}"
    out = os.path.join(DIST, prefix + ".tar.gz")
    mtime = source_epoch(version)
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for rel in sorted([*files, "BUILD-INFO.json", "MANIFEST.json"]):
            with open(os.path.join(STAGING, rel), "rb") as f:
                data = f.read()
            # Every header field is set here, so nothing is taken from this machine.
            member = tarfile.TarInfo(f"{prefix}/{rel}")
            member.size = len(data)
            member.mtime = mtime
            member.mode = 0o644
            member.uid = member.gid = 0
            member.uname = member.gname = ""
            tar.addfile(member, io.BytesIO(data))
    with open(out, "wb") as f:
        f.write(gzip_stored(buffer.getvalue()))
    return out


def gzip_stored(data):
    """Wrap data in gzip using uncompressed ("stored") deflate blocks.

    Compressed output can differ between zlib versions (and zlib-ng), so the
    bytes are written by hand. The header has time 0, no file name, OS unknown.
    """
    out = bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    for start in range(0, len(data), 0xFFFF):
        block = data[start:start + 0xFFFF]
        last = start + 0xFFFF >= len(data)
        out += struct.pack("<BHH", last, len(block), len(block) ^ 0xFFFF) + block
    out += struct.pack("<II", zlib.crc32(data), len(data) & 0xFFFFFFFF)
    return bytes(out)


def source_epoch(version):
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        return int(epoch)
    day = datetime.datetime.strptime(source_date(version), "%Y-%m-%d")
    return int(day.replace(tzinfo=datetime.timezone.utc).timestamp())


def main():
    version = read_version()
    files = collect_files()
    syntax_check(files)
    stage(files)
    write_metadata(version, files)
    out = make_tarball(version, files)
    write_build_record(out)
    print(f"built {os.path.relpath(out, ROOT)}")
    print(f"sha256 {sha256_of(out)}")


if __name__ == "__main__":
    main()
