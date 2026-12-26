#!/usr/bin/env bash
# 1688 进货防扩容盘质检脚本（封装 f3write/f3read + 快速写入/读取校验与测速）
# 安全边界：默认仅允许对 /Volumes/ 下外置 U 盘路径执行写入校验，绝不自动格式化磁盘。
set -euo pipefail

MOUNT_PATH=""
QUICK_MB=64
CHECK_ONLY=0
RUN_F3=0
ALLOW_TEMP_DIR=0

usage() {
  cat <<'EOF'
用法：
  ./verify_usb_capacity.sh --check-only
  ./verify_usb_capacity.sh --mount /Volumes/AI_WORKSHOP [--quick-mb 64] [--run-f3]

选项：
  --check-only      仅检查本机质检工具（f3write / f3read / python3）与挂载卷列表
  --mount <path>    目标 U 盘挂载目录（默认安全校验须位于 /Volumes/ 下）
  --quick-mb <N>    快速顺序读写与 SHA-256 一致性校验文件大小（默认 64 MB）
  --run-f3          额外调用 f3write + f3read 执行全盘防扩容验收（首单 100% 必跑）
  --allow-temp-dir  仅供本地自动化自检使用（允许对 /tmp 临时目录跑快速校验）
  -h, --help        显示帮助

1688 采购旺旺必留验收红线：
  足容量正品芯片 + 真 USB 3.0 主控（顺序读 ≥45MB/s、写 ≥15MB/s），
  f3read 输出必须全部为 "Data OK" 且 LOST / Corrupted / Overwritten = 0。
  Windows 备选：免费工具 H2testw -> Write + Verify -> Test finished without errors.
  质检通过后建议手动格式化为 exFAT（128KB 分配单元），卷标：AI_WORKSHOP
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mount) MOUNT_PATH="${2:-}"; shift 2 ;;
    --quick-mb) QUICK_MB="${2:-64}"; shift 2 ;;
    --check-only) CHECK_ONLY=1; shift ;;
    --run-f3) RUN_F3=1; shift ;;
    --allow-temp-dir) ALLOW_TEMP_DIR=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "[错误] 未知参数: $1" >&2; usage; exit 2 ;;
  esac
done

echo "=== 1688 实体 U 盘防扩容质检工具 ==="
HAS_F3=1
if command -v f3write >/dev/null 2>&1 && command -v f3read >/dev/null 2>&1; then
  echo "[OK] 已检测到 f3write / f3read: $(command -v f3write)"
else
  HAS_F3=0
  echo "[提示] 未检测到 f3write / f3read（全盘防扩容必装）"
  echo "       macOS 安装命令: brew install f3"
  echo "       图形界面备选:   F3XSwift (GitHub 开源)"
  echo "       Windows 替代:   H2testw (选 all available space -> Write + Verify)"
fi

if [[ "$CHECK_ONLY" -eq 1 ]]; then
  echo "--- 当前 /Volumes 挂载卷 ---"
  ls -la /Volumes 2>/dev/null || true
  echo "--- 验收命令参考 ---"
  echo "  f3write /Volumes/AI_WORKSHOP && f3read /Volumes/AI_WORKSHOP"
  echo "  格式化指引（确认盘内无重要文件后手动执行）："
  echo "  diskutil eraseDisk ExFAT AI_WORKSHOP MBRFormat /dev/diskX"
  exit 0
fi

if [[ -z "$MOUNT_PATH" ]]; then
  echo "[错误] 请通过 --mount 指定目标 U 盘路径，或使用 --check-only 查看指引。" >&2
  exit 2
fi

if [[ ! -d "$MOUNT_PATH" ]]; then
  echo "[错误] 目标目录不存在: $MOUNT_PATH" >&2
  exit 2
fi

RESOLVED="$(cd "$MOUNT_PATH" && pwd -P)"
if [[ "$ALLOW_TEMP_DIR" -eq 1 ]]; then
  case "$RESOLVED" in
    /tmp/*|/private/tmp/*|/var/folders/*|/private/var/folders/*) ;;
    *) echo "[安全拦截] --allow-temp-dir 仅允许临时目录: $RESOLVED" >&2; exit 3 ;;
  esac
else
  case "$RESOLVED" in
    /Volumes/*) ;;
    *)
      echo "[安全拦截] 拒绝向非 /Volumes/ 路径写入: $RESOLVED" >&2
      echo "           如需对本机临时目录自检，请显式传入 --allow-temp-dir。" >&2
      exit 3
      ;;
  esac
fi

echo "--- 开始快速写入/读取校验与测速 (${QUICK_MB} MB) -> $RESOLVED ---"
TEST_FILE="$RESOLVED/.ai_workshop_qc_${RANDOM}_$$.bin"
cleanup() { rm -f "$TEST_FILE"; }
trap cleanup EXIT

python3 - "$TEST_FILE" "$QUICK_MB" <<'PY'
import hashlib, os, sys, time

path = sys.argv[1]
mb = max(1, int(sys.argv[2]))
chunk = os.urandom(1024 * 1024)  # 1MB 伪随机块，防主控压缩作弊

w_hash = hashlib.sha256()
t0 = time.perf_counter()
with open(path, "wb") as f:
    for i in range(mb):
        # 每块异或块号确保不可重复去重欺骗
        block = bytes((b ^ (i & 0xFF)) for b in chunk[:256]) + chunk[256:]
        f.write(block)
        w_hash.update(block)
    f.flush()
    os.fsync(f.fileno())
w_sec = max(time.perf_counter() - t0, 1e-6)
w_speed = mb / w_sec

r_hash = hashlib.sha256()
t1 = time.perf_counter()
with open(path, "rb") as f:
    while True:
        buf = f.read(1024 * 1024)
        if not buf:
            break
        r_hash.update(buf)
r_sec = max(time.perf_counter() - t1, 1e-6)
r_speed = mb / r_sec

print(f"[测速] 顺序写入: {w_speed:.1f} MB/s (红线 >= 15.0 MB/s)")
print(f"[测速] 顺序读取: {r_speed:.1f} MB/s (红线 >= 45.0 MB/s)")

if w_hash.digest() != r_hash.digest():
    print("[FAIL] 读回 SHA-256 与写入不一致！疑似扩容盘或坏块，立即退货！", file=sys.stderr)
    sys.exit(4)
print(f"[OK] 快速校验 SHA-256 一致: {r_hash.hexdigest()[:16]}...")
PY

if [[ "$RUN_F3" -eq 1 ]]; then
  if [[ "$HAS_F3" -ne 1 ]]; then
    echo "[错误] 已请求 --run-f3，但本机未安装 f3write/f3read。请先执行: brew install f3" >&2
    exit 5
  fi
  echo "--- 开始 f3write + f3read 全盘防扩容扫描（请勿拔盘）---"
  F3_LOG="$(mktemp)"
  f3write "$RESOLVED" | tee "$F3_LOG"
  f3read "$RESOLVED" | tee -a "$F3_LOG"
  if grep -Eq "Data LOST: [1-9]|Corrupted: [1-9]|Slightly changed: [1-9]|Overwritten: [1-9]" "$F3_LOG"; then
    echo "[FAIL] f3read 检出扩容/损坏扇区！立即整批退货拒收！" >&2
    rm -f "$F3_LOG"
    exit 6
  fi
  rm -f "$F3_LOG"
  echo "[PASS] f3read 全盘验收通过（Data OK，无扩容坏块）。"
fi

echo "=== 质检流程结束 ==="
