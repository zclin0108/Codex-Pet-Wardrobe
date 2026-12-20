"""Package ready-made Codex desktop V3 pet directories, offline. Python 3.10+."""
import argparse
import hashlib
import json
import re
import stat
import struct
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
MANIFEST = "pet.json"
SHEET = "spritesheet.webp"
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,62}")
DEVICE = re.compile(r"(?:aux|con|nul|prn|lpt[0-9]|com[0-9])")
KEYS = {"id", "displayName", "description", "spriteVersionNumber", "spritesheetPath"}


def check_path(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError(f"Links are not accepted: {path.name}")


def read_asset(path):
    check_path(path)
    if not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes()


def validate_sheet(data):
    """Fast header check for the single-chunk lossless WebP emitted by this project."""
    if len(data) < 26 or data[:4] != b"RIFF" or data[8:16] != b"WEBPVP8L":
        raise ValueError("Expected lossless WebP with one VP8L chunk")
    if struct.unpack_from("<I", data, 4)[0] + 8 != len(data):
        raise ValueError("RIFF size mismatch")
    chunk = struct.unpack_from("<I", data, 16)[0]
    if chunk < 6 or chunk + (chunk % 2) + 20 != len(data) or data[20] != 0x2F:
        raise ValueError("Invalid VP8L chunk")
    bits = struct.unpack_from("<I", data, 21)[0]
    size = ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
    if size != (1536, 3536) or bits >> 28 != 1:
        raise ValueError("Expected V3, 1536 by 3536, with alpha")


def read_pet(directory):
    check_path(directory)
    key = directory.name
    if not ID.fullmatch(key) or DEVICE.fullmatch(key):
        raise ValueError(f"Invalid pet directory name: {key!r}")
    raw = read_asset(directory / MANIFEST)
    meta = json.loads(raw.decode("utf-8"))
    if not isinstance(meta, dict) or not set(meta) <= KEYS:
        raise ValueError(f"Unexpected manifest fields in {key}")
    if meta.get("id") != key or meta.get("spritesheetPath") != SHEET:
        raise ValueError(f"Incorrect id or spritesheetPath in {key}")
    if type(meta.get("spriteVersionNumber")) is not int or meta["spriteVersionNumber"] != 3:
        raise ValueError(f"Not a V3 pet: {key}")
    if not isinstance(meta.get("displayName"), str) or not meta["displayName"].strip():
        raise ValueError(f"Missing displayName in {key}")
    if meta.get("description") is not None and not isinstance(meta["description"], str):
        raise ValueError(f"Invalid description in {key}")
    sheet = read_asset(directory / SHEET)
    validate_sheet(sheet)
    return key, raw, sheet


def windows_launcher(rows):
    script = (HERE / "install.cmd.in").read_text(encoding="utf-8")
    # The native picker orders fresh entries by modification time, newest first.
    checks = [f"call :check {key} {len(meta)} {len(sheet)} || goto :incomplete"
              for key, meta, sheet in rows]
    copies = [f"call :copyPet {key} || goto :error" for key, _, _ in reversed(rows)]
    script = script.replace("@@CHECK@@", "\n".join(checks)).replace("@@COPY@@", "\n".join(copies))
    return (script.rstrip() + "\n").replace("\n", "\r\n").encode("utf-8")


def build(pets, output, intro=None):
    check_path(pets)
    rows = []
    for child in sorted(pets.iterdir()):
        if child.name.startswith("."):
            continue
        check_path(child)
        if child.is_dir():
            rows.append(read_pet(child))
    if not rows:
        raise ValueError("No pet directories found")
    if output.suffix.lower() != ".zip" or output.resolve().is_relative_to(pets.resolve()):
        raise ValueError("Choose a .zip outside the pets directory")
    guide = (HERE / "guide.txt").read_text(encoding="utf-8")
    if intro is not None:
        guide = read_asset(intro).decode("utf-8-sig").strip() + "\n\n" + guide
    license_text = (HERE.parent / "LICENSE").read_text(encoding="utf-8")
    guide = (guide.rstrip() + "\n\n安装脚本的许可证\n"
             "以下 MIT 许可证仅适用于工具代码，不涵盖桌宠插画、动画或人物形象。\n\n"
             + license_text.rstrip() + "\n")
    files = {
        "先读我.txt": guide.replace("\n", "\r\n").encode("utf-8-sig"),
        "安装.cmd": windows_launcher(rows),
    }
    for key, raw, sheet in rows:
        files[f"pets/{key}/{MANIFEST}"] = raw
        files[f"pets/{key}/{SHEET}"] = sheet
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x") as z:
        for name, data in files.items():
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_STORED if name.endswith(".webp") else ZIP_DEFLATED)
    with ZipFile(output) as z:
        if z.namelist() != list(files) or any(z.read(n) != b for n, b in files.items()):
            raise ValueError("ZIP verification failed")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pets", type=Path, help="directory containing only the selected pet folders")
    parser.add_argument("output", type=Path, help="new ZIP file")
    parser.add_argument("--intro", type=Path, help="optional UTF-8 note for the top of the guide")
    args = parser.parse_args()
    count = build(args.pets, args.output, args.intro)
    print(f"Packaged {count} pets in {args.output.name}")
    print("SHA256", hashlib.sha256(args.output.read_bytes()).hexdigest())
