"""Port scaffold checks: config schema and the game layer constants both tools consume.

Run: python -m unittest tests.test_port_config
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SHA256 = re.compile(r"^[0-9a-f]{64}$")
HEX = re.compile(r"^0x[0-9a-fA-F]+$")


class PortConfigTest(unittest.TestCase):
    def test_modules_schema(self):
        document = json.loads((ROOT / "config/modules.json").read_text(encoding="utf-8"))
        modules = document["modules"]
        self.assertEqual([m["name"] for m in modules], ["asylum", "msvcr80", "msvcp80"])
        by_name = {m["name"]: m for m in modules}
        exe = by_name["asylum"]
        self.assertEqual(exe["file"], "ShippingPC-BmGame.exe")
        self.assertEqual(exe["base"], "0x400000")
        self.assertTrue(exe["exe"])
        self.assertEqual(exe["source"], "unpacked")
        for name in ("msvcr80", "msvcp80"):
            row = by_name[name]
            self.assertTrue(row["base"] == "TBD" or HEX.match(row["base"]), row)
            self.assertFalse(row["exe"])
        for row in modules:
            for key in ("name", "file", "sha256", "base", "exe", "path", "source"):
                self.assertIn(key, row, row)
            self.assertTrue(row["sha256"] == "TBD" or SHA256.match(row["sha256"]), row)

    def test_inputs_schema(self):
        document = json.loads((ROOT / "config/inputs.json").read_text(encoding="utf-8"))
        self.assertEqual(document["schema_version"], 1)
        self.assertEqual(document["main_module"], "Binaries/ShippingPC-BmGame.exe")
        self.assertEqual(len(document["modules"]), 3)
        for row in document["modules"]:
            for key in ("path", "size", "sha256", "machine", "image_base", "entry_point", "image_size"):
                self.assertIn(key, row, row)
            self.assertTrue(row["sha256"] == "TBD" or SHA256.match(row["sha256"]), row)

    def test_port_game_header(self):
        text = (ROOT / "android/game/port_game.h").read_text(encoding="utf-8")
        for fragment in ('#define PORT_GAME_NAME "Batman: Arkham Asylum"',
                         '#define PORT_LOG_TAG "Asylum"',
                         '#define PORT_LOG_FILE "asylum.log"',
                         '#define PORT_CRASH_FILE "asylum-crash.txt"',
                         '#define PORT_JAVA_PACKAGE "com/asylumrecomp/port"',
                         'Java_com_asylumrecomp_port_',
                         '#define PORT_GAME_ROOT "C:\\\\Games\\\\Asylum"',
                         '#define PORT_GAME_EXE "ShippingPC-BmGame.exe"',
                         '#define PORT_GAME_STORAGE "/sdcard/BatmanAsylum"',
                         '#define PORT_STEAM_APP_ID 35140u',
                         '#define PORT_HOST_STACK_SIZE (256u << 20)',
                         '#define PORT_TURNIP_SYSMEM 1'):
            self.assertIn(fragment, text, fragment)

    def test_build_json(self):
        document = json.loads((ROOT / "android/game/build.json").read_text(encoding="utf-8"))
        self.assertEqual(document["library"], "asylum")
        self.assertEqual(document["apk"], "asylum.apk")
        self.assertEqual(document["edition"], "asylum")
        self.assertIn("msvcr80", document["optnone_lines"])
        self.assertIn("msvcp80", document["optnone_lines"])
        self.assertEqual(document["wraps"], {})

    def test_steam_answers_app_id(self):
        text = (ROOT / "android/steam/steam_answers.c").read_text(encoding="utf-8")
        self.assertIn("#define APP_ID 35140u", text)

    def test_port_json(self):
        document = json.loads((ROOT / "android/port.json").read_text(encoding="utf-8"))
        self.assertEqual(document["app"]["logTag"], "Asylum")
        self.assertEqual(document["app"]["storage"], "BatmanAsylum")
        self.assertEqual(document["app"]["hooks"], "com.asylumrecomp.port.LauncherHooks")
        self.assertEqual(document["distributions"][0]["id"], "asylum")
        self.assertEqual(document["distributions"][0]["activity"], "com.asylumrecomp.port.GameActivity")

    def test_manifest_package(self):
        text = (ROOT / "android/app/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertIn('package="com.asylumrecomp.port"', text)


if __name__ == "__main__":
    unittest.main()
