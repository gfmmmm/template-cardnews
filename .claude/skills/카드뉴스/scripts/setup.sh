#!/bin/bash
# 카드뉴스 스킬 0단계: 도구 점검·설치 (맥 · 윈도우 깃 배시, 2026-10-26 윈도우 추가)
#   setup.sh check    점검만 (오늘 통과했으면 바로 끝)
#   setup.sh install  자동 설치 가능한 것 설치 후 다시 점검
#   setup.sh check real / install real  공통 점검(2026-09-30 합침: 0단계 기본). 힉스필드·capcut-cli 제외, 캔바 커넥터 확인
#   setup.sh check / install            합성 길까지(capcut-cli·Seedance 키 포함)
#   setup.sh key [--clipboard]          OpenAI API 키 저장 (--clipboard: 복사해 둔 키를 화면에 안 찍고 저장)
#   setup.sh key-ark --clipboard        Seedance(움직이는 영상) 키 저장
set -u
SELF="$(cd "$(dirname "$0")" && pwd)/setup.sh"
HOME_DIR="$HOME/.config/cardnews"
VENV="$HOME_DIR/venv"
ENV_FILE="$HOME_DIR/.env"
STAMP="$HOME_DIR/.check_ok"
FONT_DIR="$HOME_DIR/fonts"
CONFIG="$HOME_DIR/config.json"
mkdir -p "$HOME_DIR"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"

WIN=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WIN=1 ;; esac
if [ "$WIN" = 1 ]; then
  # winget이 깐 도구는 새 창을 열기 전까지 PATH에 안 잡힌다 — 자주 쓰는 자리를 직접 더한다
  for p in "$(cygpath -u "${LOCALAPPDATA:-}" 2>/dev/null)/Microsoft/WinGet/Links" "/c/Program Files/nodejs" \
           "$(cygpath -u "${APPDATA:-}" 2>/dev/null)/npm" "$HOME/AppData/Local/Programs/Python/Python312" \
           "$HOME/AppData/Local/Programs/Python/Python312/Scripts"; do
    [ -d "$p" ] && PATH="$PATH:$p"
  done
  export PATH
fi
VPY="$VENV/bin/python"; [ "$WIN" = 1 ] && VPY="$VENV/Scripts/python.exe"

MODE="${1:-check}"
# 두 번째 인자 real: 공통 점검. capcut-cli·영상 키는 안 보고 캔바 커넥터를 본다.
PROFILE="${2:-}"
[ "$PROFILE" = "real" ] && STAMP="$STAMP.real"

ok()   { echo "  [통과] $1"; }
bad()  { echo "  [필요] $1"; FAIL=1; }
hand() { echo "  [직접] $1"; HANDS=1; }
note() { echo "  [안내] $1"; }

# 실제로 돌아가는 파이썬 찾기 — 윈도우의 python3은 설치 안 됐으면 스토어 안내만 띄우는 가짜라 실행해 보고 고른다
base_python() {
  for c in python3 python "py -3"; do
    if $c -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >/dev/null 2>&1; then echo "$c"; return 0; fi
  done
  return 1
}
clip_read() { if [ "$WIN" = 1 ]; then powershell.exe -NoProfile -Command "Get-Clipboard" 2>/dev/null | tr -d '\r'; else pbpaste; fi; }
clip_clear() { if [ "$WIN" = 1 ]; then powershell.exe -NoProfile -Command "Set-Clipboard -Value ' '" >/dev/null 2>&1; else printf '' | pbcopy; fi; }

has_font() {
  for d in "$(dirname "$SELF")/../assets/fonts" "$FONT_DIR" "$HOME/Library/Fonts" /Library/Fonts; do
    ls "$d"/Pretendard-Bold.* >/dev/null 2>&1 && return 0
  done
  return 1
}
has_key() {
  [ -n "${OPENAI_API_KEY:-}" ] || grep -q '^OPENAI_API_KEY=.' "$ENV_FILE" 2>/dev/null
}
save_env_line() {  # 키 한 줄 바꾸기(다른 줄은 그대로)
  umask 077; touch "$ENV_FILE"
  grep -v "^$1=" "$ENV_FILE" > "$ENV_FILE.tmp" 2>/dev/null; echo "$1=$2" >> "$ENV_FILE.tmp"
  mv "$ENV_FILE.tmp" "$ENV_FILE"; chmod 600 "$ENV_FILE" 2>/dev/null
}

