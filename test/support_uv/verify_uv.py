"""Static independent audit for the post UV correction (Python 3.11+, stdlib only).

Provide --original and --staged release ZIPs and --before and --after build_station.py files.
Only the JSON report is written. No build script or game code is executed.
"""
import argparse
import ast
import difflib
import hashlib
import io
import json
import math
from pathlib import Path, PureWindowsPath
import struct
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ZIP = "WastelandCoasters-1.0.0.zip"
MAIN = "P1NCoaster - Main.ba2"
BASE_SHA = "c6fba866f4f072dcd60250b8c30db6f54165f86c90f435dbdc2bc6d017710a94"
OLD_SRC = "3c0b10386ffc011bdb3fde47021fbd4234a3a0a84b0db1a9450a5a21d431fde8"
NEW_SRC = "740a292a542950b300464792453f4043fa8e8fdf73bd1a487b770ed824fd6892"
POSTS = {
    rf"Meshes\P1NCoaster\{prefix}_{length}.nif": (width, length)
    for prefix, width, lengths in (
        ("platform_post", 16, [128, 230, 256, 512]),
        ("post_ext", 36, [128, 256, 512]),
        ("post_ext_wide", 44.5, [256, 512]),
    )
    for length in lengths
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_audit(before, after):
    data = [x.read_bytes() for x in (before, after)]
    check([sha(x) for x in data] == [OLD_SRC, NEW_SRC], "Unexpected station source version")
    old, new = [x.decode("utf-8-sig") for x in data]
    a, b = [ast.parse(x).body for x in (old, new)]
    check(len(a) == len(b), "Top-level statement count changed")
    changes = []
    for x, y in zip(a, b):
        if ast.dump(x) == ast.dump(y):
            continue
        check(isinstance(x, ast.FunctionDef) and isinstance(y, ast.FunctionDef)
              and x.name == y.name, "Unexpected top-level source change")
        changes.append(x.name)
    check(changes == ["post", "mesh", "shapes"], "Unexpected function changes")
    diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(), n=0, lineterm=""))
    return dict(before_sha256=OLD_SRC, after_sha256=NEW_SRC, changed_functions=changes,
                modified_source_ranges=[x for x in diff if x.startswith("@@")])


def read_ba2(data):
    f = io.BytesIO(data)
    magic, version, kind, count, names = struct.unpack("<4sI4sIQ", f.read(24))
    check((magic, version, kind, count) == (b"BTDX", 1, b"GNRL", 150), "Bad Main header")
    records = list(struct.iter_unpack("<16sQII4s", f.read(count * 36)))
    end = f.tell()
    f.seek(names)
    result = {}
    for metadata, offset, packed, size, tail in records:
        name = f.read(int.from_bytes(f.read(2), "little")).decode("utf-8")
        check(name not in result and offset == end, f"Invalid BA2 index at {name}")
        end = offset + (packed or size)
        block = data[offset:end]
        raw = block
        if packed:
            reader = zlib.decompressobj()
            raw = reader.decompress(block) + reader.flush()
            check(reader.eof and not reader.unused_data, f"Unexpected compressed stream at {name}")
        check(len(raw) == size, f"Wrong BA2 file size at {name}")
        result[name] = ((metadata, bool(packed), size, tail), block, raw)
    check(end == names and f.tell() == len(data), "Unexpected bytes outside BA2 data")
    return result


def shape_offsets(data):
    f = io.BytesIO(data)

    def read(fmt):
        return struct.unpack("<" + fmt, f.read(struct.calcsize("<" + fmt)))

    def string():
        return f.read(read("I")[0]).decode("latin1")

    check(f.readline() == b"Gamebryo File Format, Version 20.2.0.7\n", "Not a FO4 NIF")
    _, endian, user, count, bs = read("IBIII")
    check((endian, user, bs) == (1, 12, 130), "Unexpected NIF version")
    for _ in range(4):
        f.read(read("B")[0])
    types = [string() for _ in range(read("H")[0])]
    type_ids = read(f"{count}H")
    lengths = read(f"{count}I")
    strings = [string() for _ in range(read("II")[0])]
    f.read(read("I")[0] * 4)
    pos = f.tell()
    for k, size in zip(type_ids, lengths):
        if types[k & 0x7fff] == "BSTriShape":
            label, extras = struct.unpack_from("<II", data, pos)
            start = pos + 118 + extras * 4
            desc, nt, nv, nbytes = struct.unpack_from("<QIHI", data, start - 18)
            check((desc & 15, desc >> 8 & 15) == (5, 2), "Expected 20-byte vertices, UV at +8")
            check(nbytes == 20 * nv + 6 * nt and start + nbytes == pos + size,
                  "Unexpected shape layout")
            yield strings[label], start, nv, nt
        pos += size


