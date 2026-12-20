"""Use temporary, non-renderable byte fixtures. No installed pet data is read."""
import json
from pathlib import Path
import struct
import tempfile
import unittest
from zipfile import ZipFile

from build import build, validate_sheet


def header(width=1536, height=3536):
    # Deliberately only a header fixture. It never goes into a release.
    bits = (width - 1) | ((height - 1) << 14) | (1 << 28)
    return b"RIFF" + struct.pack("<I", 18) + b"WEBPVP8L" + struct.pack("<IBIB", 6, 47, bits, 0)


class TestBuild(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.pets = self.base / "pets"
        self.pet = self.pets / "example-01"
        self.pet.mkdir(parents=True)
        self.out = self.base / "output.zip"
        self.data = {"id": "example-01", "displayName": "示例", "description": "",
                     "spriteVersionNumber": 3, "spritesheetPath": "spritesheet.webp"}
        self.save_json()
        (self.pet / "spritesheet.webp").write_bytes(header())

    def save_json(self):
        (self.pet / "pet.json").write_text(json.dumps(self.data), encoding="utf-8")

    def test_allowlisted_files_and_no_overwrite(self):
        (self.pet / "personal-note.txt").write_text("not for distribution")
        self.assertEqual(build(self.pets, self.out), 1)
        with ZipFile(self.out) as z:
            self.assertEqual(set(z.namelist()), {"安装.cmd", "先读我.txt",
                "pets/example-01/pet.json", "pets/example-01/spritesheet.webp"})
            self.assertIn(b"call :copyPet example-01", z.read("安装.cmd"))
            guide = z.read("先读我.txt").decode("utf-8-sig")
            self.assertIn("MIT License", guide)
            self.assertIn("不涵盖桌宠插画", guide)
        self.assertRaises(FileExistsError, build, self.pets, self.out)

    def test_unsafe_names(self):
        for name in ("bad&echo", "bad%id", "aux", "A-1", "a b"):
            current = self.pets / name
            current.mkdir()
            self.assertRaises(ValueError, build, self.pets, self.out)
            current.rmdir()

    def test_no_remote_or_outside_image(self):
        self.data["spritesheetPath"] = "../outside.webp"
        self.save_json()
        self.assertRaises(ValueError, build, self.pets, self.out)

    def test_no_other_fields(self):
        self.data["private"] = "do not package"
        self.save_json()
        self.assertRaises(ValueError, build, self.pets, self.out)

    def test_incorrect_v3_header(self):
        self.assertRaises(ValueError, validate_sheet, header(height=1872))
        self.assertRaises(ValueError, validate_sheet, header()[:-1])

    def test_empty_directory(self):
        empty = self.base / "empty"
        empty.mkdir()
        self.assertRaises(ValueError, build, empty, self.out)


if __name__ == "__main__":
    unittest.main()
