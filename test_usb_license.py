#!/usr/bin/env python3
"""usb_license_tool.py 自动化验收测试（含 Node.js 原生 Ed25519 交叉验签）."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

import usb_license_tool as tool


class TestUsbEd25519License(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmpdir = tempfile.TemporaryDirectory(prefix="usb_lic_test_")
        cls.keys = tool.generate_keypair(os.path.join(cls.tmpdir.name, "keys"))
        cls.dev_a = tool.compute_device_hash(override_raw="MAC-PLATFORM-UUID-A|VOL-A")
        cls.dev_b = tool.compute_device_hash(override_raw="WIN-MACHINE-GUID-B|BOARD-B")
        cls.issued_at = datetime(2026, 12, 25, 10, 0, 0, tzinfo=timezone.utc)
        cls.lic_path = os.path.join(cls.tmpdir.name, "local_token.lic")
        cls.doc = tool.issue_license(
            private_key_path=cls.keys["private_key"],
            license_id="LIC-USB-202612-0001",
            device_hash=cls.dev_a,
            tier="usb_pro",
            grace_days=90,
            issued_at=cls.issued_at,
        )
        with open(cls.lic_path, "w", encoding="utf-8") as f:
            json.dump(cls.doc, f, ensure_ascii=False, indent=2)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmpdir.cleanup()

    def test_01_valid_verify_and_cli_exit_0(self) -> None:
        mid_time = self.issued_at + timedelta(days=30)
        code, res = tool.verify_license_doc(self.keys["public_key"], self.doc, self.dev_a, now=mid_time)
        self.assertEqual(code, tool.EXIT_OK)
        self.assertTrue(res["valid"])
        self.assertEqual(res["tier"], "usb_pro")
        self.assertAlmostEqual(res["remaining_days"], 60.0, places=2)

        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usb_license_tool.py")
        proc = subprocess.run(
            [
                sys.executable,
                script,
                "verify",
                "--public-key",
                self.keys["public_key"],
                "--license",
                self.lic_path,
                "--device-hash",
                self.dev_a,
                "--now",
                tool.format_iso(mid_time),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        self.assertTrue(out["valid"])

    def test_02_tamper_payload_rejected(self) -> None:
        tampered = json.loads(json.dumps(self.doc))
        tampered["payload"]["tier"] = "usb_enterprise"
        code, res = tool.verify_license_doc(self.keys["public_key"], tampered, self.dev_a, now=self.issued_at)
        self.assertEqual(code, tool.EXIT_BAD_SIGNATURE)
        self.assertFalse(res["valid"])

        tampered2 = json.loads(json.dumps(self.doc))
        tampered2["payload"]["offline_grace_until"] = "2099-12-31T23:59:59Z"
        code2, res2 = tool.verify_license_doc(self.keys["public_key"], tampered2, self.dev_a, now=self.issued_at)
        self.assertEqual(code2, tool.EXIT_BAD_SIGNATURE)
        self.assertFalse(res2["valid"])

    def test_03_tamper_signature_rejected(self) -> None:
        bad_sig = json.loads(json.dumps(self.doc))
        raw = bytearray(base64_decode := __import__("base64").b64decode(bad_sig["signature"]))
        raw[0] ^= 0xFF
        bad_sig["signature"] = __import__("base64").b64encode(bytes(raw)).decode("ascii")
        code, res = tool.verify_license_doc(self.keys["public_key"], bad_sig, self.dev_a, now=self.issued_at)
        self.assertEqual(code, tool.EXIT_BAD_SIGNATURE)
        self.assertFalse(res["valid"])

    def test_04_device_mismatch_rejected(self) -> None:
        code, res = tool.verify_license_doc(self.keys["public_key"], self.doc, self.dev_b, now=self.issued_at)
        self.assertEqual(code, tool.EXIT_DEVICE_MISMATCH)
        self.assertFalse(res["valid"])

    def test_05_expired_rejected(self) -> None:
        after_91_days = self.issued_at + timedelta(days=91)
        code, res = tool.verify_license_doc(self.keys["public_key"], self.doc, self.dev_a, now=after_91_days)
        self.assertEqual(code, tool.EXIT_EXPIRED)
        self.assertFalse(res["valid"])

    def test_06_clock_skew_backdate_rejected(self) -> None:
        before_1h = self.issued_at - timedelta(hours=1)
        code, res = tool.verify_license_doc(self.keys["public_key"], self.doc, self.dev_a, now=before_1h)
        self.assertEqual(code, tool.EXIT_CLOCK_SKEW)
        self.assertFalse(res["valid"])

    def test_07_cross_verify_with_node_rfc8032(self) -> None:
        node_bin = shutil.which("node")
        if not node_bin:
            self.skipTest("未安装 node，跳过交叉验签")
        msg_bytes = tool.canonical_payload_bytes(self.doc["payload"])
        js = (
            "const fs = require('fs'), crypto = require('crypto');"
            "const pub = fs.readFileSync(process.argv[1]);"
            "const msg = Buffer.from(process.argv[2], 'base64');"
            "const sig = Buffer.from(process.argv[3], 'base64');"
            "const ok = crypto.verify(null, msg, pub, sig);"
            "console.log(ok ? 'NODE_OK' : 'NODE_FAIL');"
            "process.exit(ok ? 0 : 1);"
        )
        import base64
        proc = subprocess.run(
            [node_bin, "-e", js, self.keys["public_key"], base64.b64encode(msg_bytes).decode("ascii"), self.doc["signature"]],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, f"Node 交叉验签失败: {proc.stdout} {proc.stderr}")
        self.assertIn("NODE_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
