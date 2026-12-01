"""Verify a static experiment directory against its portable SHA-256 manifest."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

SCHEMA = "szl.replay.bundle/v1"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
DEVICE = re.compile(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.I)
HEX = re.compile(r"[0-9a-f]{64}\Z")


def issue(errors, code, path, detail):
    errors.append({"code": code, "path": path, "detail": detail})


def portable(part):
    return (len(part) <= 255 and NAME.fullmatch(part) is not None
            and not part.endswith(".") and not DEVICE.match(part))


def link_or_reparse(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def load_manifest(root, errors):
    path = root / "manifest.json"
    try:
        mode = path.lstat()
        if link_or_reparse(mode) or not stat.S_ISREG(mode.st_mode):
            raise ValueError("manifest must be a regular file")
        raw = path.read_bytes()
        text = raw.decode("utf-8")
    except (OSError, ValueError) as exc:
        issue(errors, "manifest_unreadable", "manifest.json", str(exc))
        return None

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON field: {key}")
            result[key] = value
        return result

    try:
        doc = json.loads(text, object_pairs_hook=pairs)
    except (ValueError, RecursionError) as exc:
        issue(errors, "manifest_invalid", "manifest.json", str(exc))
        return None
    if not isinstance(doc, dict) or set(doc) != {"schema", "files"}:
        issue(errors, "manifest_shape", "manifest.json", "expected schema and files only")
        return None
    if doc["schema"] != SCHEMA or not isinstance(doc["files"], list) or not doc["files"]:
        issue(errors, "manifest_shape", "manifest.json", "wrong schema or empty files list")
        return None
    return doc["files"]


def valid_entry(entry, errors):
    if not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}:
        issue(errors, "entry_shape", "", "expected path, bytes, and sha256 only")
        return None
    name, size, digest = entry["path"], entry["bytes"], entry["sha256"]
    good = True
    if not isinstance(name, str) or not name or "\\" in name or name.startswith("/"):
        good = False
    else:
        parts = name.split("/")
        good = all(portable(part) for part in parts) and parts[0].casefold() != "manifest.json"
    if not good:
        issue(errors, "path_invalid", name if isinstance(name, str) else "", "unsafe or nonportable path")
        name = None
    if type(size) is not int or size < 0:
        issue(errors, "size_invalid", name or "", "bytes must be a nonnegative integer")
        good = False
    if not isinstance(digest, str) or not HEX.fullmatch(digest):
        issue(errors, "digest_invalid", name or "", "sha256 must be 64 lowercase hex characters")
        good = False
    return (name, size, digest) if good and name is not None else None


def scan(root, errors):
    found = {}

    pending = [(root, "")]
    while pending:
        directory, prefix = pending.pop()
        try:
            with os.scandir(directory) as iterator:
                entries = sorted(iterator, key=lambda item: item.name)
        except OSError as exc:
            issue(errors, "directory_unreadable", prefix, str(exc))
            continue
        names = set()
        for item in entries:
            rel = f"{prefix}/{item.name}" if prefix else item.name
            canonical = item.name.casefold()
            if not portable(item.name) or canonical in names:
                issue(errors, "nonportable_member", rel, "invalid or case-colliding name")
            names.add(canonical)
            try:
                mode = item.stat(follow_symlinks=False)
                if link_or_reparse(mode):
                    issue(errors, "symlink", rel, "links and reparse points are not allowed")
                elif stat.S_ISDIR(mode.st_mode):
                    pending.append((Path(item.path), rel))
                elif stat.S_ISREG(mode.st_mode):
                    found[rel] = Path(item.path)
                else:
                    issue(errors, "non_regular", rel, "not a regular file")
            except OSError as exc:
                issue(errors, "input_unreadable", rel, str(exc))
    found.pop("manifest.json", None)
    return found


def verify(root):
    errors, checked = [], 0
    def result(status):
        errors.sort(key=lambda error: (error["path"], error["code"], error["detail"]))
        return status, {"schema": SCHEMA, "ok": status == 0, "checked": checked, "errors": errors}

    try:
        mode = root.lstat()
        if link_or_reparse(mode) or not stat.S_ISDIR(mode.st_mode):
            raise ValueError("expected a regular directory")
    except (OSError, ValueError) as exc:
        issue(errors, "input_inaccessible", "", str(exc))
        return result(2)
    entries = load_manifest(root, errors)
    if entries is None:
        return result(2)
    expected = {}
    spellings, directories = {}, set()
    for entry in entries:
        valid = valid_entry(entry, errors)
        if valid is None:
            continue
        name, size, digest = valid
        if name in expected:
            issue(errors, "path_duplicate", name, "duplicate manifest path")
        parts = name.split("/")
        for index in range(1, len(parts) + 1):
            prefix = "/".join(parts[:index])
            if index < len(parts):
                directories.add(prefix)
            previous = spellings.setdefault(prefix.casefold(), prefix)
            if previous != prefix:
                issue(errors, "path_case_collision", prefix, "case differs across paths")
        expected[name] = (size, digest)
    for name in directories.intersection(expected):
        issue(errors, "path_conflict", name, "cannot be both a file and a directory")
    if errors:
        return result(2)
    actual = scan(root, errors)
    for name in sorted(set(expected) | set(actual)):
        if name not in actual:
            issue(errors, "file_missing", name, "manifest file is absent")
        elif name not in expected:
            issue(errors, "file_unlisted", name, "payload file is absent from manifest")
        else:
            size, digest = expected[name]
            h = hashlib.sha256()
            total = 0
            try:
                with actual[name].open("rb") as stream:
                    while block := stream.read(1024 * 1024):
                        total += len(block)
                        h.update(block)
                if total != size:
                    issue(errors, "size_mismatch", name, f"expected {size}, got {total}")
                if h.hexdigest() != digest:
                    issue(errors, "digest_mismatch", name, "SHA-256 does not match manifest")
                checked += 1
            except OSError as exc:
                issue(errors, "file_unreadable", name, str(exc))
    inaccessible = any(error["code"].endswith("unreadable") for error in errors)
    return result(2 if inaccessible else int(bool(errors)))


def main():
    parser = argparse.ArgumentParser(description="Verify an SZL replay bundle")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    status, result = verify(args.directory)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return status


if __name__ == "__main__":
    sys.exit(main())
