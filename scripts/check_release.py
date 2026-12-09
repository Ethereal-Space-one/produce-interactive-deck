#!/usr/bin/env python3
"""Check this skill and its release archives offline, without extracting or executing them."""

import argparse
import hashlib
import json
import re
import stat
import tarfile
import zipfile
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
NAME = "produce-interactive-deck"
SKILL = ROOT / "skills" / NAME
MEMBERS = ("SKILL.md", "agents/openai.yaml", "references/run-record.md",
           "references/original-html-prompt.md")
PACKAGE_FILES = ("LICENSE", "README.md", "package.json", "cordis.patch.yml",
                 "dsh/index.mjs", "dsh/README.md")
PRIVATE_CONTENT = re.compile(
    r"file://[^\s)>]*|/(?:Users|home)/[^\s/`<>]+/|[A-Z]:[\\/]Users[\\/]"
    r"|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"
    r"|\b(?:gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{40,})\b",
    re.I,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_source():
    files = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*") if p.is_file()}
    require(files == set(MEMBERS), "Unexpected or missing canonical skill files")
    for p in [SKILL / name for name in MEMBERS] + [ROOT / name for name in PACKAGE_FILES]:
        require(p.is_file() and not p.is_symlink(), f"Missing or linked source: {p.name}")
        require(not PRIVATE_CONTENT.search(p.read_text(encoding="utf-8")),
                f"Private path or credential pattern found in {p.name}")
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    head = re.match(r"\A---\n(.+?)\n---(?:\n|$)", text, re.S)
    require(head, "Missing SKILL.md frontmatter")
    fields = dict(re.findall(r"^([\w-]+):[ \t]*(.+)$", head[1], re.M))
    require(fields.get("name") == NAME and fields.get("description", "").strip(),
            "Missing skill name or description")
    for link in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", text):
        if link.startswith(("#", "https://", "http://")):
            continue
        ref = PurePosixPath(link.split("#", 1)[0])
        require(not ref.is_absolute() and ".." not in ref.parts and (SKILL / ref).is_file(),
                f"Broken skill reference: {ref}")
    ui = (SKILL / "agents/openai.yaml").read_text(encoding="utf-8")
    for key in ("display_name", "short_description", "default_prompt"):
        require(re.search(rf"^  {key}:[ \t]*\S", ui, re.M), f"Missing UI field: {key}")


def check_archive(path, entries, expected):
    seen = set()
    for name, kind, size, read in entries:
        parts = PurePosixPath(name).parts
        require(parts and not name.startswith("/") and "\\" not in name and ".." not in parts,
                f"Unsafe member in {path.name}")
        if kind == "dir":
            require(any(target.startswith(name.rstrip("/") + "/") for target in expected),
                    f"Unexpected directory in {path.name}: {name}")
            continue
        require(kind == "file" and name in expected and name not in seen,
                f"Unexpected or duplicate member in {path.name}: {name}")
        original = expected[name]
        require(original.stat().st_size == size and original.read_bytes() == read(),
                f"Content differs in {path.name}: {name}")
        seen.add(name)
    require(seen == set(expected), f"Missing members in {path.name}: {sorted(set(expected) - seen)}")


def check_zip(path):
    expected = {f"{NAME}/{name}": SKILL / name for name in MEMBERS}
    expected[f"{NAME}/LICENSE"] = ROOT / "LICENSE"
    with zipfile.ZipFile(path) as archive:
        def entries():
            for item in archive.infolist():
                mode = stat.S_IFMT(item.external_attr >> 16)
                require(mode in (0, stat.S_IFDIR, stat.S_IFREG), "Non-regular ZIP member")
                yield item.filename, "dir" if item.is_dir() else "file", item.file_size, lambda: archive.read(item)
        check_archive(path, entries(), expected)


def check_tgz(path):
    expected = {"package/" + name: ROOT / name for name in PACKAGE_FILES}
    expected.update({f"package/skills/{NAME}/{name}": SKILL / name for name in MEMBERS})
    with tarfile.open(path, "r:gz") as archive:
        def entries():
            for item in archive:
                kind = "dir" if item.isdir() else ("file" if item.isfile() else "special")
                yield item.name, kind, item.size, lambda: archive.extractfile(item).read()
        check_archive(path, entries(), expected)


def check_digests(manifest, assets):
    hashes = {}
    for row in manifest.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64}) [ *]([^/\\]+)", row)
        require(m is not None and m[2] not in hashes, "Malformed or duplicate SHA-256 entry")
        hashes[m[2]] = m[1]
    actual = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in assets}
    require(hashes == actual, "SHA-256 entries do not match the supplied release assets")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--tgz", type=Path)
    parser.add_argument("--checksums", type=Path)
    args = parser.parse_args()
    if args.checksums and not (args.zip and args.tgz):
        parser.error("--checksums requires both --zip and --tgz")
    check_source()
    version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    if args.zip:
        require(args.zip.name == f"{NAME}-v{version}.zip", "ZIP version/filename mismatch")
        check_zip(args.zip)
    if args.tgz:
        require(args.tgz.name == f"{NAME}-dsh-{version}.tgz", "DSH version/filename mismatch")
        check_tgz(args.tgz)
    if args.checksums:
        check_digests(args.checksums, [args.zip, args.tgz])
    print("OK:", NAME, version, *(p.name for p in (args.zip, args.tgz, args.checksums) if p))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as error:
        raise SystemExit(str(error))
