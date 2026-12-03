#!/bin/bash
# 카드뉴스 도구 실행기 — 맥·윈도우(깃 배시) 어디서든 같은 한 줄로 부른다(2026-10-26).
#   bash <스킬폴더>/scripts/run.sh sil <명령> …   = SIL (sil.py)
#   bash <스킬폴더>/scripts/run.sh cn  <명령> …   = CN  (cn.py)
# 파이썬은 setup.sh가 만든 ~/.config/cardnews/venv 것을 쓴다(맥 bin/python, 윈도우 Scripts/python.exe).
D="$(cd "$(dirname "$0")" && pwd)"
V="$HOME/.config/cardnews/venv"
PY="$V/bin/python"
[ -x "$PY" ] || PY="$V/Scripts/python.exe"
if [ ! -x "$PY" ]; then
  echo "카드뉴스 도구 준비가 아직 안 됐습니다. 먼저: bash \"$D/setup.sh\" install" >&2
  exit 1
fi
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
[ -n "${LOCALAPPDATA:-}" ] && export PATH="$PATH:$(cygpath -u "$LOCALAPPDATA" 2>/dev/null)/Microsoft/WinGet/Links"
case "${1:-}" in
  sil) shift; exec "$PY" "$D/sil.py" "$@" ;;
  cn)  shift; exec "$PY" "$D/cn.py" "$@" ;;
  *)   echo "사용: run.sh sil|cn <명령> …" >&2; exit 2 ;;
esac
