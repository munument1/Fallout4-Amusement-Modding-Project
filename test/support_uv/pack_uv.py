"""Replace specified meshes in the verified Wasteland Coasters 1.0.0 English release.

python -B pack_uv.py SOURCE.zip NIF_DIRECTORY NEW.zip
Only the Main BA2 receives new data. The output and its NEW.qa.json must be new.
Run geometry/UV validation on the supplied NIFs separately.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path, PureWindowsPath
import shutil
import struct
import tempfile
import zipfile
import zlib

EXPECTED = "c6fba866f4f072dcd60250b8c30db6f54165f86c90f435dbdc2bc6d017710a94"
MAIN = "P1NCoaster - Main.ba2"
HEADER = struct.Struct("<4sI4sIQ")
RECORD = struct.Struct("<I4sIIQIII")
NIF = b"Gamebryo File Format, Version 20.2.0.7\n"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def parse_main(raw):
    magic, version, kind, count, names = HEADER.unpack_from(raw)
    require((magic, version, kind, count) == (b"BTDX", 1, b"GNRL", 150),
            "Unexpected Main BA2 header")
    pos = names
    expected_offset = HEADER.size + count * RECORD.size
    entries = {}
    for i in range(count):
        size, = struct.unpack_from("<H", raw, pos)
        pos += 2
        name = raw[pos:pos + size].decode("utf-8")
        pos += size
        require(name not in entries, f"Duplicate entry: {name}")
        start = HEADER.size + i * RECORD.size
        *_, off, packed, original, _tag = RECORD.unpack_from(raw, start)
        expected_end = off + (packed or original)
        require(off == expected_offset and expected_end <= names, f"Bad offset: {name}")
        block = raw[off:expected_end]
        blob = zlib.decompress(block) if packed else block
        require(len(blob) == original, f"Bad extracted length: {name}")
        expected_offset = expected_end
        entries[name] = (start, block, blob)
    require(pos == len(raw) and expected_offset == names, "Main BA2 length mismatch")
    return names, entries


def load_meshes(folder, entries):
    meshes = {}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() != ".nif":
            continue
        require(path.is_file() and not path.is_symlink(), f"Invalid mesh input: {path}")
        matches = [name for name in entries
                   if PureWindowsPath(name).name.casefold() == path.name.casefold()]
        require(len(matches) == 1, f"Unmatched or ambiguous mesh: {path.name}")
        name = matches[0]
        require(name not in meshes, f"Duplicate replacement for {name}")
        data = path.read_bytes()
        require(data.startswith(NIF) and len(data) > 128, f"Bad NIF header: {name}")
        require(data != entries[name][2], f"Unchanged mesh in replacement folder: {name}")
        meshes[name] = data
    require(meshes, "No replacement NIFs in the specified directory")
    return meshes


def rebuild_main(raw, names_offset, entries, meshes):
    out = bytearray(raw[:HEADER.size + RECORD.size * len(entries)])
    for name, (start, block, original) in entries.items():
        struct.pack_into("<Q", out, start + 16, len(out))
        if name in meshes:
            replacement = meshes[name]
            compressed = zlib.compress(replacement, 9)
            packed = len(compressed) if len(compressed) < len(replacement) else 0
            block = compressed if packed else replacement
            struct.pack_into("<II", out, start + 24, packed, len(replacement))
        out.extend(block)
    struct.pack_into("<Q", out, 16, len(out))
    out.extend(raw[names_offset:])
    return bytes(out)


def verify_main(raw, new, old_entries, meshes):
    names_offset, entries = parse_main(new)
    require(list(entries) == list(old_entries), "Main BA2 paths/order changed")
    require(raw[HEADER.unpack_from(raw)[-1]:] == new[names_offset:], "Name table changed")
    changed = []
    for name, (start, stored, data) in entries.items():
        _, old_stored, old_data = old_entries[name]
        for lo, hi in ((0, 16), (32, 36)):
            require(raw[start + lo:start + hi] == new[start + lo:start + hi],
                    f"Entry key/flags changed: {name}")
        require(data == meshes.get(name, old_data), f"Content mismatch: {name}")
        if name not in meshes:
            require(stored == old_stored, f"Stored data changed: {name}")
        else:
            changed.append({"path": name, "before_bytes": len(old_data), "after_bytes": len(data),
                            "before_sha256": sha(old_data), "after_sha256": sha(data)})
    return changed


def zip_hash(z, name):
    with z.open(name) as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package(source, folder, dest):
    report = dest.with_suffix(".qa.json")
    require(dest.suffix.lower() == ".zip", "Destination must be a .zip")
    require(not dest.exists() and not report.exists(), "Output or QA report already exists")
    require(dest.parent.name.casefold() != "dist", "Choose a separate staging folder")
    require(source.stat().st_size == 159397719 and file_sha(source) == EXPECTED,
            "Source size or SHA-256 differs from approved English ZIP")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".checking-") as tmp:
        work = Path(tmp) / dest.name
        with zipfile.ZipFile(source) as src:
            require(len(src.namelist()) == 9 and MAIN in src.namelist(), "Bad source entries")
            raw = src.read(MAIN)
            names_offset, old = parse_main(raw)
            meshes = load_meshes(folder, old)
            patched = rebuild_main(raw, names_offset, old, meshes)
            with zipfile.ZipFile(work, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as dst:
                dst.comment = src.comment
                for entry in src.infolist():
                    info = copy.copy(entry)
                    if info.filename == MAIN:
                        dst.writestr(info, patched, compresslevel=6)
                    else:
                        with src.open(entry) as inp, dst.open(info, "w") as out:
                            shutil.copyfileobj(inp, out, 1024 * 1024)
            with zipfile.ZipFile(work) as dst:
                require(dst.namelist() == src.namelist(), "Outer ZIP paths/order changed")
                require(dst.testzip() is None, "ZIP CRC failure")
                unchanged = {}
                for name in src.namelist():
                    if name == MAIN:
                        continue
                    digest = zip_hash(src, name)
                    require(digest == zip_hash(dst, name), f"Outer file changed: {name}")
                    unchanged[name] = digest
                main = dst.read(MAIN)
                require(patched == main, "Stored Main BA2 mismatch")
                changes = verify_main(raw, main, old, meshes)
        require(file_sha(source) == EXPECTED, "Source changed during packaging")
        result = {
            "source": {"name": source.name, "bytes": source.stat().st_size, "sha256": EXPECTED},
            "destination": {"name": dest.name, "bytes": work.stat().st_size, "sha256": file_sha(work)},
            "zip_entries": 9, "zip_verified_unchanged": len(unchanged),
            "unchanged_zip_sha256": unchanged, "changed_zip_entry": MAIN,
            "main_ba2_before_sha256": sha(raw), "main_ba2_after_sha256": sha(main),
            "ba2_entries": len(old), "ba2_verified_unchanged": len(old) - len(changes),
            "ba2_verified_replacements": len(changes), "replacements": changes,
            "zip_crc_ok": True, "paths_and_order_preserved": True,
            "verification": "Archive integrity and content comparison only"
        }
        with work.open("rb") as inp, dest.open("xb") as out:
            shutil.copyfileobj(inp, out, 1024 * 1024)
        require(file_sha(dest) == result["destination"]["sha256"], "Final ZIP mismatch")
        with report.open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(json.dumps(result["destination"]))
        print(f"Verified unchanged: {len(unchanged)} ZIP entries and {len(old)-len(changes)} "
              f"Main BA2 entries. Replaced: {len(changes)} NIFs. QA: {report}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("nif_directory", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    package(args.source.resolve(strict=True), args.nif_directory.resolve(strict=True),
            args.destination.absolute())
