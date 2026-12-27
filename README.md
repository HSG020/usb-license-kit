# usb-license-kit — Offline Ed25519 Hardware-Bound License & Fake-USB Capacity Audit Kit

[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Ship offline desktop tools on physical USB drives without getting pirated or burned by fake-capacity flash drives: Ed25519 air-gapped machine-bound license signing/verification + SHA-256 real-capacity audit script.**

[**中文说明 (README_CN)**](README_CN.md) · [**Quick Start**](#quick-start--usage) · [**Work With Me**](#connect--custom-projects)

![usb-license-kit CLI Preview](assets/preview.png)

---

## Included Tools

1. **`usb_license_tool.py`**: Ed25519 offline license issuer & verifier with hardware fingerprint binding and configurable expiry windows (no license server required).
2. **`verify_usb_capacity.sh`**: Physical USB flash drive authenticity & real-capacity checker (wraps `f3write`/`f3read` + random-block SHA-256 verification to catch fake expanded drives).
3. **`test_usb_license.py`**: Automated unit & integration tests.
4. **`compliance_manifest.md`**: Open-source license whitelist checklist (MIT/Apache vs. GPL boundary notes).

## Quick Start / Usage

```bash
git clone https://github.com/HSG020/usb-license-kit.git
cd usb-license-kit

# 1. Generate an Ed25519 issuer keypair
python3 usb_license_tool.py keygen --out-dir ./keys

# 2. Read the target machine's SHA-256 hardware fingerprint
DEV_HASH=$(python3 usb_license_tool.py fingerprint)

# 3. Issue a 90-day hardware-bound offline license
python3 usb_license_tool.py issue \
  --private-key ./keys/issuer_private.pem \
  --license-id LIC-2026-0001 \
  --device-hash "$DEV_HASH" \
  --tier usb_std \
  --days 90 \
  --out ./license.json

# 4. Verify offline on the client (zero network calls)
python3 usb_license_tool.py verify \
  --public-key ./keys/issuer_public.pem \
  --license ./license.json \
  --device-hash "$DEV_HASH"
```

> Keep `issuer_private.pem` strictly offline and never bundle it with customer USB drives.

## Quick Verification

```bash
python3 test_usb_license.py
bash verify_usb_capacity.sh --check-only
```

---

<!-- CONTACT:START -->
## Connect & Custom Projects

I open-source practical everyday tools freely so more builders can ship faster — while focusing my studio work on high-leverage custom builds: **AI workflow & agent systems, executive data cockpits, B2B product demo films, and interactive 3D/WebAR showcases**.

If this repo helped you, drop a ⭐ — and if you have a real business problem worth solving together, reach out anytime:

- **X / Twitter**: [@shbow77](https://x.com/shbow77) *(daily open-source drops, live build breakdowns & AI experiments)*
- **WeChat (微信)**: `DMTGAI20` *(note your project or "GitHub" when adding)*
- **Telegram**: [@kanyebow](https://t.me/kanyebow)
- **WhatsApp**: `@kanyebow`
- **Business Email**: [kanye@studio.kanyebow.com](mailto:kanye@studio.kanyebow.com)
- **Website & Portfolio**: [kanyebow.com](https://kanyebow.com) · [travisbow.com](https://travisbow.com)
- **390 Live Interactive Demos**: [demo.kanyebow.com](https://demo.kanyebow.com)
- **Ready-to-Install AI Agent Skills (Agensi.io)**: [Browse all 16 live skills (3 Free + 13 Paid) & 4 bundles](https://www.agensi.io/r/KANYEBOW?to=/creators/kanye-bow&utm_source=github)
- **Skills Comparison Hub & `llms.txt`**: [stack.travisbow.com/skills/](https://stack.travisbow.com/skills/) · [llms.txt](https://stack.travisbow.com/llms.txt)
- **Case Studies & Showreel**: [stack.travisbow.com/cases](https://stack.travisbow.com/cases)
- **中文自媒体通道**：微信公众号「**破维新境**」（回复 `开发` / `合作` / `学习` / `清单`）｜视频号「**黑士怪**」｜小红书「**小黑挖金机**」
<!-- CONTACT:END -->

---

## License

MIT License — see [LICENSE](LICENSE).
