# usb-license-kit · 离线 Ed25519 硬件防盗版授权 + 扩容 U 盘质检工具箱

> 面向离线工具分发与实体 U 盘交付的纯开源基础设施：Ed25519 离网机器码绑定签发/验签器 + 防扩容盘真容量校验脚本 + 开源合规白名单。

[**English README**](README.md) · [**快速开始**](#快速开始与常用命令) · [**联系与定制合作**](#联系我与定制合作)

![usb-license-kit 命令行预览](assets/preview.png)

## 快速开始与常用命令

```bash
git clone https://github.com/HSG020/usb-license-kit.git
cd usb-license-kit

# 1. 生成 Ed25519 签发密钥对（私钥仅保留在签发机离线保管）
python3 usb_license_tool.py keygen --out-dir ./keys

# 2. 读取目标设备的脱敏 SHA-256 硬件指纹
DEV_HASH=$(python3 usb_license_tool.py fingerprint)

# 3. 签发 90 天机器码绑定离线授权令牌
python3 usb_license_tool.py issue \
  --private-key ./keys/issuer_private.pem \
  --license-id LIC-2026-0001 \
  --device-hash "$DEV_HASH" \
  --tier usb_std \
  --days 90 \
  --out ./license.json

# 4. 客户端零网络离线验签
python3 usb_license_tool.py verify \
  --public-key ./keys/issuer_public.pem \
  --license ./license.json \
  --device-hash "$DEV_HASH"
```

## 快速自检

```bash
python3 test_usb_license.py
bash verify_usb_capacity.sh --check-only
```

---

<!-- CONTACT_CN:START -->
## 联系我与定制合作

日常顺手、通用、能帮到大家的小工具我会持续免费开源；如果你有更复杂、高价值的商业项目需要落地，欢迎直接找我聊：

- **专注方向**：企业 AI 工作流与多智能体落地 · 数据清洗与决策驾驶舱定制 · 商业产品演示片与 3D/WebAR 视觉交付
- **微信直连（WeChat）**：`DMTGAI20`（加好友备注来意或「开源」）
- **Telegram**：[@kanyebow](https://t.me/kanyebow)
- **WhatsApp**：`@kanyebow`
- **X / Twitter**：[@shbow77](https://x.com/shbow77)
- **商务合作邮箱**：[kanye@studio.kanyebow.com](mailto:kanye@studio.kanyebow.com)
- **个人官网 & 390 个在线体验站**：[kanyebow.com](https://kanyebow.com) · [travisbow.com](https://travisbow.com) · [demo.kanyebow.com](https://demo.kanyebow.com)
- **AI 技能商店与全量对比目录**：[Agensi 16 套技能（含 3 免费）与 4 套组合包](https://www.agensi.io/r/KANYEBOW?to=/creators/kanye-bow&utm_source=github_cn) · [技能对比页](https://stack.travisbow.com/skills/)
- **作品与案例展厅**：[stack.travisbow.com/cases](https://stack.travisbow.com/cases)
- **中文自媒体入口**：微信公众号「**破维新境**」（回复 `开发` / `合作` / `学习` / `清单`）｜视频号「**黑士怪**」｜小红书「**小黑挖金机**」
<!-- CONTACT_CN:END -->
