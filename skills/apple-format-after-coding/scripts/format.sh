#!/bin/sh
# 使用 POSIX shell 定位资源，无需 Bash；Python 环境缺失时直接跳过。
set -eu
SKILL_PYTHON="${PYTHON3:-python3}"
if ! command -v "$SKILL_PYTHON" >/dev/null 2>&1 ||
    ! "$SKILL_PYTHON" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    printf '%s\n' "跳过：Python 3.8+ 运行环境不可用；未执行格式化。"
    exit 0
fi
SKILL_SCRIPT_DIR="$(CDPATH='' cd -- "${0%/*}" && pwd)"
exec "$SKILL_PYTHON" "$SKILL_SCRIPT_DIR/format_code.py" format "$@"
