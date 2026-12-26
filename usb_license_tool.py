#!/usr/bin/env python3
"""5V 免 3C 实体 U 盘防盗版 Ed25519 离网 90 天机器码绑定 License 工具箱.

仅依赖 Python 标准库 + 本机支持 Ed25519 的 OpenSSL 3/4 二进制
（自动探测 Homebrew openssl@4/openssl@3、系统 openssl）。
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import platform
import secrets
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from typing import Any

# 退出码规范
EXIT_OK = 0
EXIT_BAD_FORMAT = 9
EXIT_BAD_SIGNATURE = 10
EXIT_DEVICE_MISMATCH = 11
EXIT_EXPIRED = 12
EXIT_CLOCK_SKEW = 13

DEFAULT_SALT = "ai-workshop-usb-v1-salt-2026"
MAX_CLOCK_SKEW_SEC = 300


def detect_ed25519_openssl() -> str:
    """寻找支持 ED25519 的 openssl 可执行文件."""
    candidates: list[str] = []
    env_bin = os.environ.get("OPENSSL_BIN", "").strip()
    if env_bin:
        candidates.append(env_bin)
    candidates.extend(
        [
            "/opt/homebrew/opt/openssl/bin/openssl",
            "/opt/homebrew/opt/openssl@4/bin/openssl",
            "/opt/homebrew/opt/openssl@3/bin/openssl",
            "/usr/local/opt/openssl/bin/openssl",
            "/usr/local/opt/openssl@3/bin/openssl",
        ]
    )
    which_bin = shutil.which("openssl")
    if which_bin:
        candidates.append(which_bin)

    seen: set[str] = set()
    for bin_path in candidates:
        if not bin_path or bin_path in seen or not os.path.isfile(bin_path):
            continue
        seen.add(bin_path)
        probe = subprocess.run(
            [bin_path, "genpkey", "-algorithm", "ED25519", "-out", "/dev/null"],
            capture_output=True,
            text=True,
        )
        if probe.returncode == 0:
            return bin_path

    raise RuntimeError(
        "未检测到支持 Ed25519 的 OpenSSL 3/4。macOS 请运行 `brew install openssl` "
        "或设置环境变量 OPENSSL_BIN 指向 OpenSSL 3/4 可执行文件。"
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def format_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(text: str) -> datetime:
    clean = text.strip()
    if clean.endswith("Z"):
        clean = clean[:-1] + "+00:00"
    dt = datetime.fromisoformat(clean)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def canonical_payload_bytes(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def generate_activation_code() -> str:
    """生成 WKSH-XXXX-XXXX-XXXX 形式随盒刮刮卡激活码."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    parts = ["".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3)]
    return "WKSH-" + "-".join(parts)


def compute_device_hash(salt: str = DEFAULT_SALT, override_raw: str | None = None) -> str:
    """提取脱敏硬件指纹 SHA-256（不返回/上传任何硬件序列号原文）."""
    if override_raw is not None:
        raw_id = override_raw.strip()
    else:
        raw_parts: list[str] = []
        sys_name = platform.system()
        if sys_name == "Darwin":
            ioreg = subprocess.run(
                ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                capture_output=True,
                text=True,
            )
            for line in ioreg.stdout.splitlines():
                if "IOPlatformUUID" in line and "=" in line:
                    raw_parts.append(line.split("=")[-1].strip().strip('"'))
                    break
            disk = subprocess.run(["diskutil", "info", "/"], capture_output=True, text=True)
            for line in disk.stdout.splitlines():
                if "Volume UUID" in line and ":" in line:
                    raw_parts.append(line.split(":", 1)[1].strip())
                    break
        elif sys_name == "Linux":
            for p in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
                if os.path.isfile(p):
                    with open(p, "r", encoding="utf-8") as f:
                        raw_parts.append(f.read().strip())
                    break
        elif sys_name == "Windows":
            ps = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "(Get-ItemProperty -Path 'HKLM:\\SOFTWARE\\Microsoft\\Cryptography').MachineGuid",
                ],
                capture_output=True,
                text=True,
            )
            if ps.stdout.strip():
                raw_parts.append(ps.stdout.strip())
        if not raw_parts:
            raw_parts.append(f"fallback:{platform.node()}:{platform.machine()}")
        raw_id = "|".join(raw_parts)

    digest = hashlib.sha256(f"{salt}:{raw_id}".encode("utf-8")).hexdigest()
    return digest


