# 5V 免 3C 实体 U 盘合规白名单与随盒文案清单

> 适用产品：《拔网线安全 AI 工坊 / 离线视频台》实体 USB 3.0 U 盘（32GB 标准版 ¥199 / 64GB 旗舰版 ¥299）
> 合规口径日期：2026-12-25 ｜ **铁律：严禁触碰 GPL 传染组件、未授权字库、复合带电 3C 配件与站外导流违禁词。**

---

## 一、随盘组件 MIT / Apache-2.0 / OFL 合规白名单

| 组件名称 | 开源协议 | 随盘分发判定 | 法定必附动作 |
| :--- | :--- | :--- | :--- |
| **`faster-whisper`** + **`CTranslate2`** | **MIT** | ✅ 允许闭源商用 | 在盘内 `notices/LICENSE_THIRD_PARTY.txt` 完整保留 MIT 版权声明 |
| **`Qwen3-TTS`**（源码与模型权重） | **Apache-2.0** | ✅ 允许闭源商用 | 保留 Apache-2.0 原文、版权信息与改动文件显著 `NOTICE` |
| **React / Vite / TypeScript / Tailwind / Node** | **MIT** | ✅ 允许闭源商用 | 保留 MIT 版权与许可文本列表 |
| **Tauri / Rust 核心** | **MIT / Apache-2.0** | ✅ 允许闭源商用 | 保留双协议声明 |
| **Python 标准库运行时（`agent-deadman-watch`、`usb_license_tool.py`）** | **PSF-2.0** | ✅ 允许商用 | 保留 Python 版权声明（仅使用标准库，零第三方强传染包） |
| **思源黑体 / 思源宋体 / 阿里巴巴普惠体 / 霞鹜文楷** | **SIL OFL / 免费商用** | ✅ 允许打包与 PDF 嵌入 | 保留 OFL 声明；仅打合规免费商用字体 |
| **WeasyPrint** *(若启用)* | **BSD-3-Clause** *(底层依赖含 LGPL)* | ⚠️ 仅动态链接 | 优先改用浏览器 `@media print` / 本机 Chrome 导出，避免静态捆绑 |

### ❌ 明令排除红牌清单（一票否决，严禁打包入盘）

| 排除组件 / 物料 | 风险性质 | 正确替代方案 |
| :--- | :--- | :--- |
| **FFmpeg（启用 `--enable-gpl --enable-libx264` / `libx265` / `nonfree`）** | **GPL v2+ 强传染**：随商业闭源盘分发将触发强制开源义务 | ① **首选**：首次使用视频功能时检测本机，引导用户自装 `brew install ffmpeg` / `winget install Gyan.FFmpeg`（不随商业盘分发）；② 或采用 `--disable-gpl --disable-nonfree` 纯 LGPL 编译版并走硬件编码器（`h264_videotoolbox` / `MediaFoundation`）动态链接 |
| **微软雅黑 / 苹方提取字体 / 未授权方正、汉仪字库** | 商用字库侵权索赔 | 改用思源黑体 / 思源宋体 / 阿里巴巴普惠体 / 霞鹜文楷 |
| **充电头 / 电源适配器 / 带锂电池配件 / 多合一充电线** | 触发 CNCA **3C（CCC）强制认证**，无证上架即罚/下架 | 礼盒内严格限定：**纯 USB 5V 无源金属 U 盘 + 纸质三件套** |
| **破解软件 / 注册机 / 网盘盗版课 / 外部爬虫脚本** | 侵犯著作权罪（《刑法》第 217 条） | 100% 自研离线模板 + 正版序列号激活卡 |
| **预存客户 API Key 或云端中转私钥** | 安全与信任红线（防 2026 木马质疑） | 仅绑定 `127.0.0.1`，默认离线零出站请求，客户自填官方 Key |

---

## 二、3C 豁免核查与 1688 采购留痕要点

