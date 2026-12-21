"""Package already drawn, native-alpha frames. No network, generation, or automatic installation."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import stat
import sys

try:
    from PIL import Image, ImageDraw, ImageOps, features
except ImportError as exc:
    raise SystemExit("Use a Python 3.10+ environment with Pillow and WebP support.") from exc

W, H = 192, 208
DRAFT = ("waiting", "running", "review", "idle")
GESTURES = ("waving", "running-right", "jumping", "failed")
RUNS = ("up", "down", "up-right", "down-right")
LEFT = ("running-left", "up-left", "down-left")
ORDER = ("idle", "running-right", "running-left", "waving", "jumping", "failed",
         "waiting", "running", "review", "look-a", "look-b", "up", "down",
         "up-right", "up-left", "down-right", "down-left")
PET_FILES = ("pet.json", "spritesheet.webp")
DRAFT_FILES = ("base.png", "expressions.png", "poses.png", "preview.gif")
MATTE = (255, 249, 243)
RESAMPLE = Image.Resampling.LANCZOS


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def regular(path):
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and not getattr(st, "st_file_attributes", 0) & 0x400,
            f"Not a regular local file: {path}")
    require(0 < st.st_size <= 60_000_000, f"Unexpected file size: {path}")
    return path.read_bytes()


def dump(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def save_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def encode(image, fmt="PNG", **kwargs):
    buf = io.BytesIO()
    image.save(buf, format=fmt, **kwargs)
    return buf.getvalue()


def load_png(data):
    with Image.open(io.BytesIO(data)) as im:
        require(im.format == "PNG" and not im.is_animated and "A" in im.getbands(),
                "Need an original single-frame PNG with encoded alpha. Do not remove a background locally.")
        require(96 <= min(im.size) and im.width * im.height <= 24_000_000, "Image dimensions out of range.")
        rgba = im.convert("RGBA")
    alpha = rgba.getchannel("A")
    hist = alpha.histogram()
    area = rgba.width * rgba.height
    corners = [alpha.getpixel((x, y)) for x in (0, rgba.width - 1) for y in (0, rgba.height - 1)]
    require(max(corners) <= 16 and hist[0] > .12 * area and sum(hist[128:]) > .025 * area,
            "PNG alpha check failed. Inspect for matte, haze, clipping or an empty image.")
    return rgba


def mask(im):
    # Threshold only for locating boundaries. The original antialiasing stays in the cells.
    return im.getchannel("A").point([0] * 17 + [255] * 239)


def cuts(projection, count, label):
    # Find genuine transparent gutters near the nominal boundaries of an evenly spaced grid.
    length = len(projection)
    step = length / count
    result = [0]
    zeros = list(re.finditer(b"\0{2,}", bytes(projection)))
    for i in range(1, count):
        mid = step * i
        candidates = [(gap.start() + gap.end()) // 2 for gap in zeros
                      if abs((gap.start() + gap.end()) / 2 - mid) <= .27 * step]
        require(candidates, f"{label}: no clear gutter at division {i}. Inspect the grid before retrying.")
        result.append(min(candidates, key=lambda x: abs(x - mid)))
    return result + [length]


def cell(raw, label, rise=0):
    box = mask(raw).getbbox()
    require(box is not None, f"{label}: empty cell")
    l, t, r, b = box
    require(l > 0 and t > 0 and r < raw.width and b < raw.height, f"{label}: clipped at a cell edge")
    require(b - t >= raw.height * .36 and r - l >= raw.width * .10,
            f"{label}: figure too small or missing")
    sprite = raw.crop((l - 1, t - 1, r + 1, b + 1))
    scale = min(172 / sprite.width, 178 / sprite.height)
    sprite = sprite.resize((round(sprite.width * scale), round(sprite.height * scale)), RESAMPLE)
    out = Image.new("RGBA", (W, H))
    out.paste(sprite, ((W - sprite.width) // 2, 196 - sprite.height - rise))
    return out


def grid(data, keys, label):
    im = load_png(data)
    n = len(keys)
    require(.77 <= im.width / im.height * n / 4 <= 1.30, f"{label}: expected 4 columns and {n} rows")
    require(im.width >= 640 and im.height >= n * 144, f"{label}: resolution too low")
    ys = cuts(mask(im).getprojection()[1], n, label)
    result = {}
    for i, key in enumerate(keys):
        band = im.crop((0, ys[i], im.width, ys[i+1]))
        xs = cuts(mask(band).getprojection()[0], 4, f"{label} row {i+1}")
        raw = [band.crop((x, 0, x2, band.height)) for x, x2 in zip(xs, xs[1:])]
        bottom = [(mask(f).getbbox() or (0, 0, 0, 0))[3] for f in raw]
        poses = []
        for col, f in enumerate(raw):
            lift = 0
            if key == "jumping":
                lift = min(14, round(175 * (max(bottom) - bottom[col]) / band.height))
            poses.append(cell(f, f"{label} {key} frame {col+1}", lift))
        require(len({p.tobytes() for p in poses}) >= 2, f"{label} {key}: duplicate stills")
        result[key] = poses
    return result


def tile(im, r, c):
    return im.crop((c * W, r * H, (c+1) * W, (r+1) * H))


def pack(rows, keys, cols):
    sheet = Image.new("RGBA", (cols * W, len(keys) * H))
    for r, key in enumerate(keys):
        for c, sprite in enumerate(rows[key]):
            sheet.paste(sprite, (c * W, r * H))
    return sheet


def contact(rows, keys):
    out = Image.new("RGB", (4 * W, len(keys) * H), MATTE)
    for i, key in enumerate(keys):
        for j, frame in enumerate(rows[key]):
            x, y = j * W, i * H
            if (i+j) % 2:
                ImageDraw.Draw(out).rectangle((x, y, x+W-1, y+H-1), fill=(224, 229, 237))
            out.paste(frame, (x, y), frame.getchannel("A"))
    return encode(out)


def animation(rows, pace):
    require(math.isfinite(pace) and .5 <= pace <= 2, "Pace must be a number from 0.5 to 2.0")
    clips = [("idle", (710, 180, 130, 460)), ("waiting", (350, 210, 340, 250)),
             ("running", (300, 250, 240, 300)), ("review", (300, 230, 310, 350))]
    frames, times = [], []
    for key, durations in clips:
        for frame, ms in zip(rows[key], durations):
            bg = Image.new("RGB", (W, H), MATTE)
            bg.paste(frame, (0, 0), frame.getchannel("A"))
            frames.append(bg.resize((288, 312), RESAMPLE))
            times.append(round(ms / pace / 10) * 10)
    palette = Image.new("RGB", (288 * 4, 312 * 4))
    for i, f in enumerate(frames):
        palette.paste(f, (i % 4 * 288, i // 4 * 312))
    palette = palette.quantize(colors=256, dither=Image.Dither.NONE)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    gif = encode(frames[0], "GIF", save_all=True, append_images=frames[1:], loop=0,
                 duration=times, optimize=False, disposal=2)
    with Image.open(io.BytesIO(gif)) as decoded:
        require(decoded.n_frames >= 8 and decoded.info.get("loop") == 0, "Preview did not animate")
    return gif

def read_draft(folder):
    meta = json.loads(regular(folder / "draft.json"))
    data = {f: regular(folder / f) for f in DRAFT_FILES}
    require({k: digest(v) for k, v in data.items()} == meta["sha256"],
            "This draft changed after preview. Restore or preview a new version before using it.")
    poses = load_png(data["poses.png"])
    require(poses.size == (4*W, 4*H), "Damaged preview poses")
    rows = {k: [tile(poses, i, j) for j in range(4)] for i, k in enumerate(DRAFT)}
    return meta, data, rows


def overrides(rows, replacements, keys):
    originals = {}
    for spec in replacements:
        key, sep, filename = spec.partition("=")
        require(sep and key in keys and key not in originals, f"Invalid row override: {spec}")
        raw = regular(Path(filename))
        rows.update(grid(raw, (key,), key))
        originals[key] = raw
    return originals


def preview(args):
    require(not args.out.exists(), "Choose a fresh draft folder. Previous versions are kept.")
    if args.parent:
        require(not args.base and not args.sheet, "Use a parent OR a fresh base and expression grid.")
        previous, data, rows = read_draft(args.parent)
        name = args.name or previous["name"]
        pace = args.pace if args.pace is not None else previous["pace"]
        base, sheet = data["base.png"], data["expressions.png"]
    else:
        require(args.base and args.sheet, "Preview needs --base and --sheet, or --parent")
        name = args.name or "纯妹妹 · 新造型"
        pace = args.pace if args.pace is not None else 1
        base, sheet = regular(args.base), regular(args.sheet)
        load_png(base)
        rows = grid(sheet, DRAFT, "expressions")
    require(name.strip() and len(name) <= 64 and name.isprintable(), "Use a short, readable name.")
    patches = overrides(rows, args.row, DRAFT)
    data = {"base.png": base, "expressions.png": sheet, "poses.png": encode(pack(rows, DRAFT, 4)),
            "preview.gif": animation(rows, pace)}
    info = {"name": name, "pace": pace, "sha256": {k: digest(v) for k, v in data.items()}}
    args.out.mkdir(parents=True, exist_ok=False)
    for f, value in data.items():
        save_new(args.out / f, value)
    for key, value in patches.items():
        save_new(args.out / f"patch-{key}.png", value)
    save_new(args.out / "contact.png", contact(rows, DRAFT))
    save_new(args.out / "draft.json", dump(info))
    print("Preview only:", (args.out / "preview.gif").absolute())


def verify_atlas(content):
    require(content[:4] == b"RIFF" and content[8:16] == b"WEBPVP8L" and
            int.from_bytes(content[4:8], "little") + 8 == len(content), "Expected a lossless WebP")
    with Image.open(io.BytesIO(content)) as opened:
        require(opened.size == (8*W, 17*H) and opened.mode == "RGBA" and not opened.is_animated,
                "Expected a 1536 x 3536 static RGBA V3 sheet")
        im = opened.copy()
    invisible = im.convert("RGB")
    invisible.paste((0, 0, 0), mask=im.getchannel("A").point([0] + [255] * 255))
    require(invisible.getbbox() is None, "Unexpected color residue under transparent pixels")
    for r, key in enumerate(ORDER):
        for c in range(8):
            used = c < 4 or r in (9, 10) or (r, c) == (0, 6)
            a = tile(im, r, c).getchannel("A")
            box = a.getbbox()
            if not used:
                require(box is None, f"Unexpected ink at {r}/{c}")
            else:
                require(box and 500 < sum(a.histogram()[1:]) < W*H*.95 and
                        min(box[:2]) >= 1 and box[2] < W and box[3] < H,
                        f"Empty, clipped or opaque frame: {key} {c+1}")
    return im


def manifest(display, content):
    require(isinstance(display, str) and 1 <= len(display) <= 64 and display.isprintable(),
            "Bad display name")
    key = "chun-meimei-" + digest(display.encode("utf-8") + content)[:12]
    return {"id": key, "displayName": display, "description": "纯妹妹 · 同人卡通桌宠，含 AI 生成画面。",
            "spriteVersionNumber": 3, "spritesheetPath": "spritesheet.webp"}


def finish(args):
    require(features.check("webp"), "Pillow with WebP support is required to finish.")
    require(not args.out.exists(), "Choose a new output folder for each build.")
    info, data, rows = read_draft(args.draft)
    rows.update(grid(regular(args.motion), GESTURES, "motion"))
    rows.update(grid(regular(args.runs), RUNS, "runs"))
    if args.left:
        rows.update(grid(regular(args.left), LEFT, "left"))
    overrides(rows, args.row, GESTURES + RUNS + (LEFT if args.left else ()))
    if args.mirror_left:
        for dest, source in zip(LEFT, ("running-right", "up-right", "down-right")):
            rows[dest] = [ImageOps.mirror(f) for f in rows[source]]
    headings = ("0", "90", "180", "270")
    gaze = grid(regular(args.gaze), headings, "gaze")
    looks = [f for k in headings for f in gaze[k]]
    for spec in args.look:
        key, sep, filename = spec.partition("=")
        require(sep and key.isdigit() and 0 <= int(key) < 16, "Expected gaze index 0..15=path")
        looks[int(key)] = cell(load_png(regular(Path(filename))), "look " + key)
    rows["look-a"], rows["look-b"] = looks[:8], looks[8:]
    atlas = pack(rows, ORDER, 8)
    atlas.paste(rows["idle"][0], (6 * W, 0))
    # WebP's default optimization can fill transparent RGB from neighboring pixels.
    # Clear only invisible RGB and preserve the precise samples on disk.
    atlas.paste((0, 0, 0, 0), mask=atlas.getchannel("A").point([255] + [0] * 255))
    content = encode(atlas, "WEBP", lossless=True, quality=100, method=5, exact=True)
    im = verify_atlas(content)
    # Compare approved visible pixels against their positions after WebP decoding.
    for key in DRAFT:
        for col, ref in enumerate(rows[key]):
            actual = tile(im, ORDER.index(key), col)
            require(actual.convert("RGBa").tobytes() == ref.convert("RGBa").tobytes(),
                    f"Approved frame changed: {key} {col+1}")
    pet = manifest(info["name"], content)
    metadata = dump(pet)
    report = {"id": pet["id"], "preview": digest(data["preview.gif"]),
              "sha256": {PET_FILES[0]: digest(metadata), PET_FILES[1]: digest(content)}}
    args.out.mkdir(parents=True, exist_ok=False)
    save_new(args.out / "pet.json", metadata)
    save_new(args.out / "spritesheet.webp", content)
    save_new(args.out / "actions.png", contact(rows, [k for k in ORDER if not k.startswith("look")]))
    save_new(args.out / "gaze.png", contact({k: looks[i*4:i*4+4] for i,k in enumerate(headings)}, headings))
    save_new(args.out / "review.json", dump(report))
    print("Staged for visual review. Not installed:", args.out.absolute(), pet["id"])


def install(args):
    require(args.approved, "Ask for approval to install the chosen version first.")
    review = json.loads(regular(args.build / "review.json"))
    files = {n: regular(args.build / n) for n in PET_FILES}
    require(review["sha256"] == {n: digest(d) for n, d in files.items()},
            "Pack changed after review. Rebuild and check again.")
    chosen, _data, approved_rows = read_draft(args.draft)
    require(chosen["sha256"]["preview.gif"] == review["preview"],
            "That build does not belong to the selected preview.")
    content = files["spritesheet.webp"]
    atlas = verify_atlas(content)
    for key in DRAFT:
        for c in range(4):
            actual = tile(atlas, ORDER.index(key), c)
            require(actual.convert("RGBa").tobytes() == approved_rows[key][c].convert("RGBa").tobytes(),
                    "Installed frames would differ from the chosen draft.")
    pet = manifest(chosen["name"], content)
    require(json.loads(files["pet.json"]) == pet and pet["id"] == review["id"], "Unexpected manifest")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    require(home.is_absolute(), "CODEX_HOME must be absolute.")
    target = home / "pets" / pet["id"]
    target.parent.mkdir(parents=True, exist_ok=True)
    require(not target.parent.is_symlink() and not getattr(target.parent.lstat(), "st_file_attributes", 0) & 0x400,
            "The pets directory is a link. Check the intended path first.")
    try:
        target.mkdir()
    except FileExistsError:
        require(target.is_dir() and not target.is_symlink() and
                not getattr(target.lstat(), "st_file_attributes", 0) & 0x400 and
                all(regular(target / n) == d for n,d in files.items()), "Conflict. Existing pet preserved.")
        print("Already installed:", target)
        return
    # Write manifest last, so a failed asset copy never exposes an incomplete pet.
    for name in reversed(PET_FILES):
        save_new(target / name, files[name])
        require(regular(target / name) == files[name], f"Write check failed for {name}")
    print("Installed:", target, pet["displayName"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest="task", required=True)
    c = tasks.add_parser("check")
    c.add_argument("source", type=Path, nargs="?")
    p = tasks.add_parser("preview")
    p.add_argument("out", type=Path)
    p.add_argument("--name")
    p.add_argument("--base", type=Path)
    p.add_argument("--sheet", type=Path)
    p.add_argument("--parent", type=Path)
    p.add_argument("--row", action="append", default=[], metavar="STATE=STRIP")
    p.add_argument("--pace", type=float)
    f = tasks.add_parser("finish")
    f.add_argument("draft", type=Path)
    f.add_argument("out", type=Path)
    for flag in ("motion", "runs", "gaze"):
        f.add_argument("--" + flag, type=Path, required=True)
    g = f.add_mutually_exclusive_group(required=True)
    g.add_argument("--left", type=Path)
    g.add_argument("--mirror-left", action="store_true")
    f.add_argument("--row", action="append", default=[], metavar="STATE=STRIP")
    f.add_argument("--look", action="append", default=[], metavar="INDEX=PNG")
    i = tasks.add_parser("install")
    i.add_argument("draft", type=Path)
    i.add_argument("build", type=Path)
    i.add_argument("--approved", action="store_true")
    args = parser.parse_args()
    if args.task == "check":
        print("Python", sys.version.split()[0], "Pillow", Image.__version__, "WebP", features.check("webp"))
        if args.source:
            print("PNG alpha and size OK:", load_png(regular(args.source)).size)
    else:
        {"preview": preview, "finish": finish, "install": install}[args.task](args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Cannot continue: {error}") from None