def generate_keypair(out_dir: str) -> dict[str, str]:
    openssl_bin = detect_ed25519_openssl()
    os.makedirs(out_dir, exist_ok=True)
    priv_path = os.path.join(out_dir, "ed25519_private.pem")
    pub_path = os.path.join(out_dir, "ed25519_public.pem")

    subprocess.run(
        [openssl_bin, "genpkey", "-algorithm", "ED25519", "-out", priv_path],
        check=True,
        capture_output=True,
    )
    os.chmod(priv_path, 0o600)
    subprocess.run(
        [openssl_bin, "pkey", "-in", priv_path, "-pubout", "-out", pub_path],
        check=True,
        capture_output=True,
    )
    return {"openssl_bin": openssl_bin, "private_key": priv_path, "public_key": pub_path}


def sign_bytes_ed25519(private_key_path: str, message: bytes) -> str:
    openssl_bin = detect_ed25519_openssl()
    with tempfile.TemporaryDirectory(prefix="ed25519_sign_") as td:
        msg_file = os.path.join(td, "msg.bin")
        sig_file = os.path.join(td, "msg.sig")
        with open(msg_file, "wb") as f:
            f.write(message)
        res = subprocess.run(
            [
                openssl_bin,
                "pkeyutl",
                "-sign",
                "-rawin",
                "-inkey",
                private_key_path,
                "-in",
                msg_file,
                "-out",
                sig_file,
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Ed25519 签发失败: {res.stderr.strip()}")
        with open(sig_file, "rb") as f:
            sig_bytes = f.read()
    return base64.b64encode(sig_bytes).decode("ascii")


def verify_bytes_ed25519(public_key_path: str, message: bytes, signature_b64: str) -> bool:
    openssl_bin = detect_ed25519_openssl()
    try:
        sig_bytes = base64.b64decode(signature_b64.encode("ascii"), validate=True)
    except Exception:
        return False
    if len(sig_bytes) != 64:
        return False
    with tempfile.TemporaryDirectory(prefix="ed25519_ver_") as td:
        msg_file = os.path.join(td, "msg.bin")
        sig_file = os.path.join(td, "msg.sig")
        with open(msg_file, "wb") as f:
            f.write(message)
        with open(sig_file, "wb") as f:
            f.write(sig_bytes)
        res = subprocess.run(
            [
                openssl_bin,
                "pkeyutl",
                "-verify",
                "-pubin",
                "-inkey",
                public_key_path,
                "-rawin",
                "-in",
                msg_file,
                "-sigfile",
                sig_file,
            ],
            capture_output=True,
            text=True,
        )
        return res.returncode == 0


def issue_license(
    private_key_path: str,
    license_id: str,
    device_hash: str,
    tier: str = "usb_std",
    features: list[str] | None = None,
    grace_days: int = 90,
    issued_at: datetime | None = None,
    activation_code: str | None = None,
) -> dict[str, Any]:
    if tier not in ("usb_std", "usb_pro"):
        raise ValueError("tier 仅支持 usb_std 或 usb_pro")
    if len(device_hash) != 64 or not all(c in "0123456789abcdef" for c in device_hash.lower()):
        raise ValueError("device_hash 须为 64 位小写 SHA-256 十六进制串")
    now = issued_at or utc_now()
    grace_until = now + timedelta(days=int(grace_days))
    payload = {
        "schema_version": 1,
        "license_id": license_id.strip(),
        "activation_code": (activation_code or generate_activation_code()).strip(),
        "device_hash": device_hash.lower(),
        "tier": tier,
        "features": features if features is not None else (["pdf_batch", "offline_templates"] if tier == "usb_std" else ["pdf_batch", "offline_templates", "offline_tts", "feishu_bonus_1y"]),
        "issued_at": format_iso(now),
        "offline_grace_until": format_iso(grace_until),
    }
    signature = sign_bytes_ed25519(private_key_path, canonical_payload_bytes(payload))
    return {
        "alg": "Ed25519",
        "payload": payload,
        "signature": signature,
    }


def verify_license_doc(
    public_key_path: str,
    license_doc: dict[str, Any],
    expected_device_hash: str,
    now: datetime | None = None,
) -> tuple[int, dict[str, Any]]:
    if not isinstance(license_doc, dict):
        return EXIT_BAD_FORMAT, {"valid": False, "error": "bad_format", "message": "令牌不是合法 JSON 对象"}
    if license_doc.get("alg") != "Ed25519":
        return EXIT_BAD_FORMAT, {"valid": False, "error": "unsupported_alg", "message": "仅接受 Ed25519 签名算法"}
    payload = license_doc.get("payload")
    signature = license_doc.get("signature")
    if not isinstance(payload, dict) or not isinstance(signature, str):
        return EXIT_BAD_FORMAT, {"valid": False, "error": "missing_fields", "message": "缺少 payload 或 signature"}

    # 1. Ed25519 密码学验签
    if not verify_bytes_ed25519(public_key_path, canonical_payload_bytes(payload), signature):
        return EXIT_BAD_SIGNATURE, {"valid": False, "error": "bad_signature", "message": "Ed25519 签名校验失败，文件已被篡改或密钥不匹配"}

    # 2. 必填业务字段校验
    for req in ("license_id", "device_hash", "tier", "issued_at", "offline_grace_until"):
        if not payload.get(req):
            return EXIT_BAD_FORMAT, {"valid": False, "error": "missing_payload_field", "message": f"缺少字段: {req}"}

    # 3. 机器码恒定时间比对
    actual_dev = str(payload["device_hash"]).lower()
    expect_dev = expected_device_hash.lower()
    if not hmac.compare_digest(actual_dev, expect_dev):
        return EXIT_DEVICE_MISMATCH, {"valid": False, "error": "device_mismatch", "message": "当前设备机器码与绑定授权不匹配（每码默认可绑 2 台 / 年自助解绑 2 次）"}

    # 4. 离网宽限期校验
    try:
        issued_dt = parse_iso(str(payload["issued_at"]))
        grace_dt = parse_iso(str(payload["offline_grace_until"]))
    except Exception:
        return EXIT_BAD_FORMAT, {"valid": False, "error": "invalid_timestamp", "message": "时间格式无效"}

    check_now = (now or utc_now()).astimezone(timezone.utc)
    if check_now + timedelta(seconds=MAX_CLOCK_SKEW_SEC) < issued_dt:
        return EXIT_CLOCK_SKEW, {"valid": False, "error": "clock_skew", "message": "系统时间早于签发时间，请校对系统时钟"}
    if check_now > grace_dt:
        return EXIT_EXPIRED, {
            "valid": False,
            "error": "expired",
            "message": f"离网 90 天授权已于 {payload['offline_grace_until']} 到期，请联网 1 秒自动续签（历史已生成文档永不锁死）",
        }

    remaining_days = round((grace_dt - check_now).total_seconds() / 86400.0, 2)
    return EXIT_OK, {
        "valid": True,
        "license_id": payload["license_id"],
        "tier": payload["tier"],
        "features": payload.get("features", []),
        "issued_at": payload["issued_at"],
        "offline_grace_until": payload["offline_grace_until"],
        "remaining_days": remaining_days,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="5V 免 3C 实体 U 盘 Ed25519 离网 License 工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("keygen", help="生成 Ed25519 签发密钥对")
    p_gen.add_argument("--out-dir", required=True)

    p_fp = sub.add_parser("fingerprint", help="获取当前设备脱敏 SHA-256 机器码")
    p_fp.add_argument("--salt", default=DEFAULT_SALT)
    p_fp.add_argument("--override-raw", default=None)

    p_iss = sub.add_parser("issue", help="签发离网 90 天机器码绑定令牌")
    p_iss.add_argument("--private-key", required=True)
    p_iss.add_argument("--license-id", required=True)
    p_iss.add_argument("--device-hash", required=True)
    p_iss.add_argument("--tier", default="usb_std", choices=["usb_std", "usb_pro"])
    p_iss.add_argument("--features", default="")
    p_iss.add_argument("--days", type=int, default=90)
    p_iss.add_argument("--issued-at", default=None)
    p_iss.add_argument("--activation-code", default=None)
    p_iss.add_argument("--out", required=True)

    p_ver = sub.add_parser("verify", help="客户端离线验签（零网络请求）")
    p_ver.add_argument("--public-key", required=True)
    p_ver.add_argument("--license", required=True)
    p_ver.add_argument("--device-hash", required=True)
    p_ver.add_argument("--now", default=None)

    args = parser.parse_args()
    if args.cmd == "keygen":
        res = generate_keypair(args.out_dir)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.cmd == "fingerprint":
        print(compute_device_hash(salt=args.salt, override_raw=args.override_raw))
    elif args.cmd == "issue":
        features = [x.strip() for x in args.features.split(",") if x.strip()] if args.features else None
        issued_dt = parse_iso(args.issued_at) if args.issued_at else None
        doc = issue_license(
            private_key_path=args.private_key,
            license_id=args.license_id,
            device_hash=args.device_hash,
            tier=args.tier,
            features=features,
            grace_days=args.days,
            issued_at=issued_dt,
            activation_code=args.activation_code,
        )
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
        print(json.dumps({"issued": args.out, "license_id": doc["payload"]["license_id"], "offline_grace_until": doc["payload"]["offline_grace_until"]}, ensure_ascii=False))
    elif args.cmd == "verify":
        with open(args.license, "r", encoding="utf-8") as f:
            doc = json.load(f)
        now_dt = parse_iso(args.now) if args.now else None
        code, result = verify_license_doc(args.public_key, doc, args.device_hash, now=now_dt)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(code)


if __name__ == "__main__":
    main()
