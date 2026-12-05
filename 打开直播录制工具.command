#!/bin/zsh
cd "$(dirname "$0")" || exit 1
for candidate in {8765..8774}; do
  if /usr/bin/curl --max-time 0.4 -fsS "http://127.0.0.1:${candidate}/theme-prince.css" >/dev/null 2>&1; then
    open -a "Google Chrome" "http://127.0.0.1:${candidate}"
    exit 0
  fi
done
if [[ ! -x ./ocr || ./ocr.swift -nt ./ocr ]]; then
  echo "首次启动：正在准备本机中文文字识别组件…"
  build_cache="${TMPDIR:-/private/tmp}/live-recorder-build-cache"
  mkdir -p "$build_cache"
  CLANG_MODULE_CACHE_PATH="$build_cache/clang" /usr/bin/swiftc -module-cache-path "$build_cache/swift" -O ./ocr.swift -o ./ocr || { echo "文字识别组件编译失败。按回车退出。"; read; exit 1; }
fi
port=""
for candidate in {8765..8774}; do
  listeners=$(/usr/sbin/lsof -nP -t -iTCP:${candidate} -sTCP:LISTEN 2>/dev/null)
  if [[ -z "$listeners" ]]; then
    port="$candidate"
    break
  fi
done
if [[ -z "$port" ]]; then
  echo "8765–8774 端口都在使用，请关闭一个旧版录制工具窗口后重试。"
  read
  exit 1
fi
echo "直播录制工具正在打开：http://127.0.0.1:${port}"
( sleep 2; open -a "Google Chrome" "http://127.0.0.1:${port}" ) &
/usr/bin/python3 ./server.py "$port"