if [ "$MODE" = "key-ark" ]; then
  KEY="$(clip_read | tr -d '[:space:]')"; clip_clear
  [ -z "$KEY" ] && { echo "복사된 키가 없습니다. BytePlus 콘솔에서 키를 복사한 뒤 다시 해 주세요."; exit 1; }
  save_env_line ARK_API_KEY "$KEY"; rm -f "$STAMP"; echo "Seedance 키를 저장했습니다."; exit 0
fi

# 키 입력: 터미널에서 직접 실행하면 터미널로, Claude가 실행하면(화면 없음) 맥 입력 창으로 받는다.
# 윈도우는 --clipboard(키를 복사해 두면 Claude가 저장)만 쓴다. 어느 쪽이든 키는 채팅에 남지 않는다.
if [ "$MODE" = "key" ]; then
  GUI=0; [ -t 0 ] || GUI=1
  [ "$WIN" = 1 ] && GUI=0
  tell() {  # 안내 문구: 터미널이면 출력, 입력 창 방식이면 맥 알림 창으로도 띄움
    echo "$1"
    [ "$GUI" = 1 ] && osascript -e "display dialog \"$1\" buttons {\"확인\"} default button 1 with title \"카드뉴스\" with icon caution" >/dev/null 2>&1
    return 0
  }
  if [ "${2:-}" = "--clipboard" ]; then
    # Claude가 브라우저에서 키를 만들어(또는 사용자가 복사해 두고) 클립보드에 있는 경우. 키를 화면에 찍지 않고 바로 저장한다.
    GUI=0; KEY="$(clip_read)"; clip_clear
  elif [ "$GUI" = 1 ]; then
    KEY=$(osascript -e 'text returned of (display dialog "OpenAI 사이트에서 복사한 키를 여기에 붙여 넣고 [저장]을 눌러 주세요.\n\n(sk-로 시작하는 긴 글자입니다. 붙여 넣기는 ⌘+V)" default answer "" with hidden answer buttons {"취소", "저장"} default button "저장" with title "카드뉴스 · OpenAI 키 넣기" giving up after 900)' 2>/dev/null) \
      || { echo "입력 창을 닫았습니다."; exit 1; }
  else
    echo "OpenAI API 키를 붙여 넣고 엔터를 누르세요. 화면에는 보이지 않습니다."
    echo "(키 발급: https://platform.openai.com/api-keys)"
    read -r -s KEY; echo
  fi
  KEY="$(echo "$KEY" | tr -d '[:space:]')"
  [ -z "$KEY" ] && { tell "입력이 비어 있습니다. 키를 복사한 뒤 다시 해 주세요."; exit 1; }
  RES=$(curl -s -w '\n%{http_code}' https://api.openai.com/v1/models -H "Authorization: Bearer $KEY")
  CODE=$(echo "$RES" | tail -1)
  if [ "$CODE" != "200" ]; then tell "키가 맞지 않습니다(응답 $CODE). 키 전체를 빠짐없이 복사했는지 확인해 주세요."; exit 1; fi
  if ! echo "$RES" | grep -q '"gpt-image'; then
    tell "키는 맞지만 이 계정은 아직 이미지 모델을 쓸 수 없습니다. OpenAI 설정의 Organization > General에서 Verify Organization(신분 인증)을 먼저 마쳐 주세요."
    echo "(https://platform.openai.com/settings/organization/general)"
    exit 1
  fi
  save_env_line OPENAI_API_KEY "$KEY"
  rm -f "$STAMP"
  echo "저장했습니다."
  [ "$GUI" = 1 ] && osascript -e 'display notification "키를 저장했습니다. Claude 창으로 돌아가 주세요." with title "카드뉴스"' >/dev/null 2>&1
  exit 0
fi

if [ "$MODE" = "check" ] && [ "$(cat "$STAMP" 2>/dev/null)" = "$(date +%F)" ]; then
  echo "오늘 점검 통과 기록이 있습니다. 바로 진행합니다."
  exit 0
fi

PIPS="openai pillow pillow-heif yt-dlp"
install_all() {
  echo "자동 설치를 시작합니다."
  if [ "$WIN" = 1 ]; then
    WG="winget install -e --silent --accept-source-agreements --accept-package-agreements --id"
    command -v node   >/dev/null || $WG OpenJS.NodeJS.LTS
    command -v ffmpeg >/dev/null || $WG Gyan.FFmpeg
    base_python >/dev/null || $WG Python.Python.3.12
    echo "  (윈도우는 어사이드가 없어 브라우저 작업은 Claude 브라우저 도구로 합니다)"
  elif ! command -v brew >/dev/null; then
    echo "  Homebrew가 없습니다. 터미널에서 아래를 실행한 뒤 다시 시도해 주세요:"
    echo '  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  else
    command -v node   >/dev/null || brew install node
    command -v ffmpeg >/dev/null || brew install ffmpeg
  fi
  [ "$WIN" = 0 ] && { command -v aside >/dev/null || curl -fsSL https://releases.aside.com/install.sh | bash; }
  if [ ! -x "$VPY" ]; then
    BP="$(base_python)" || { echo "  파이썬을 찾지 못했습니다. 설치 직후라면 Claude Code 창을 닫고 다시 열어 주세요."; return 0; }
    $BP -m venv "$VENV"
  fi
  "$VPY" -c "import openai, PIL, pillow_heif, yt_dlp" 2>/dev/null || \
    "$VPY" -m pip install -q --upgrade pip $PIPS
  [ "$PROFILE" = "real" ] && return 0  # 공통 점검은 capcut-cli를 쓰지 않는다
  command -v capcut-cli >/dev/null || npm install -g capcut-cli
  # 2026-09-30: 힉스필드 MCP는 더 이상 자동으로 추가하지 않는다(비싸서). 영상은 Seedance API(.env의 ARK_API_KEY).
}

[ "$MODE" = "install" ] && install_all

[ -f "$CONFIG" ] || printf '{\n  "projects_dir": "%s",\n  "image_model": "",\n  "image_quality": "high",\n  "dashboard_dir": "",\n  "photo_tone_ref": false\n}\n' "$HOME/Documents/카드뉴스" > "$CONFIG"

FAIL=0; HANDS=0
echo "카드뉴스 도구 점검"
command -v node >/dev/null       && ok "Node"      || bad "Node"
command -v ffmpeg >/dev/null     && ok "ffmpeg"    || bad "ffmpeg"
if [ "$PROFILE" != "real" ]; then  # 공통 점검은 capcut-cli를 쓰지 않는다
  command -v capcut-cli >/dev/null && ok "capcut-cli" || bad "capcut-cli (npm install -g capcut-cli)"
fi
[ -x "$VPY" ] && "$VPY" -c "import openai, PIL" 2>/dev/null \
  && ok "파이썬 도구(openai, Pillow)" || bad "파이썬 도구"
has_font && ok "글꼴" || bad "글꼴 (스킬 폴더 assets/fonts가 빠졌습니다. 스킬을 다시 설치하세요)"
if [ "$WIN" = 1 ]; then
  note "브라우저 작업(게시물 받기·캡처·캔바 영상 올리기)은 이 컴퓨터에서 Claude 브라우저 도구(Claude in Chrome)로 합니다"
elif command -v aside >/dev/null; then
  aside account status 2>/dev/null | grep -qi 'signed in' && ok "어사이드 로그인" \
    || hand "어사이드 로그인 (Claude가 aside login을 실행하면 브라우저가 열림)"
else
  bad "어사이드 설치"
fi
has_key && ok "OpenAI API 키" || hand "OpenAI API 키 — 결제 https://platform.openai.com/settings/organization/billing/overview · 인증 https://platform.openai.com/settings/organization/general · 키 https://platform.openai.com/api-keys (복사만 하면 Claude가 저장)"
if [ "$PROFILE" = "real" ]; then
  if command -v claude >/dev/null && claude mcp list 2>/dev/null | grep -i 'canva' | grep -qi 'connected'; then
    ok "캔바 커넥터"
  else
    hand "캔바 커넥터 — https://claude.ai/settings/connectors 에서 Canva 연결·로그인, 그다음 VS Code 재시작"
  fi
elif grep -q '^ARK_API_KEY=.' "$ENV_FILE" 2>/dev/null; then
  ok "Seedance 키 (움직이는 영상)"
else
  hand "움직이는 영상용 Seedance 키 — https://console.byteplus.com/ (ModelArk: API Key 발급 + 모델 켜기, 복사만 하면 Claude가 setup.sh key-ark --clipboard로 저장)"
fi

if [ "$FAIL" = 0 ] && [ "$HANDS" = 0 ]; then
  date +%F > "$STAMP"; echo "모두 준비됐습니다."; exit 0
fi
[ "$FAIL" = 1 ] && echo "자동 설치: bash \"$SELF\" install"
echo "처음 쓰는 컴퓨터면 스킬의 references/첫날안내.md 순서대로 안내합니다"
exit 1