def verify_mesh(name, old, new):
    """Reconstruct only the approved UV bytes from the original cylindrical geometry."""
    width, length = POSTS[name]
    stem = PureWindowsPath(name).stem
    collars = [(width+7, -length, -length+8), (width+7, -8, 0)]
    collars += [(width+3, z-3, z+3) for z in range(-128, -length, -128)]
    expected = bytearray(old)
    shapes = list(shape_offsets(old))
    check([s[0] for s in shapes] == [stem + ":0", stem + ":1"], f"Unexpected shapes in {name}")
    changes = {"shaft": 0, "collars": 0}
    for material, (label, start, nv, nt) in enumerate(shapes):
        shaft = material == int(width == 16)
        cylinders = [(width, -length+.1, -.1)] if shaft else collars
        # Each cylinder has twelve quads and two separate twelve-vertex cap fans.
        # Only the shaft shape has the 16 six-sided bolt meshes appended.
        check(nv == 72*len(cylinders) + 576*shaft and nt == 44*len(cylinders) + 320*shaft,
              f"Unexpected cylinder and bolt counts in {label}")
        for i, (diameter, bottom, top) in enumerate(cylinders):
            u0, u1 = (.125, .375) if shaft and material == 1 else (0., 1.)
            v0 = .27 if not shaft and material == 1 else bottom/128
            v1 = v0 + (top-bottom)/128
            for j in range(12):
                base = i*72 + 4*j
                tri = struct.unpack_from("<6H", old, start + nv*20 + (i*44 + 2*j)*6)
                check(tri == (base, base+1, base+2, base, base+2, base+3),
                      f"Unexpected wall triangles in {label}")
                for q, (edge, high) in enumerate(((j,0), (j+1,0), (j+1,1), (j,1))):
                    pos = start + (base+q)*20
                    angle = math.tau * edge/12
                    xyz = (diameter/2*math.sin(angle), -diameter/2*math.cos(angle),
                           top if high else bottom)
                    half_xyz = struct.unpack("<3e", struct.pack("<3e", *xyz))
                    check(struct.unpack_from("<3e", old, pos) == half_xyz,
                          f"Vertex is not on the expected cylinder in {label}")
                    uv = struct.pack("<ee", u0 + edge*(u1-u0)/12, v1 if high else v0)
                    if old[pos+8:pos+12] != uv:
                        changes["shaft" if shaft else "collars"] += 1
                    expected[pos+8:pos+12] = uv
    check(expected == new, f"Unexpected NIF bytes or incorrect wall mapping in {name}")
    return dict(name=name, before_sha256=sha(old), after_sha256=sha(new),
                changed_bytes=sum(x != y for x, y in zip(old, new)),
                changed_uv_vertices=changes, wall_quads=12*(1+len(collars)),
                unchanged_cap_vertices=24*(1+len(collars)), unchanged_bolt_vertices=576,
                unchanged_triangles=sum(s[3] for s in shapes))


def audit(source, staged):
    with source.open("rb") as a, staged.open("rb") as b:
        info = [{"bytes": f.seek(0, 2), "sha256": None} for f in (a, b)]
        for f, meta in zip((a, b), info):
            f.seek(0)
            meta["sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
        check(info[0]["sha256"] == BASE_SHA, "Wrong original release")
        with zipfile.ZipFile(a) as left, zipfile.ZipFile(b) as right:
            names = left.namelist()
            check(names == right.namelist() and len(set(names)) == len(names) == 9,
                  "ZIP path or order changed")
            other = {}
            for name in names:
                if name == MAIN:
                    continue
                with left.open(name) as x, right.open(name) as y:
                    other[name] = hashlib.file_digest(x, "sha256").hexdigest()
                    check(other[name] == hashlib.file_digest(y, "sha256").hexdigest(),
                          f"Unrelated ZIP change in {name}")
            old, new = [read_ba2(z.read(MAIN)) for z in (left, right)]
    check(list(old) == list(new), "BA2 paths or order changed")
    check({k for k in old if old[k] != new[k]} == set(POSTS), "Unexpected BA2 changes")
    meshes = []
    for name in POSTS:
        check(old[name][0] == new[name][0], f"BA2 record metadata changed for {name}")
        meshes.append(verify_mesh(name, old[name][2], new[name][2]))
    totals = {k: sum(item[k] for item in meshes) for k in (
        "changed_bytes", "wall_quads", "unchanged_cap_vertices", "unchanged_bolt_vertices",
        "unchanged_triangles")}
    totals["changed_uv_vertices"] = {k: sum(item["changed_uv_vertices"][k] for item in meshes)
                                     for k in ("shaft", "collars")}
    return dict(original=info[0], staged=info[1], unchanged_zip_files_sha256=other,
                ba2_count=len(old), unchanged_ba2_entries=len(old)-len(meshes),
                changed_nifs=len(meshes), totals=totals, meshes=meshes,
                all_non_wall_uv_bytes_identical=True, zip_crc_checked=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--original", type=Path, default=PROJECT / "dist" / ZIP)
    cli.add_argument("--staged", type=Path, required=True)
    cli.add_argument("--before", type=Path, required=True)
    cli.add_argument("--after", type=Path, default=PROJECT / "station-kit/build_station.py")
    cli.add_argument("--report", type=Path, default=Path("verified.json"))
    args = cli.parse_args()
    result = dict(scope="Static archive, NIF and source comparison. No game execution.",
                  source=source_audit(args.before, args.after), **audit(args.original, args.staged))
    with args.report.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(json.dumps(result["totals"]))
