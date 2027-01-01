"""Read real station-kit NIFs and game diffuse maps, then make a static QA comparison.

python -B render_uv.py corrected_directory_or_one_nif [--before directory_or_one_nif]
Use --parts post_ext_128 platform_post_128 to override the default one-per-family view.
No game launch, no asset writes. Renders are local inspection evidence only.
"""
import argparse
import functools
import io
import math
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
QA = Path(__file__).resolve().parent
ROOT = QA.parents[2]
KIT = QA.parents[1] / "build/kit/Meshes/P1NCoaster"
GAME = Path("C:/Program Files (x86)/Steam/steamapps/common/Fallout 4/Data")
sys.path.insert(0, str(ROOT / "american-roads/src/tools"))
import nif, dx10
from ba2 import BA2

S = struct.unpack_from
MATERIALS = BA2(GAME / "DLCNukaWorld - Main.ba2")
ARCHIVE = {"paintedmetal01_d.dds":"DLCNukaWorld - Textures.ba2",
           "metalrooftrim01_d.dds":"Fallout4 - Textures1.ba2"}


@functools.lru_cache(None)
def diffuse(material):
    bgsm = MATERIALS.get(material)
    assert bgsm[:4] == b"BGSM" and S("<I4f", bgsm, 8) == (3, 0, 0, 1, 1)
    end = bgsm.lower().index(b".dds") + 4
    name = "textures\\" + bgsm[bgsm.rindex(b"\0", 0, end) + 1:end].decode().replace("/", "\\").lower()
    archive = ARCHIVE[name.split("\\")[-1]]
    with (GAME / archive).open("rb") as src:
        _, names, entries, _, _ = dx10.read_index(src)
        info, chunks = entries[[n.lower() for n in names].index(name)]
        h, w, _, fmt = info[6:10]
        offset, size, raw, first, *_ = chunks[0]
        assert fmt in (71, 77) and first == 0
        src.seek(offset)
        data = zlib.decompress(src.read(size)) if size else src.read(raw)
        header = struct.pack("<4s7I44x", b"DDS ", 124, 0x1007, h, w, 0, 0, 1)
        header += struct.pack("<2I4s5I5I5I", 32, 4, b"DX10", 0,0,0,0,0, 0x1000,0,0,0,0, fmt,3,0,1,0)
        print(archive, name, w, h)
        return np.asarray(Image.open(io.BytesIO(header + data)).convert("RGB"))


def shapes(path):
    model = nif.Nif(path.read_bytes())
    for block, typ in zip(model.b, model.types):
        if typ != "BSTriShape":
            continue
        transform = 16 + 4 * S("<I", block, 4)[0]
        assert np.allclose(S("<13f", block, transform), [0,0,0, *np.eye(3).flat, 1])
        p = transform + 56
        shader = S("<i", block, p + 20)[0]
        material = model.str[S("<I", model.b[shader], 4)[0]]
        desc, nt, nv = S("<QIH", block, p + 28)
        stride, uv_start = (desc & 15) * 4, (desc >> 8 & 15) * 4
        assert stride == 20 and uv_start == 8
        v = np.frombuffer(block, "<f2", nv * 10, p + 46).reshape(nv, 10)
        tri = np.frombuffer(block, "<u2", nt * 3, p + 46 + nv*stride).reshape(nt, 3)
        yield v[:, :3].astype(float), v[:, 4:6].astype(float), tri, diffuse(material)


def sample(image, uv):
    h, w = image.shape[:2]
    u, v = (uv * [w,h] - .5).T
    x, y = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = (u - x)[:,None], (v - y)[:,None]
    return ((image[y%h, x%w]*(1-a) + image[y%h,(x+1)%w]*a)*(1-b)
          + (image[(y+1)%h, x%w]*(1-a) + image[(y+1)%h,(x+1)%w]*a)*b)


def panel(path, angle, w=700, h=492, depth_offset=0):
    meshes = list(shapes(path))
    scale = w / (max(np.ptp(v[:,0]) for v, *_ in meshes) * 1.12)
    yaw, pitch = math.radians(angle), math.radians(8)
    eye = np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)])
    right = np.array([-math.cos(yaw), math.sin(yaw), 0])
    frame = np.stack((right, np.cross(right, eye), eye))
    depth = np.full((h,w), -np.inf)
    rgb = np.full((h,w,3), [32,37,43], dtype=np.uint8)
    lamp = eye * .78 - right * .55 + [0,0,.30]
    for v, uv, tri, texture in meshes:
        screen = (v + [0,0,depth_offset]) @ frame.T * scale + [w/2, h*.17, 0]
        for ix in tri:
            (x0,y0,z0),(x1,y1,z1),(x2,y2,z2) = screen[ix]
            area = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if area >= -1e-6:
                continue
            left, top = max(0,math.floor(min(x0,x1,x2))), max(0,math.floor(min(y0,y1,y2)))
            rightmost, bottom = min(w,math.ceil(max(x0,x1,x2))+1), min(h,math.ceil(max(y0,y1,y2))+1)
            if bottom <= top or rightmost <= left:
                continue
            y,x = np.mgrid[top:bottom, left:rightmost]
            a = ((x-x0)*(y2-y0)-(y-y0)*(x2-x0))/area
            b = ((x1-x0)*(y-y0)-(y1-y0)*(x-x0))/area
            c = 1-a-b
            z = z0*c+z1*a+z2*b
            show = (a>=-1e-7)&(b>=-1e-7)&(c>=-1e-7)&(z>depth[y,x])
            weights = np.stack((c[show],a[show],b[show]), axis=1)
            normal = np.cross(v[ix[1]]-v[ix[0]],v[ix[2]]-v[ix[0]])
            illumination = .77 + .61 * max(0., normal @ lamp / np.linalg.norm(normal))
            xy = (y[show], x[show])
            depth[xy] = z[show]
            rgb[xy] = np.clip(sample(texture,weights @ uv[ix])*illumination,0,255)
    assert np.count_nonzero(np.isfinite(depth)) > w*h*.2
    return Image.fromarray(rgb)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("after",type=Path)
    parser.add_argument("--before",type=Path,default=KIT)
    parser.add_argument("--angle",type=float,default=8)
    parser.add_argument("--depth",type=float,default=0,help="Move the inspection window downward in game units")
    parser.add_argument("--parts",nargs="+",default=["post_ext_128","post_ext_wide_256","platform_post_128"])
    parser.add_argument("--name",default="support_comparison")
    args = parser.parse_args()
    if args.after.is_file():
        pairs = [(args.before/args.after.name if args.before.is_dir() else args.before, args.after)]
    else:
        pairs = [(args.before/(k+".nif"), args.after/(k+".nif")) for k in args.parts]
    sheet = Image.new("RGB",(1460,100 + len(pairs)*542),(18,22,27))
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf",30)
    body = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf",21)
    for x,label in [(20,"수정 전"),(740,"수정 후")]:
        draw.text((x,8),label,font=title,fill=(238,242,246))
    for j,(before,after) in enumerate(pairs):
        y = 54 + j*542
        draw.text((20,y), before.name, font=body,fill=(177,197,216))
        for x, model in [(20,before),(740,after)]:
            sheet.paste(panel(model,args.angle,depth_offset=args.depth),(x,y+33))
    draw.text((20,sheet.height-41),"NIF 정적 비교  ·  게임 원본 디퓨즈 텍스처  ·  같은 조명과 시점  ·  게임 내 촬영 아님",font=body,fill=(172,183,195))
    destination = Path.cwd() / (Path(args.name).name + ".png")
    sheet.save(destination)
    print(destination)


if __name__=="__main__":
    main()