- **豁免口径**：依据国家认监委《强制性产品认证目录描述与界定表》，仅 USB 5V 供电的单一功能闪存盘不在 CCC 强制认证目录内。
- **供应商必交文件**：出厂质检报告 / RoHS 环保报告电子版；旺旺聊天记录确认「足容量正品芯片、真 USB 3.0 主控（读 ≥45MB/s、写 ≥15MB/s）、支持 `f3write`/`f3read` 与 `H2testw` 全盘校验，扩容/坏块包来回运费退换、一年质保」。
- **出货门禁**：首单 10 套 **100% 全检** `verify_usb_capacity.sh --run-f3`，百套以上 10% 抽检；发现 1 个假盘整批退货。

---

## 三、随盒印刷「¥300 企业定制抵扣券」正式文案（250g–300g 哑粉卡）

> **排版约束**：绝不印“加 V / 私聊 / 某信 / 个人二维码”，统一引导至合规官方预约页二维码与企业编号核销。

```text
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
企业离线 AI 私有部署 / 自动化工作台
        ¥300 专属抵扣券
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

专属核销编号：B2B-USB-[____-____]
有效期限：自本盘购入之日起 60 个自然日内

【凭券尊享两项企业权益】
1. 免费体验一次「2 小时旧表变真演示」
   —— 提供 2 张脱敏日常 Excel 报价表 / 对账表，
      2 小时内现场还原可点击查询台与印刷级 PDF 单据样张。
2. 成交立减 ¥300
   —— 签约 ¥2,980 及以上企业定制方案
      （飞书多维表格业务台 / 本地拔网线 AI 沙箱 /
        离线口播制作台 / AI Agent 死人开关部署），
      凭本券编号直抵 ¥300。

【使用说明】
· 每家企业限用 1 张，不与其他满减券叠加，不兑换现金；
· 扫码进入官方预约登记页，或联系原购盘店铺官方客服备注编号核销；
· 承诺：所有方案不代管客户主 API Key，演示数据结项后 7 日内销毁。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 四、电商上架合规替代话术速查（微信小店 / 小红书）

| 严禁出现 | 安全合规表达 |
| :--- | :--- |
| 破解版 / 注册机 / 免授权 / 永久使用 | 自研正版工具 / 官方序列号卡 / 离线授权版 / 一年工具更新 |
| 全套软件合集 / 网盘秒发 | 预装自研离线排版与文档工具 + 实体纸质说明卡 + 实物快递发货 |
| 加 V / 私聊 / 某信 / Q群 | 店铺官方客服 / 随盒纸质《售后与企业预约卡》 |
| 龙虾盘 / 免杀 / 外挂 / 绕过风控 | 物理存储 + 断网可用本地办公工坊（仅监听 `127.0.0.1`） |
| 全网最低 / 绝对安全 / 零风险 | 实测足容 USB 3.0 / 附 `f3read` 全绿截图与开源清单校验值 |

---

## 五、盘内 `notices/LICENSE_THIRD_PARTY.txt` 署名模板

```text
This product includes third-party open-source software components.
NO GPL-licensed FFmpeg/libx264 binaries are bundled inside this distribution.

1. Python Standard Library (PSF-2.0 License)
   Copyright (c) Python Software Foundation.

2. React / Vite / TypeScript (MIT License) [when UI bundle is included]
   Copyright (c) respective authors.

3. faster-whisper & CTranslate2 (MIT License) [optional module]
   Copyright (c) SYSTRAN / OpenNMT authors.

4. Qwen3-TTS (Apache License 2.0) [optional module]
   Copyright (c) Alibaba Cloud / Qwen Team.

5. Fonts: Source Han Sans / Serif, LXGW WenKai (SIL Open Font License 1.1).

Verification & Privacy Notice:
- Local services bind strictly to 127.0.0.1.
- Offline mode performs zero outbound network requests.
- Hardware fingerprint hashing uses salted SHA-256; raw serial numbers never leave the device.
```
