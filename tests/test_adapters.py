"""The third-party adapters hand each converter its input in the form its tables expect."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Stands in for Sanchaya's js/app.js: returns the code points it was given, and the font type.
FAKE_SANCHAYA = """
function convert(text, digits, direction, bilingual, font) {
  return font + ":" + Array.from(text, (c) => c.charCodeAt(0).toString(16)).join(" ");
}
"""


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class SanchayaAdapter(unittest.TestCase):
    def convert(self, layout: str, codes: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "app.js"
            app.write_text(FAKE_SANCHAYA, encoding="utf-8")
            req = json.dumps({"id": "x", "op": "read", "layout": layout, "codes": codes})
            out = subprocess.run(
                ["node", str(ROOT / "adapters" / "sanchaya" / "adapter.mjs")],
                input=req + "\n", capture_output=True, text=True, timeout=60,
                env={"SANCHAYA_JS": str(app), "PATH": shutil.which("node").rsplit("/", 1)[0]},
            )
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)["text"]

    def test_byte_keyed_tables_get_bytes(self):
        # Its Shree-Lipi, Akruti and Kan-Eng tables are keyed by byte value, so 0x8C must arrive as U+008C.
        self.assertEqual(self.convert("shree-lipi", "8C 41"), "shree:8c 41")
        self.assertEqual(self.convert("kan-eng", "9F"), "winkey:9f")

    def test_nudi_table_gets_windows_1252(self):
        # Its Nudi table is keyed by the Windows-1252 characters, so 0x8C must arrive as U+0152.
        self.assertEqual(self.convert("nudi", "8C 41"), "nudi:152 41")


if __name__ == "__main__":
    unittest.main()
