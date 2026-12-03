#!/usr/bin/env python3
"""카드뉴스 도구 모음(재료·기획 점검·캔바 조립·라이브러리). 글자 합성·AI 그림·장면표 엔진은 옆의 cn.py.
2026-09-30: /카드뉴스(실사)와 /카드뉴스를 하나로 합침 — 이 파일은 공통 단계와 캔바 길, cn.py는 자체 합성 길을 맡는다.

사용: ~/.config/cardnews/venv/bin/python sil.py <명령> ... [-p 프로젝트폴더]
  new "<제목>" [--ratio 3:4|4:5]   새 카드뉴스 폴더 (기본 3:4 = 1080x1440)
  status                          최근 프로젝트와 진행 단계
  route <캔바|합성>                 조립 길 정하기(기획 확정 뒤). 합성이면 4:5로 바꾸고 cn.py용 폴더를 만든다
  shade <번호|all> [--auto | --start 0.38 --solid 0.68 --strength 0.94 --left 0 --top 0 --color #0B0B0C]
                                  (합성 길) 전체 화면 그림 아래쪽을 그러데이션 그림자로 어둡게 → 글자 자리. 원그림은 NN_원그림.png로 보존
  card-texts <S·H카드.md> [페이지]  (합성 길) 카드 layout.json의 글자 자리를 slides.json texts(x·y·size)로 바꿔 출력 — 레퍼런스 배치를 그대로 따르게
  slides-draft <S카드.md> [--accent #색] [--force]  (합성 길) 기획.md + 스타일 카드의 "합성" 배치 틀 → slides.json 초안(글자 자리·크기를 손으로 적지 않는다)
  character <번호> [--box x,y,w,h]  (합성 길) 그 장 그림을 캐릭터 기준 그림으로 등록 → 이후 CN gen이 같은 캐릭터로 그린다
  animate <번호|all> [--seconds 5 --resolution 720p --model <id> --noloop --dry]
                                  (합성 길) Seedance API로 그림을 움직이는 영상으로 → 3_애니/NN_애니.mp4 (키: .env의 ARK_API_KEY)
  canva-ops [--design <결과>]      (합성 길) 완성 세트를 캔바에서 고칠 수 있게 옮길 동작(배경 그림 + 글상자) 만들기
  text-check [--fit]              (합성 길) 장마다 가장 큰 글자가 주인공(hero)인지, 글이 폭을 넉넉히 쓰는지(70~100%) 점검. --fit은 넘치는 글자 크기를 폭에 맞춤
  cover-compare <H카드.md>         표지 검수: 원본 표지 | 우리 표지 | 템플릿 겹침 → 1_시안/01_표지비교.jpg (사용자에게 보여 주기 전 필수)
  inventory                       재료/ 폴더 목록표 + 사진 번호표 + 영상 장면표
  prep <재료파일> <NN> [--focus 0.5] [--start 초 --end 초]
                                  사진·영상을 카드 크기로 잘라 2_소재/NN.jpg|mp4
  frames <영상>                    자막 박힌 영상에서 장면 첫 프레임 뽑기 + 남은 자막 글자 지우기 → 재료/컷/, 재료/컷/clean/
  clean <사진> [--box x,y,w,h]     사진 한 장의 자막 글자 지우기 (라벨까지 번지면 --box로 그 칸만)
  sheet                           2_소재/_소재모음.jpg — 장 순서대로 영상·사진·AI 그림 색 구분
  grab <인스타 게시물 URL> [--to 폴더] [--slow]  캐러셀 이미지·영상·캡션을 재료/로 받고 inventory까지.
                                  빠른 길부터(2026-11-02): 릴스는 yt-dlp(로그인 없이 몇 초). 사진 게시물은 브라우저 길
                                  (scripts/insta_grab.js → 다운로드 폴더 zip) 뒤 다시 돌리면 zip을 푼다.
                                  --slow 는 브라우저 길이 안 될 때만 — 맥 어사이드(5~10분)·윈도우 yt-dlp(영상 장만)
                                  --to는 프로젝트 없이 그 폴더에 받고 _모음.jpg만
  assemble-ops <read-design 결과>  조립.json → 장마다 넣을 동작(소재·문구·칸 삭제·글상자 맞춤) 한 번에
  preview <thumbnails 결과|URL…>   캔바 썸네일을 한 장으로 모아 열기(영상 장 빨강 표시)
  plan-qa                         기획.md 기계 점검 (장수·메시지·줄 길이·근거·제품명·행동·레이아웃 반복)
  qa <read-design 결과>            캔바 레이아웃·가독성 점검 + 고칠 동작 _qa_ops.json
  clean-video <mp4>               영상의 박힌 흰 자막을 프레임마다 지움
  gen <NN> "<그림 설명>"            설명용 AI 그림 → 2_소재/NN.png (디자인.md의 design_prompt를 붙임)
  capture <URL> <이름> [--full] [--selector CSS]
                                  웹페이지 캡처 → 리서치/캡처/이름.png (어사이드 브라우저, 로그인 상태 그대로)
  upload <파일> <upload_url>       캔바 create-upload-url로 받은 주소에 사진을 올리고 mediaId 출력
  video-upload <편집URL> <mp4...>  영상은 연동 업로드가 안 돼서 어사이드로 캔바 웹에 올리고 1페이지에 끼워 둠
  fetch <URL|파일|NN=URL|NN=파일>   캔바 내보내기 결과를 5_최종/에. 파일(export 결과 저장본)을 주면 주소를 알아서 뽑는다
  check-canva                      어사이드 브라우저의 캔바 로그인 확인 (영상 올리기에 필요)
  library [종류] [--by 성과] [--text]  라이브러리 카드를 한 장으로 보기 (--text: 그림 없이 글로 — 틀 고르기용)
  lib-new <종류> "<이름>" [--preview <그림>]  카드 뼈대(md + layout/flow json) 만들기, 본문은 Claude가 채움
  lib-render <카드.md>             설계 파일에서 그리기: 스타일 .템플릿.jpg+.템플릿_NN.jpg / 표지 .원본표지.jpg→.비교.jpg / 흐름 .흐름도.jpg
  lib-check [카드.md]               카드 점검(필수 항목·설계 파일·화면 밖 요소·미리보기 최신)
  lib-measure <게시물ID> <NN,NN…>  원본 장에서 글상자·글자 덩어리의 위치·크기·둥글기·색을 잰다 → _레퍼런스원본/<ID>/_측정_NN.json + 확인 그림
  lib-compare <카드.md> "<페이지>=<ID>/<NN>,…"  템플릿 페이지를 원본 위에 겹쳐 싱크 확인 → ~/Documents/카드뉴스/_싱크점검/
  template-ops <layout.json> [--placeholder M…] [--design <read-design>]  스타일 설계도 → 캔바 템플릿 동작(1차 넣기, 2차 서식)
  plan-draft <F카드.md> [--hook H카드.md] [--style S카드.md]  흐름 카드로 기획.md 뼈대
  project-register [--combo …]     이 세트를 라이브러리 프로젝트/에 등록
  ws [계정]                        계정 보기 — 팀 설치본은 계정이 하나로 고정(team.json)
  lib-push                         라이브러리 전체를 지금 계정의 콘텐츠 대시보드(Supabase)에 올림 — 카드 글·미리보기·원본 이미지
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

ENGINE = os.path.dirname(os.path.abspath(__file__))   # 2026-09-30 합침: cn.py가 같은 폴더에 있다
sys.path.insert(0, ENGINE)
try:
    import cn  # noqa: E402
except ImportError:
    sys.exit("엔진(cn.py)이 옆에 없습니다. 스킬을 다시 설치하세요.")

SUBDIRS = ["재료", "리서치/캡처", "레퍼런스", "2_소재", "5_최종"]
CURRENT = os.path.join(cn.HOME_DIR, "current_real")
RATIOS = {"3:4": (1080, 1440), "4:5": (1080, 1350)}
PHOTO = (".jpg", ".jpeg", ".png", ".heic", ".webp")
VIDEO = (".mov", ".mp4", ".m4v")


def die(msg):
    sys.exit(msg)


def has_aside():
    """어사이드(브라우저 자동화 앱)는 맥·리눅스 전용이다(확인). 윈도우에서는 대체 길로 간다."""
    return shutil.which("aside", path="/opt/homebrew/bin" + os.pathsep + os.path.expanduser("~/.local/bin")
                        + os.pathsep + os.environ.get("PATH", "")) is not None


def _browser_bin():
    """화면 없이 캡처할 브라우저(크롬 또는 엣지). 윈도우엔 엣지가 기본으로 있다."""
    cands = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
             os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
             os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
             os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
             os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe")]
    for c in cands:
        if os.path.exists(c):
            return c
    return shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("msedge")


def find_project(p):
    if p:
        return os.path.abspath(p)
    if os.path.exists(os.path.join(os.getcwd(), "설정.json")):
        return os.getcwd()
    if os.path.exists(CURRENT):
        return open(CURRENT, encoding="utf-8").read().strip()
    die("프로젝트 폴더를 모르겠습니다. -p 로 알려 주세요.")


def settings(proj):
    with open(os.path.join(proj, "설정.json"), encoding="utf-8") as f:
        s = json.load(f)
    cn.W, cn.H = s["size"]                       # 엔진의 자르기·합성 크기를 이 프로젝트 비율로
    cn.GEN_SIZE = "1088x1456" if s["size"][1] > 1400 else "1088x1360"
    return s


def log(proj, line):
    with open(os.path.join(proj, "진행.md"), "a", encoding="utf-8") as f:
        f.write(f"- {dt.datetime.now():%m-%d %H:%M} {line}\n")


# ─────────────── 프로젝트 ───────────────

def cmd_new(a):
    cfg = cn.load_config()
    safe = re.sub(r'[\\/:*?"<>|]', "", a.args[0]).strip().replace(" ", "_")[:40]
    proj = os.path.join(cfg["projects_dir"], f"{dt.date.today():%Y-%m-%d}_{safe}")
    for d in SUBDIRS:
        os.makedirs(os.path.join(proj, d), exist_ok=True)
    s = {"size": list(RATIOS[a.ratio]), "ratio": a.ratio, "canva": {}, "workspace": cfg.get("workspace", "")}
    if not os.path.exists(os.path.join(proj, "설정.json")):
        with open(os.path.join(proj, "설정.json"), "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    prog = os.path.join(proj, "진행.md")
    if not os.path.exists(prog):
        with open(prog, "w", encoding="utf-8") as f:
            f.write(f"# 진행 기록 · {a.args[0]}\n\n- 현재 단계: 1 재료 받기\n- 조립 길: (기획 뒤 정함)\n"
                    "- 다음 할 일: 재료/ 폴더에 사진·영상 넣기, 말로 쏟아내기, 상세페이지 링크, 레퍼런스\n\n"
                    "## 결정\n\n## 캔바\n\n## 로그\n")
    for ptr in (CURRENT, cn.CURRENT):   # cn.py 명령도 같은 프로젝트를 보게
        with open(ptr, "w", encoding="utf-8") as f:
            f.write(proj)
    print(proj)


def cmd_ws(a):
    """계정 고르기(2026-10-11): `SIL ws` = 지금 계정과 목록, `SIL ws <계정>` = 바꾸기(팀 설치본은 하나뿐).
    계정마다 라이브러리 폴더·대시보드(lib-push 대상)·계정 이름(@handle)이 다르다. /카드뉴스 시작할 때 한 번 정한다.
    진행 중 프로젝트가 다른 계정 것이면 '지금 프로젝트' 표시를 지워, 새 프로젝트가 고른 계정으로 만들어지게 한다."""
    cfg = cn.load_config()
    wss = cfg.get("workspaces") or {}
    if not a.args:
        for n, w in wss.items():
            print(f"{'▶' if n == cfg.get('workspace') else ' '} {n}  {w.get('handle', '')}  라이브러리: {w.get('library_dir', '')}")
        return
    name = a.args[0]
    if name not in wss:
        die(f"계정 이름은 {', '.join(wss)} 중 하나")
    raw = json.load(open(cn.CONFIG, encoding="utf-8"))
    raw["workspace"] = name
    with open(cn.CONFIG, "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=1)
    if a.p:   # `SIL ws 이름 -p 프로젝트` = 그 프로젝트를 이 계정 것으로 적어 둔다(계정 칸이 없는 옛 프로젝트를 이어 갈 때)
        proj = find_project(a.p)
        sf = os.path.join(proj, "설정.json")
        st = json.load(open(sf, encoding="utf-8"))
        st["workspace"] = name
        json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    elif cn._project_workspace() not in ("", name):
        for ptr in (CURRENT, cn.CURRENT):
            if os.path.exists(ptr):
                os.remove(ptr)
    w = wss[name]
    print(f"계정: {name} ({w.get('handle', '')}) · 라이브러리 {w.get('library_dir', '')} · 올리는 곳 {w.get('dashboard_name', '')}")


def cmd_route(a):
    """조립 길 정하기(2026-09-30): `SIL route 캔바|합성`. 기획이 확정된 뒤, 소재를 자르기 전에 한 번.
    캔바 = 실사·캡처가 절반 이상, 사람이 캔바에서 직접 고침. 합성 = AI 그림이 대부분이거나 장마다 움직임·CapCut.
    합성이면 카드 크기를 4:5(1080x1350, cn.py 고정값)로 바꾸고 cn.py가 쓰는 폴더(1_시안·2_클린·3_애니·4_캡컷)를 만들고
    `내소재`를 `재료`에 이어 둔다(같은 파일을 두 번 넣지 않게)."""
    proj = find_project(a.p)
    way = a.args[0] if a.args else ""
    if way not in ("캔바", "합성"):
        die("route 캔바 | 합성 중 하나")
    path = os.path.join(proj, "설정.json")
    s = json.load(open(path, encoding="utf-8"))
    s["route"] = way
    if way == "합성":
        if glob.glob(os.path.join(proj, "2_소재", "[0-9][0-9].*")) and s.get("size") != [1080, 1350]:
            print("주의: 2_소재/에 이미 3:4로 자른 소재가 있습니다. 합성 길은 4:5라 CN prep으로 다시 자릅니다.")
        if s.get("size") != [1080, 1350]:
            s["size_before"], s["ratio_before"] = s.get("size"), s.get("ratio")   # 캔바로 되돌리면 복구
        s["size"], s["ratio"] = [1080, 1350], "4:5"
        link = os.path.join(proj, "내소재")
        if not os.path.lexists(link):
            os.symlink("재료", link)
        for d in cn.SUBDIRS:
            os.makedirs(os.path.join(proj, d), exist_ok=True)
        with open(cn.CURRENT, "w", encoding="utf-8") as f:
            f.write(proj)
    elif s.get("size_before"):   # 합성 → 캔바로 되돌릴 때 원래 크기로
        s["size"], s["ratio"] = s.pop("size_before"), s.pop("ratio_before", "3:4")
    json.dump(s, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    prog = os.path.join(proj, "진행.md")
    if os.path.exists(prog):
        t = open(prog, encoding="utf-8").read()
        t = re.sub(r"- 조립 길: .*", f"- 조립 길: {way}", t) if "- 조립 길:" in t else t.replace("\n\n## 결정", f"\n- 조립 길: {way}\n\n## 결정", 1)
        open(prog, "w", encoding="utf-8").write(t)
    log(proj, f"route → {way}")
    print(f"조립 길: {way} · 카드 크기 {s['size'][0]}x{s['size'][1]}")


# ─────────────── 합성 길 미감 도구 (사용자: "표지 레퍼런스로 준 것치곤 너무 다르다", "전체 이미지 + 그러데이션 그림자") ───────────────

def cmd_shade(a):
    a.start = 0.38 if a.start is None else a.start
    """`SIL shade <번호|all>` — 2_클린/NN_클린.png 아래쪽에 그러데이션 그림자를 입혀 글자 자리를 만든다.
    그림은 전체 화면으로 쓰고(위·아래를 딱 자른 패널 금지), start에서 어두워지기 시작해 solid에서 strength만큼 어두워진다.
    --left: 왼쪽 글자 자리도 어둡게(표지처럼 글이 왼쪽, 피사체가 오른쪽일 때). 원그림은 NN_원그림.png에 두고 매번 거기서 다시 입힌다."""
    from PIL import Image
    proj = find_project(a.p)
    target = a.args[0] if a.args else "all"
    files = sorted(glob.glob(os.path.join(proj, "2_클린", "[0-9][0-9]_클린.png")))
    if target != "all":
        want = {f"{int(x):02d}" for x in target.split(",")}
        files = [f for f in files if os.path.basename(f)[:2] in want]
    col = tuple(int(a.color[i:i + 2], 16) for i in (1, 3, 5))
    auto = getattr(a, "auto", False)
    sdata = json.load(open(os.path.join(proj, "slides.json"), encoding="utf-8")) if auto else None
    manual = (a.start, a.solid, a.strength, a.left, a.top)
    for f in files:
        a.start, a.solid, a.strength, a.left, a.top = manual
        if auto:
            # 글자 시작 위치를 읽어 그림자 범위를 정한다(2026-09-30): 글이 아래에 모인 장은 글 시작 11% 위부터 어두워져 글 시작 10% 아래에서 다 어두워지고(맨 위 작은 머리글도 읽히게),
            # 글이 왼쪽을 따라 위에서부터 내려오는 장(표지)은 왼쪽을 어둡게 하고 아래는 옅게
            sl = next((x for x in sdata["slides"] if "%02d" % x["no"] == os.path.basename(f)[:2]), {})
            ys = [t.get("y", 0.6) for t in sl.get("texts", []) if int(t.get("size", 0)) >= 28 and t.get("align", "left") != "right"]
            top = min(ys) if ys else 0.5
            if any(t.get("y", 1) < 0.08 for t in sl.get("texts", [])):
                a.top = 0.6                       # 맨 위에 머리띠 글자가 있으면 위쪽도 살짝 어둡게
            if top < 0.35:
                a.start, a.solid, a.strength, a.left = 0.62, 1.0, 0.55, 0.9
            else:
                a.start, a.solid, a.strength, a.left = max(0.0, top - 0.11), min(1.0, top + 0.10), 0.93, 0.0
        orig = f.replace("_클린.png", "_원그림.png")
        mark = f + ".shaded"   # 그림자를 입힌 시각 표시. 클린이 그 뒤에 바뀌었으면 새로 생성한 그림이라 원그림을 갈아 끼운다
        fresh = not os.path.exists(mark) or os.path.getmtime(f) > os.path.getmtime(mark) + 1
        if not os.path.exists(orig) or fresh:
            import shutil
            shutil.copy(f, orig)
        im = Image.open(orig).convert("RGB")
        W, H = im.size
        if auto and a.color == "#0B0B0C":   # 그림자 색은 그림 아래쪽 색조를 따라간다(차가운 검정을 덮으면 그림과 따로 논다)
            strip = im.crop((0, int(H * 0.9), W, H)).resize((1, 1)).getpixel((0, 0))
            m = max(strip) or 1
            col = tuple(int(c * 16 / m) for c in strip) if m > 16 else strip
        mask = Image.new("L", (W, H), 0)
        px = mask.load()
        y0, y1 = int(H * a.start), int(H * a.solid)
        for y in range(H):
            t = 0 if y <= y0 else 1 if y >= y1 else (y - y0) / max(1, y1 - y0)
            t = t * t * (3 - 2 * t)                      # 부드러운 곡선(띠처럼 끊기지 않게)
            vb = a.strength * t
            vt = a.top * max(0.0, 1 - y / (H * 0.13)) if a.top else 0   # 맨 위 머리띠(시리즈 라벨·계정) 자리
            for x in range(W):
                vl = a.left * max(0.0, 1 - x / (W * 0.72)) ** 1.4 if a.left else 0
                px[x, y] = int(255 * (1 - (1 - vb) * (1 - vl) * (1 - vt)))
        out = Image.composite(Image.new("RGB", (W, H), col), im, mask)
        out.save(f)
        open(mark, "w").close()
        print(f"{os.path.basename(f)}: 그림자 start {a.start} → solid {a.solid} · 세기 {a.strength}" + (f" · 왼쪽 {a.left}" if a.left else ""))
    log(proj, f"shade {target}")


def cmd_card_texts(a):
    """`SIL card-texts <카드.md> [페이지이름]` — 카드 layout.json의 글자 요소를 slides.json의 texts 형식으로 출력한다.
    좌표는 1080x1440 기준이라 프로젝트 크기(4:5면 위아래 45px 빼기)에 맞춰 x·y 비율로 바꾼다. 표지는 H 카드, 본문은 S 카드에서 뽑는다.
    text에는 자리 설명이 들어 있으니 기획.md 문구로 바꿔 넣는다. 자리(x·y)와 크기(size)는 그대로 쓴다."""
    proj = find_project(a.p)
    s = settings(proj)
    Wp, Hp = s["size"]
    spec = json.load(open(os.path.splitext(a.args[0])[0] + ".layout.json", encoding="utf-8"))
    pages = spec["pages"]
    pg = next((p_ for p_ in pages if len(a.args) > 1 and p_.get("name") == a.args[1]), pages[0])
    yoff = (1440 - Hp) / 2
    colors = spec.get("colors", {})
    out = []
    for e in pg["elements"]:
        if e["type"] not in ("title", "small", "label", "box", "account") or "box" not in e or not e.get("text"):
            continue
        x, y, w, h = e["box"]
        center = e.get("align") == "center" or e["type"] == "label"
        c = e.get("color") or ("흰" if e["type"] in ("title", "small", "account") else "먹")
        out.append({"text": e["text"], "size": e.get("size", 80 if e["type"] == "title" else 36),
                    "weight": "Bold" if e["type"] in ("title", "label") or e.get("bold") else "Medium",
                    "color": colors.get(c, c) if not str(c).startswith("#") else c,
                    "x": round(((x + w / 2) if center else x) / 1080, 3), "y": round((y - yoff) / Hp, 3),
                    "align": "center" if center else "left"})
    print(json.dumps({"page": pg.get("name"), "photo": next((e.get("text") for e in pg["elements"] if e["type"] == "photo"), ""), "texts": out}, ensure_ascii=False, indent=1))


def cmd_cover_compare(a):
    """`SIL cover-compare <H카드.md>` — 원본 표지 | 우리 표지 | 템플릿 겹침을 나란히 → 1_시안/01_표지비교.jpg.
    표지 카드(H)를 골랐으면 글자 자리·크기·피사체 위치가 그 틀을 따라야 한다. 사용자에게 보여 주기 전에 이 그림을 Read로 보고,
    큰 숫자·제목·작은 글의 자리와 피사체 쪽(좌·우)이 어긋나면 slides.json과 그림 프롬프트를 고친다."""
    from PIL import Image, ImageDraw
    proj = find_project(a.p)
    stem = os.path.splitext(a.args[0])[0]
    spec = json.load(open(stem + ".layout.json", encoding="utf-8"))
    ours = next((f for f in (os.path.join(proj, "5_최종", "01.png"), os.path.join(proj, "1_시안", "01_미리보기.png")) if os.path.exists(f)), None)
    if not ours:
        die("우리 표지가 없습니다. CN preview 1 먼저.")
    tpl = _draw_page(spec["pages"][0], spec, 0.5, idx=0)          # 540x720 (1080x1440 기준)
    def fit(path):
        im = Image.open(path).convert("RGB")
        im = im.resize((540, round(im.height * 540 / im.width)))
        c = Image.new("RGB", (540, 720), (0, 0, 0))
        c.paste(im, (0, (720 - im.height) // 2))
        return c
    o = fit(ours)
    cols = [(fit(stem + ".원본표지.jpg"), "레퍼런스 원본 표지")] if os.path.exists(stem + ".원본표지.jpg") else []
    cols += [(o, "우리 표지"), (Image.blend(o, tpl, 0.45), "템플릿 겹침 — 글자 자리·피사체 쪽을 본다")]
    sheet = Image.new("RGB", (550 * len(cols) + 10, 760), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    fs = cn.font_for("Regular", 20)
    for k, (im, label) in enumerate(cols):
        sheet.paste(im, (10 + k * 550, 30))
        d.text((10 + k * 550, 6), label, font=fs, fill=(200, 200, 200))
    out = os.path.join(proj, "1_시안", "01_표지비교.jpg")
    sheet.save(out, quality=88)
    print(out)


def cmd_text_check(a):
    """`SIL text-check [--fit]` — (합성 길) 장마다 글자 덩어리의 크기·폭을 재서 두 가지를 본다
    (사용자: "툴 이름이 제일 커야 해", "너무 좁게 쓰고 있어. 넓게 써도 돼").
    ① 주인공(texts에 "hero": true를 단 덩어리 — 목록형 세트면 항목 이름)이 그 장에서 가장 큰 글자인가
    ② 글이 쓸 수 있는 폭(좌우 여백 사이)을 넉넉히 쓰는가 — 가장 넓은 줄이 70% 미만이면 좁다, 100%를 넘으면 넘침
    ③ 글자 뒤 그림이 밝은가 — 글자 상자 안에서 글자색과 밝기 차가 작은 자리가 12%를 넘으면 피사체와 겹친 것
    `--fit`이면 넘치는 덩어리의 size를 폭에 맞게 줄여 slides.json에 적는다. hero는 "max_size"에서 시작해 폭에 맞는 가장 큰 크기로."""
    proj = find_project(a.p)
    s = settings(proj)
    cn.W, cn.H = s["size"]
    path = os.path.join(proj, "slides.json")
    data = json.load(open(path, encoding="utf-8"))
    style = data.get("style", {})
    bad, changed = 0, False
    for sl in data["slides"]:
        texts = [t for t in sl.get("texts", []) if t.get("text")]
        if not texts:
            continue
        rows = []
        for t in texts:
            x = t.get("x", 0.06)
            margin = 0.06 if t.get("align", "left") == "center" else min(x, 1 - x)
            usable = cn.W * (1 - 2 * margin)
            if a.fit:
                size = int(t.get("max_size", t["size"])) if t.get("hero") else int(t["size"])
                while size > 20 and cn.block_box(dict(t, size=size), style)[2] > usable:
                    size -= 1
                if size != int(t["size"]):
                    t["size"], changed = size, True
                if t.get("hero") and t.get("max_size"):
                    # 이름이 길어 줄어든 장은 글자 아랫선이 다른 장과 같도록 그만큼 내려 준다(장마다 이름과 소제목 간격이 달라 보이지 않게)
                    base = t.setdefault("y_base", t.get("y", 0.6))
                    y = round(base + (int(t["max_size"]) - size) * 0.75 / cn.H, 4)
                    if y != t.get("y"):
                        t["y"], changed = y, True
            rows.append((t, cn.block_box(t, style)[2] / usable))
        body = [r for r in rows if r[0].get("align", "left") == "left" and r[0]["size"] >= 30]
        widest = max((r[1] for r in body), default=0)
        biggest = max(rows, key=lambda r: r[0]["size"])[0]
        hero = next((r[0] for r in rows if r[0].get("hero")), None)
        notes = []
        if hero is not None and biggest is not hero:
            notes.append("주인공(hero)보다 큰 글자가 있다: " + biggest["text"].split("\n")[0][:14])
        if body and widest < 0.7:
            notes.append("글이 좁다(가장 넓은 줄 %d%%) — 줄을 덜 끊거나 글자를 키운다" % round(widest * 100))
        for t, r in rows:
            if r > 1.0:
                notes.append("넘침 %d%%: %s" % (round(r * 100), t["text"].split("\n")[0][:14]))
        # ③ 글자 뒤 그림이 밝은가(피사체와 겹침) — 2026-09-30 표지 제목이 캐릭터 몸에 걸친 것을 눈으로만 잡았다
        clean = os.path.join(proj, "2_클린", "%02d_클린.png" % sl["no"])
        if os.path.exists(clean):
            from PIL import Image
            gray = Image.open(clean).convert("L").resize((cn.W, cn.H))
            for t, _r in rows:
                if int(t["size"]) < 28:
                    continue
                left, top, bw, bh = cn.block_box(t, style)[:4]
                box = (max(0, int(left)), max(0, int(top)), min(cn.W, int(left + bw)), min(cn.H, int(top + bh)))
                if box[2] - box[0] < 4 or box[3] - box[1] < 4:
                    continue
                c = str(t.get("color", style.get("text_color", "#FFFFFF"))).lstrip("#")
                tl = 0.299 * int(c[0:2], 16) + 0.587 * int(c[2:4], 16) + 0.114 * int(c[4:6], 16)
                hist = gray.crop(box).histogram()
                low = sum(hist[v] for v in range(256) if abs(v - tl) < 110) / float(sum(hist) or 1)
                if low > 0.12:
                    notes.append("안 읽힘 %d%%: '%s' 뒤 그림이 밝다 → 그림자를 더 넣거나(SIL shade) 글자 자리를 옮긴다"
                                 % (round(low * 100), t["text"].split("\n")[0][:12]))
                    continue
                # 읽히기는 해도 큰 글자(48px 이상) 뒤에 그림이 또렷이 남아 있으면 피사체와 겹친 것이다.
                # 실측(2026-09-30): 그림자 위 글자는 0~3%, 캐릭터 몸에 걸친 표지 제목은 25%
                if int(t["size"]) >= 48:
                    sub = (sum(hist[61:]) if tl >= 128 else sum(hist[:195])) / float(sum(hist) or 1)
                    if sub > 0.10:
                        notes.append("겹침 %d%%: '%s'가 피사체 위에 걸친다 → 피사체를 글 반대편으로 옮겨 다시 그린다(CN gen %d --extra …)"
                                     % (round(sub * 100), t["text"].split("\n")[0][:12], sl["no"]))
        bad += len(notes)
        print("%02d  가장 큰 글자 %dpx '%s' · 가장 넓은 줄 %d%%%s" % (
            sl["no"], biggest["size"], biggest["text"].split("\n")[0][:16], round(widest * 100),
            "".join("\n    ! " + n for n in notes)))
    if changed:
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("slides.json 크기 맞춤 저장")
    print("문제 %d건" % bad)


def cmd_character(a):
    """`SIL character <번호> [--box x,y,w,h]` — (합성 길) 그 장의 그림(그림자 입히기 전 원그림)을 캐릭터 기준 그림으로 등록한다.
    프로젝트 폴더에 캐릭터.png를 만들고 slides.json "character"에 적는다. 이후 `CN gen`이 이 그림을 첫 참고로 넘겨
    "이 캐릭터를 똑같이, 자세만 바꿔서" 그리게 한다(사용자 승인). --box는 캐릭터만 잘라 낼 때(0~1 비율 또는 px).
    우리가 만든 그림만 등록한다. 레퍼런스 게시물의 캐릭터를 넣지 않는다."""
    from PIL import Image
    proj = find_project(a.p)
    n = int(a.args[0])
    src = next((p_ for p_ in (os.path.join(proj, "2_클린", "%02d_원그림.png" % n), os.path.join(proj, "2_클린", "%02d_클린.png" % n))
                if os.path.exists(p_)), None)
    if not src:
        die("%02d번 장 그림이 없습니다. CN gen 먼저." % n)
    im = Image.open(src).convert("RGB")
    if a.box:
        x, y, w, h = [float(v) for v in a.box.split(",")]
        if max(x, y, w, h) <= 1:
            x, w, y, h = x * im.width, w * im.width, y * im.height, h * im.height
        im = im.crop((int(x), int(y), int(x + w), int(y + h)))
    out = os.path.join(proj, "캐릭터.png")
    im.save(out)
    path = os.path.join(proj, "slides.json")
    data = json.load(open(path, encoding="utf-8"))
    data["character"] = "캐릭터.png"
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out)
    log(proj, "character %02d" % n)


def cmd_slides_draft(a):
    """`SIL slides-draft <S카드.md> [--accent "#RRGGBB"] [--force]` — (합성 길) 기획.md + 스타일 카드 layout.json의 "합성" 배치 틀 → slides.json 초안.
    사용자 승인 "이번 결과를 배치 틀로 저장해 다음에 그대로 꺼내 쓰기": 글자 자리·크기·위계를 손으로 적지 않는다.
    기획.md 장의 `레이아웃:` 이름(없으면 첫 장 표지, 끝 장 마무리, 나머지는 틀의 첫 본문 역할)으로 역할을 고르고,
    문구 칸 이름(라벨·이름·제목·본문·쓰는 법·작은 글…)이 틀의 slot과 같으면 그 자리에 넣는다. " / "는 줄바꿈.
    그림 설명(bg.prompt)·design_prompt·강조색은 Claude가 디자인.md를 보고 채운다. slides.json이 이미 있으면 slides.초안.json으로."""
    proj = find_project(a.p)
    spec = json.load(open(os.path.splitext(a.args[0])[0] + ".layout.json", encoding="utf-8"))
    pre = spec.get("합성")
    if not pre:
        die('이 스타일 카드에는 합성 배치 틀(layout.json의 "합성")이 없습니다. SIL card-texts로 자리를 뽑아 직접 적으세요.')
    plan = open(os.path.join(proj, "기획.md"), encoding="utf-8").read()
    secs = [s_ for s_ in re.split(r"\n(?=## \d{2} · )", plan) if re.match(r"## \d{2} · ", s_)]
    roles = pre["roles"]
    accent = getattr(a, "accent", None) or pre.get("style", {}).get("accent_color", "#FFD54A")
    body_role = next((r for r in roles if r not in ("표지", "마무리")), "표지")
    slides, missing = [], []
    for i, sec in enumerate(secs):
        no = int(sec[3:5])
        body = sec.split("\n", 1)[1] if "\n" in sec else ""
        text_part, _, src_part = body.partition("\n소재")
        items = []
        for l in text_part.splitlines():
            if l.strip().startswith("- ") and ":" in l:
                k, _, v = l.strip()[2:].partition(":")
                items.append([k.strip(), v.strip()])
        lay = re.search(r"레이아웃:\s*(\S+)", src_part)
        role = lay.group(1) if lay and lay.group(1) in roles else ("표지" if i == 0 else "마무리" if i == len(secs) - 1 and "마무리" in roles else body_role)
        tpl = roles[role]
        texts = []
        for t in tpl["texts"]:
            t = dict(t)
            slot = t.pop("slot", None)
            prefix, suffix = t.pop("prefix", ""), t.pop("suffix", "")
            if slot:
                hit = next((it for it in items if it[0] == slot), None)
                if hit is None:
                    if not t.pop("optional", False):
                        missing.append("%02d장: 기획에 '%s' 칸 없음" % (no, slot))
                    continue
                items.remove(hit)
                t["text"] = prefix + hit[1].replace(" / ", "\n") + suffix
            t.pop("optional", None)
            if t.get("color") == "강조":      # 틀에는 색 이름만 있다. 강조색은 주제마다 새로 정한다(--accent)
                t["color"] = accent
            texts.append(t)
        ai = re.search(r"AI 그림:\s*(.+)", src_part)
        slides.append({"no": no, "role": role,
                       "bg": {"source": "ai" if ai or "재료" not in src_part else "photo", "file": "", "desc": "", "focus": 0.5,
                              "prompt": ((ai.group(1).strip() + ". ") if ai else "") + tpl.get("bg_hint", "")},
                       "motion": {"use": False, "prompt": ""}, "texts": texts,
                       "text_area": tpl.get("text_area", "bottom"), "duration": 5})
    data = {"title": plan.splitlines()[0].lstrip("# ").strip(), "style": dict(pre.get("style", {}), accent_color=accent),
            "design_prompt": "<디자인.md의 그림 콘셉트를 영어 두세 문장으로. " + pre.get("bg_rule", "") + ">", "slides": slides}
    out = os.path.join(proj, "slides.json")
    if os.path.exists(out) and not a.force:
        out = os.path.join(proj, "slides.초안.json")
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out)
    for m_ in missing:
        print("  ·", m_)
    print("다음: design_prompt·accent_color·장별 bg.prompt 채우기 → CN gen 1,2(두 장 먼저) → SIL shade 1,2 --auto → SIL text-check --fit → CN preview 1,2 → 확인받고 나머지")
    log(proj, "slides-draft %s" % os.path.basename(a.args[0]))


def _final_sheet(proj, out):
    """5_최종의 장들을 한 장으로(영상은 건너뜀) — 합성 길 프로젝트의 완성 미리보기."""
    from PIL import Image
    fs = sorted(f for f in glob.glob(os.path.join(proj, "5_최종", "[0-9][0-9].png")))
    if not fs:
        return False
    ims = [Image.open(f).convert("RGB") for f in fs]
    h = 540
    ims = [im.resize((round(im.width * h / im.height), h)) for im in ims]
    cols = 5
    w = ims[0].width
    rows_n = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 10) + 10, rows_n * (h + 10) + 10), (24, 24, 24))
    for k, im in enumerate(ims):
        sheet.paste(im, (10 + (k % cols) * (w + 10), 10 + (k // cols) * (h + 10)))
    sheet.save(out, quality=88)
    return True


def cmd_canva_ops(a):
    """`SIL canva-ops [--design <read-design 결과 파일>]` — (합성 길) 완성한 세트를 캔바에서 직접 고칠 수 있게 옮길 동작을 만든다
    (사용자: "캔바나 캡컷에서 안 해?" — 합성 길 완성본은 글자가 구워진 PNG라 캔바에서 못 고친다).
    먼저 글자 없는 배경 `2_클린/NN_클린.png`를 캔바에 올려 설정.json `canva.media`에 {"01": "M…"}로 적어 둔다.
    1차: 장마다 add_page + insert_fill(배경 꽉 채움) + add_text(자리) → 2_클린/_canva_ops.json (page_id 자리는 <PAGE_ID>)
    2차(--design): 글 내용으로 요소를 찾아 format_text(크기·굵기·색·줄 간격·정렬) → 2_클린/_canva_format.json
    한계: 캔바 기본 글꼴이라 폭이 10%쯤 넓다(꽉 찬 줄은 크기를 8% 줄여 넣는다). 한 글상자 안 부분 색은 안 돼서
    `[머리말]  내용` 꼴은 글상자 둘로 나누고, 문장 속 [강조]는 흰색으로 들어간다. 글자 그림자는 없다."""
    proj = find_project(a.p)
    s = settings(proj)
    cn.W, cn.H = s["size"]
    W, H = cn.W, cn.H
    data = json.load(open(os.path.join(proj, "slides.json"), encoding="utf-8"))
    style = data.get("style", {})
    media = s.get("canva", {}).get("media", {})
    acc = style.get("accent_color", "#FFD54A")
    plan = []
    for sl in data["slides"]:
        nn = "%02d" % sl["no"]
        ops = [{"type": "insert_fill", "page_id": "<PAGE_ID>", "asset_type": "image", "asset_id": media.get(nn, "<MEDIA_%s>" % nn),
                "alt_text": "배경 그림 %s" % nn, "top": 0, "left": 0, "width": W, "height": H}]
        fmts = []
        for t in sl.get("texts", []):
            if not t.get("text"):
                continue
            size, lg = int(t["size"]), float(t.get("line_gap", 1.3))
            color = t.get("color", style.get("text_color", "#FFFFFF"))
            weight = "bold" if t.get("weight", style.get("font", "Bold")) in ("SemiBold", "Bold", "ExtraBold", "Black") else "normal"
            left, top, bw, bh = cn.block_box(t, style)[:4]
            x = t.get("x", 0.06)
            usable = W - 80 if t.get("align", "left") == "center" else W * (1 - 2 * min(x, 1 - x))   # 가운데 정렬은 x=0.5라 옛 식이면 폭이 0이 된다(2026-11-04)
            fs = round(size * 0.92) if bw / usable > 0.85 else size      # 캔바 글꼴이 넓어 꽉 찬 줄은 줄여 넣는다
            ctop = round(top - (lg - 1) * size / 2)
            runs = cn.split_runs(t["text"])
            align = t.get("align", "left")
            pieces = []
            if align == "left" and "\n" not in t["text"] and len(runs) >= 2 and runs[0][1]:
                fnt = cn.block_box(t, style)[6]
                w0 = fnt.getlength(runs[0][0]) * fs / size * 1.1
                rest = "".join(r for r, _ in runs[1:])
                pieces.append((runs[0][0], round(left), acc))
                pieces.append((rest.strip(), round(left + w0 + fnt.getlength(rest[:len(rest) - len(rest.lstrip())]) * fs / size), color))
            else:
                pieces.append(("".join(r for r, _ in runs), None, color))
            for txt, lx, col in pieces:
                op = {"type": "add_text", "page_id": "<PAGE_ID>", "text": txt, "top": ctop}
                if align == "right":
                    op.update(left=round(x * W - 460), width=460)
                elif align == "center":
                    op.update(left=round(x * W - 450), width=900)
                else:
                    op["left"] = lx if lx is not None else round(left)
                ops.append(op)
                fmts.append({"text": txt, "formatting": {"font_size": fs, "font_weight": weight, "color": col, "line_height": round(lg, 2),
                                                        "text_align": {"left": "start", "center": "center", "right": "end"}[align]}})
        plan.append({"no": sl["no"], "add_page": {"type": "add_page", "width": W, "height": H, "title": nn, "background_color": "#14110F"},
                     "ops": ops, "formats": fmts})
    path = os.path.join(proj, "2_클린", "_canva_ops.json")
    if not a.design:
        json.dump(plan, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("%d장 · 동작 %d개 → %s" % (len(plan), sum(len(p_["ops"]) for p_ in plan), path))
        print("순서: 빈 디자인에서 read-design(open_transaction) → 장마다 add_page → 그 page_id로 ops 적용 → 다 넣고 read-design 결과 파일로 --design 2차")
        return
    pages = _load_design(a.design)["design_content"]["pages"]
    offset = len(pages) - len(plan)          # 처음부터 있던 페이지(빈 디자인의 1쪽 등)는 앞에 있다고 본다
    out, miss = {}, []
    for k, pl in enumerate(plan):
        pg = pages[k + offset]
        tels = [e for e in pg["elements"] if e["type"] == "text"]
        used, ops = set(), []
        for f in pl["formats"]:
            el = next((e for e in tels if e["id"] not in used and e["textRegions"][0]["characters"].strip() == f["text"].strip()), None)
            if not el:
                miss.append("%d장 '%s'" % (pl["no"], f["text"][:10]))
                continue
            used.add(el["id"])
            ops.append({"type": "format_text", "locator_id": el["locator_id"], "formatting": f["formatting"]})
        out[k + offset + 1] = ops
    path = os.path.join(proj, "2_클린", "_canva_format.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("서식 동작 → %s" % path + (" · 못 찾은 글 %d개: %s" % (len(miss), ", ".join(miss[:6])) if miss else ""))


ARK_BASES = ["https://ark.ap-southeast.bytepluses.com/api/v3", "https://ark.cn-beijing.volces.com/api/v3"]
MOTION_TAIL = (" Static locked-off camera, no camera movement, no zoom. Subtle motion only. Keep the composition, the character design, "
               "the colors and the dark lower area identical to the image. No new objects, no text, no logos.")


def _ark(method, url, key, body=None):
    """Seedance(BytePlus ModelArk) API 한 번 부르기. 키는 어디에도 찍지 않는다."""
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8") if body is not None else None, method=method,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "User-Agent": "cardnews-skill/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {"error": {"message": str(e)}}
    except Exception as e:   # 연결 실패 등
        return 0, {"error": {"message": str(e)}}


def cmd_animate(a):
    """`SIL animate <번호|all> [--seconds 5] [--resolution 720p] [--model <id>] [--noloop] [--dry]` — (합성 길) 그림을 움직이는 영상으로.
    사용자: "힉스필드 개비싸네, 안 쓴다. seedance에서 api 연결해서 할게" → 힉스필드 MCP 대신 Seedance API(BytePlus ModelArk).
    키는 `~/.config/cardnews/.env`의 ARK_API_KEY. 장마다 slides.json motion.prompt(영어, 무엇이 움직이는지 하나)를 읽고,
    `2_클린/NN_클린.png`(그림자까지 입힌 그림)를 그대로 첫 장면(기본은 끝 장면도 같은 그림 → 반복 재생이 이어진다)으로 넣는다. 출력 비율은 그림을 따른다.
    결과는 `3_애니/NN_원본.mp4` → 카드 크기로 맞춘 `3_애니/NN_애니.mp4`. 쓴 토큰을 장마다 찍는다. --dry는 부르지 않고 요청 요약만.
    기본값은 config.json의 seedance_model(기본 dreamina-seedance-2-0-fast-260128)·seedance_resolution(720p)·seedance_seconds(5)."""
    import base64
    import time
    from PIL import Image
    proj = find_project(a.p)
    s = settings(proj)
    cn.W, cn.H = s["size"]
    cn.load_env()
    cfg = cn.load_config()
    key = os.environ.get("ARK_API_KEY", "")
    if not key and not a.dry:
        die("Seedance 키가 없습니다. ~/.config/cardnews/.env 에 ARK_API_KEY=… 한 줄을 넣어 주세요(채팅에 붙여넣지 않는다).")
    data = json.load(open(os.path.join(proj, "slides.json"), encoding="utf-8"))
    target = a.args[0] if a.args else "all"
    want = None if target == "all" else {int(x) for x in target.split(",")}
    model = a.model or cfg.get("seedance_model", "dreamina-seedance-2-0-fast-260128")
    res = a.resolution or cfg.get("seedance_resolution", "720p")
    secs = int(a.seconds or cfg.get("seedance_seconds", 5))
    os.makedirs(os.path.join(proj, "3_애니"), exist_ok=True)
    bases = [cfg["seedance_base"]] if cfg.get("seedance_base") else ARK_BASES
    base, jobs = None, []
    for sl in data["slides"]:
        no = sl["no"]
        if want is not None and no not in want:
            continue
        prompt = (sl.get("motion") or {}).get("prompt", "").strip()
        src = os.path.join(proj, "2_클린", "%02d_클린.png" % no)
        if not prompt or not os.path.exists(src):
            print("%02d: %s, 건너뜀" % (no, "motion.prompt 없음" if not prompt else "2_클린 그림 없음"))
            continue
        im = Image.open(src).convert("RGB")
        W, H = im.size
        # 첫 장면을 넣으면 출력 비율이 그 그림을 따른다(2026-09-30 실측: ratio를 같이 보내면 400).
        # 다만 4:5를 그대로 내주는 건 2.5뿐이다. 2.0은 3:4로 바꾸면서 좌우를 잘라 피사체가 커지고 가장자리 소품이 잘린다(실측 834x1112).
        # 그래서 2.5가 아닌 모델에는 위아래를 가장자리 색으로 덧대 3:4로 넣고, 받은 영상은 가운데만 쓴다(CN fit)
        th = round(W * 4 / 3)
        if "2-5" not in model and th > H:
            pad = (th - H) // 2
            canvas = Image.new("RGB", (W, th))
            canvas.paste(im.crop((0, 0, W, 1)).resize((W, pad)), (0, 0))
            canvas.paste(im, (0, pad))
            canvas.paste(im.crop((0, H - 1, W, H)).resize((W, th - H - pad)), (0, pad + H))
            im = canvas
        inp = os.path.join(proj, "3_애니", "%02d_입력.jpg" % no)
        im.save(inp, quality=92)
        url = "data:image/jpeg;base64," + base64.b64encode(open(inp, "rb").read()).decode("ascii")
        content = [{"type": "text", "text": prompt + MOTION_TAIL},
                   {"type": "image_url", "image_url": {"url": url}, "role": "first_frame"}]
        if not a.noloop:
            content.append({"type": "image_url", "image_url": {"url": url}, "role": "last_frame"})
        body = {"model": model, "content": content, "duration": secs, "resolution": res,
                "watermark": False, "generate_audio": False}
        if a.dry:
            print("%02d: %s · %s · %d초 · %s · 움직임: %s" % (no, model, res, secs, "처음=끝" if not a.noloop else "끝 자유", prompt[:70]))
            continue
        tid = None
        for b in ([base] if base else bases):
            code, d = _ark("POST", b + "/contents/generations/tasks", key, body)
            if code == 200 and d.get("id"):
                base, tid = b, d["id"]
                break
            msg = (d.get("error") or {}).get("message", str(d))[:300]
            print("%02d: 요청 실패(%s, %s): %s" % (no, b.split("//")[1].split("/")[0], code, msg))
        if tid:
            jobs.append((no, tid))
            print("%02d: 요청 보냄 (%s)" % (no, tid))
    if a.dry or not jobs:
        return
    waiting, t0, total = dict(jobs), time.time(), 0
    while waiting and time.time() - t0 < 1500:
        time.sleep(10)
        for no, tid in list(waiting.items()):
            code, d = _ark("GET", base + "/contents/generations/tasks/" + tid, key)
            st = d.get("status")
            if st == "succeeded":
                video = (d.get("content") or {}).get("video_url")
                raw = os.path.join(proj, "3_애니", "%02d_원본.mp4" % no)
                urllib.request.urlretrieve(video, raw)
                tok = (d.get("usage") or {}).get("total_tokens") or (d.get("usage") or {}).get("completion_tokens") or 0
                total += tok
                print("%02d: 완성 · 토큰 %s → %s" % (no, tok or "?", raw))
                del waiting[no]
            elif st in ("failed", "cancelled", "expired") or code >= 400:
                print("%02d: 실패(%s): %s" % (no, st or code, str(d.get("error") or d)[:300]))
                del waiting[no]
    for no in waiting:
        print("%02d: 25분 안에 안 끝남 (작업 번호 %s)" % (no, waiting[no]))
    done = ",".join(str(no) for no, _ in jobs if no not in waiting and os.path.exists(os.path.join(proj, "3_애니", "%02d_원본.mp4" % no)))
    if done:
        subprocess.run([sys.executable, os.path.join(ENGINE, "cn.py"), "fit", done, "-p", proj])
    print("쓴 토큰 합계 %s · 모델 %s · %s · %d초" % (total or "?", model, res, secs))
    log(proj, "animate %s (%s %s %ds, tokens %s)" % (target, model, res, secs, total or "?"))


def cmd_status(a):
    cfg = cn.load_config()
    rows = sorted((os.path.dirname(x) for x in glob.glob(os.path.join(cfg["projects_dir"], "*", "진행.md"))), reverse=True)[:8]
    if not rows:
        print("아직 카드뉴스 프로젝트가 없습니다.")
    for p in rows:
        step = ""
        prog = os.path.join(p, "진행.md")
        if os.path.exists(prog):
            m = re.search(r"현재 단계: (.+)", open(prog, encoding="utf-8").read())
            step = m.group(1) if m else ""
        print(f"{os.path.basename(p)}  ·  {step}")


# ─────────────── 재료 ───────────────

def cmd_inventory(a):
    proj = find_project(a.p)
    settings(proj)
    from PIL import Image, ImageDraw
    src = os.path.join(proj, "재료")
    files = sorted(f for f in glob.glob(os.path.join(src, "**", "*"), recursive=True)
                   if f.lower().endswith(PHOTO + VIDEO) and "_번호표" not in f and "_장면표" not in f)
    if not files:
        die("재료/ 폴더가 비어 있습니다. 사진·영상을 넣어 주세요.")
    photos = [f for f in files if f.lower().endswith(PHOTO)]
    videos = [f for f in files if f.lower().endswith(VIDEO)]
    lines = [f"# 재료 목록 · 사진 {len(photos)}장 · 영상 {len(videos)}개\n", "| 번호 | 파일 | 종류 | 크기·길이 |", "|---|---|---|---|"]
    fnt = cn.font_for("Bold", 26)
    tiles = []
    for i, f in enumerate(photos, 1):
        rel = os.path.relpath(f, proj)
        try:
            im = cn.open_image(f)
            lines.append(f"| P{i:02d} | {rel} | 사진 | {im.width}x{im.height} |")
            im.thumbnail((300, 300))
            tiles.append((f"P{i:02d}", im))
        except Exception as e:
            lines.append(f"| P{i:02d} | {rel} | 사진 | 열 수 없음 ({e}) |")
    stems = {os.path.splitext(p)[0].lower() for p in photos}
    live = 0
    for i, f in enumerate(videos, 1):
        dur, hdr, _ = cn.video_info(f)
        note = " · HDR" if hdr else ""
        # 아이폰 라이브 포토: 같은 이름의 사진 + 3초 안팎 영상. 짧은 움직임 컷으로 쓸 수 있지만 따로 표시한다
        if os.path.splitext(f)[0].lower() in stems and dur <= 4:
            note += " · 라이브 포토 조각"
            live += 1
        lines.append(f"| V{i:02d} | {os.path.relpath(f, proj)} | 영상 | {dur:.1f}초{note} |")
    if live:
        lines.insert(1, f"라이브 포토 조각 {live}개 포함 — 같은 이름 사진의 움직이는 버전(3초 안팎). 장면표는 만들지 않는다.\n")
    # 사진 번호표: 한 장에 20칸
    for k in range(0, len(tiles), 20):
        chunk = tiles[k:k + 20]
        sheet = Image.new("RGB", (5 * 310 + 10, ((len(chunk) + 4) // 5) * 310 + 10), "white")
        d = ImageDraw.Draw(sheet)
        for j, (label, im) in enumerate(chunk):
            x, y = 10 + (j % 5) * 310, 10 + (j // 5) * 310
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + 70, y + 34], fill=(0, 0, 0))
            d.text((x + 6, y + 3), label, font=fnt, fill=(255, 255, 0))
        out = os.path.join(src, f"_번호표_{k // 20 + 1}.jpg")
        sheet.save(out, quality=85)
        print(out)
    for i, f in enumerate(videos, 1):
        if os.path.splitext(f)[0].lower() in stems and cn.video_info(f)[0] <= 4:
            continue  # 라이브 포토 조각은 사진 번호표로 충분하다
        for p in cn.contact_sheet(f, os.path.join(src, f"_장면표_V{i:02d}")):
            print(p)
    with open(os.path.join(src, "_목록.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(os.path.join(src, "_목록.md"))
    log(proj, f"inventory 사진 {len(photos)} 영상 {len(videos)}")


def cmd_prep(a):
    proj = find_project(a.p)
    settings(proj)
    f = a.args[0] if os.path.isabs(a.args[0]) else os.path.join(proj, a.args[0])
    nn = f"{int(a.args[1]):02d}"
    if not os.path.exists(f):
        die(f"파일이 없습니다: {f}")
    for old in glob.glob(os.path.join(proj, "2_소재", f"{nn}.*")):
        os.remove(old)
    if f.lower().endswith(PHOTO):
        out = os.path.join(proj, "2_소재", f"{nn}.jpg")
        cn.cover(cn.open_image(f), a.focus).save(out, quality=94)
    else:
        out = os.path.join(proj, "2_소재", f"{nn}.mp4")
        _, hdr, audio = cn.video_info(f)
        start = a.start or 0.0
        dur = (a.end - start) if a.end else 5.0
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-t", f"{dur:.3f}", "-i", f,
               "-vf", cn.cover_filter(a.focus) + ",fps=30", *cn.encode_args(hdr), "-an",
               "-movflags", "+faststart", out]
        cn.run(cmd)
        if not a.keep_subs and _has_subs(out):
            print(f"   박힌 자막이 보여서 지웁니다 (원본은 {nn}_자막.mp4, 그대로 두려면 --keep-subs)")
            a.args = [out]
            cmd_clean_video(a)
    print(out)
    log(proj, f"prep {nn} ← {os.path.basename(f)}")


def _has_subs(path, samples=6):
    """영상에 흰 자막이 박혀 있는지: 고르게 뽑은 프레임 중 40% 이상에서 자막 모양이 잡히면 있다고 본다."""
    try:
        import cv2
    except ImportError:
        return False
    cap = cv2.VideoCapture(path)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    hit = 0
    for k in range(samples):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (k + 0.5) / samples))
        ok, fr = cap.read()
        if ok and _white_text_mask(fr).sum() > 255 * 400:
            hit += 1
    cap.release()
    return hit >= samples * 0.4


def _subtitle_mask(im, box=None, band=(0.44, 0.62)):
    """자막 글자 자리 마스크. box(x,y,w,h)를 주면 그 칸만, 없으면 화면 가운데 띠에서 흰 글자+검은 테두리를 찾는다."""
    import cv2
    import numpy as np
    h, w = im.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    if box:
        x, y, bw, bh = box
        mask[y:y + bh, x:x + bw] = 255
        return mask
    y0, y1 = int(h * band[0]), int(h * band[1])
    g = cv2.cvtColor(im[y0:y1], cv2.COLOR_BGR2GRAY)
    white, dark = (g > 225).astype(np.uint8), (g < 60).astype(np.uint8)
    k = np.ones((7, 7), np.uint8)
    m = (white & cv2.dilate(dark, k)) | (dark & cv2.dilate(white, k))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9, 9), np.uint8)))
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i][3] < h * 0.055 and st[i][4] > 30:   # 글자 한 줄 높이보다 낮은 덩어리만
            keep[lab == i] = 1
    mask[y0:y1] = cv2.dilate(keep, np.ones((5, 5), np.uint8)) * 255
    return mask


def _clean(src, dst, box=None):
    import cv2
    im = cv2.imread(src)
    m = _subtitle_mask(im, box)
    cv2.imwrite(dst, cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA) if m.any() else im, [cv2.IMWRITE_JPEG_QUALITY, 97])
    return int(m.any())


def cmd_frames(a):
    """자막이 박힌 영상에서 장면이 바뀌는 첫 프레임을 뽑는다. 타자식 자막은 이때 한두 글자뿐이라 지우기 쉽다.
    재료/컷/<이름>_<초>.jpg 원본 + 재료/컷/clean/ 자막 지운 것 + 재료/컷/_컷표_<이름>.jpg(위 원본, 아래 지운 것)."""
    proj = find_project(a.p)
    settings(proj)
    try:
        import cv2  # noqa: F401
    except ImportError:
        die("OpenCV가 없습니다: ~/.config/cardnews/venv/bin/pip install opencv-python-headless")
    from PIL import Image, ImageDraw
    f = a.args[0] if os.path.isabs(a.args[0]) else os.path.join(proj, a.args[0])
    stem = os.path.splitext(os.path.basename(f))[0][:20]
    out = os.path.join(proj, "재료", "컷")
    os.makedirs(os.path.join(out, "clean"), exist_ok=True)
    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "select='gt(scene\\,0.2)',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True)
    times = [0.0] + [float(t) for t in re.findall(r"pts_time:([0-9.]+)", res.stderr)]
    fnt = cn.font_for("Bold", 22)
    tiles = []
    for t in times:
        t = round(t + 0.03, 2)
        raw = os.path.join(out, f"{stem}_{t:05.2f}.jpg")
        cn.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", f, "-frames:v", "1", "-q:v", "1", raw])
        cl = os.path.join(out, "clean", os.path.basename(raw))
        _clean(raw, cl)
        tiles.append((f"{t:.2f}초", raw, cl))
    for k in range(0, len(tiles), 8):
        chunk = tiles[k:k + 8]
        tw, th = 200, 356
        sheet = Image.new("RGB", (len(chunk) * (tw + 8) + 8, th * 2 + 24), "white")
        d = ImageDraw.Draw(sheet)
        for j, (label, raw, cl) in enumerate(chunk):
            x = 8 + j * (tw + 8)
            sheet.paste(Image.open(raw).convert("RGB").resize((tw, th)), (x, 8))
            sheet.paste(Image.open(cl).convert("RGB").resize((tw, th)), (x, th + 16))
            d.rectangle([x, 8, x + 110, 38], fill=(0, 0, 0))
            d.text((x + 6, 10), label, font=fnt, fill=(255, 255, 0))
        p = os.path.join(out, f"_컷표_{stem}_{k // 8 + 1}.jpg")
        sheet.save(p, quality=85)
        print(p)
    log(proj, f"frames {os.path.basename(f)} 컷 {len(tiles)}개")


def cmd_clean(a):
    """사진 한 장의 남은 자막 글자를 지운다. 자동으로 라벨까지 번지면 --box x,y,w,h로 그 칸만 지운다."""
    proj = find_project(a.p)
    f = a.args[0] if os.path.isabs(a.args[0]) else os.path.join(proj, a.args[0])
    box = tuple(int(v) for v in a.box.split(",")) if a.box else None
    dst = os.path.join(os.path.dirname(f), "clean", os.path.basename(f)) if "/clean/" not in f else f
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    _clean(f, dst, box)
    print(dst)


def _white_text_mask(fr, band=(0.38, 0.70)):
    """흰 자막 글자 = 아주 밝고 색이 없는 '가는 획'. 흰 모자·벽 같은 큰 흰 덩어리는 열림 연산으로 빼고 가는 획만 남긴다.
    (2026-09-27 실측: 흑백 대비로 찾는 방식은 분홍·흰 배경에서 절반만 잡혔다)"""
    import cv2
    import numpy as np
    h, w = fr.shape[:2]
    y0, y1 = int(h * band[0]), int(h * band[1])
    b = fr[y0:y1].astype(np.int16)
    mn, mx = b.min(2), b.max(2)
    white = ((mn > 215) & (mx - mn < 28)).astype(np.uint8)
    thick = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((11, 11), np.uint8))
    thin = white & (1 - cv2.dilate(thick, np.ones((5, 5), np.uint8)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(thin, np.ones((13, 13), np.uint8)))
    keep = np.zeros_like(thin)
    for i in range(1, n):
        if st[i][3] < h * 0.08 and st[i][2] > 15:
            keep[lab == i] = 1
    m = keep & cv2.dilate(thin, np.ones((3, 3), np.uint8))
    out = np.zeros((h, w), np.uint8)
    out[y0:y1] = cv2.dilate(m, np.ones((19, 19), np.uint8)) * 255   # 검은 테두리까지 덮게 넉넉히
    return out


def cmd_clean_video(a):
    """영상의 박힌 자막을 프레임마다 지운다(2026-09-27: 표지를 글상자로 가리니 영상이 안 보인다는 피드백).
    2_소재/NN.mp4를 그대로 덮어쓰고 원본은 NN_자막.mp4로 남긴다. 제품 라벨이 화면 가운데 오는 영상엔 쓰지 않는다."""
    import cv2
    proj = find_project(a.p)
    f = a.args[0] if os.path.isabs(a.args[0]) else os.path.join(proj, a.args[0])
    keep = f[:-4] + "_자막.mp4"
    if not os.path.exists(keep):
        os.replace(f, keep)
    cap = cv2.VideoCapture(keep)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", f], stdin=subprocess.PIPE)
    frames, masks = [], []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(fr)
        masks.append(_white_text_mask(fr))
    n, hit, win = len(frames), 0, 4
    for i, fr in enumerate(frames):
        # 자막은 여러 프레임 같은 자리에 머문다. 앞뒤 4프레임 마스크를 합쳐 흰 배경 위에서 놓친 프레임을 메운다
        m = masks[max(0, i - win)].copy()
        for j in range(max(0, i - win) + 1, min(n, i + win + 1)):
            m |= masks[j]
        if m.any():
            fr = cv2.inpaint(fr, m, 13, cv2.INPAINT_TELEA)
            hit += 1
        enc.stdin.write(fr.tobytes())
    cap.release()
    enc.stdin.close()
    enc.wait()
    print(f"{f}  ({n}프레임 중 {hit}프레임에서 자막 지움, 원본 {os.path.basename(keep)})")
    log(proj, f"clean-video {os.path.basename(f)} {hit}/{n}")


def _text_width(s, fs):
    """캔바 Noto Sans KR 대략 폭. 한글 1.0, 영문 소문자 0.55, 대문자·숫자 0.62, 공백 0.26, 문장부호 0.32 (em 기준)."""
    w = 0.0
    for ch in s:
        if "가" <= ch <= "힣" or ch in "✓①②③④⑤":
            w += 1.0
        elif ch == " ":
            w += 0.26
        elif ch.isupper() or ch.isdigit():
            w += 0.62
        elif ch.isalpha():
            w += 0.55
        else:
            w += 0.32
    return w * fs


PAD_X, PAD_Y, GAP = 34, 20, 16


def _fit_page(pg):
    """한 페이지 요소로 레이아웃·가독성 문제와 고칠 동작을 만든다. 글상자는 글자 폭+좌우 34, 글자 높이+위아래 20, 사이 16."""
    W, H = pg["dimensions"]["width"], pg["dimensions"]["height"]
    els = pg["elements"]
    texts = [e for e in els if e["type"] == "text"]
    boxes = [e for e in els if e["type"] == "shape" and e["width"] < W * 0.97]
    ops, msgs, info = [], [], {}
    for t in texts:
        r = t["textRegions"][0]
        f = r["formatting"]
        fs, lh = f["fontSize"], f.get("lineHeight", 1.4)
        lines = r["characters"].split("\n")
        tw = max(_text_width(l, fs) for l in lines)
        th = len(lines) * fs * lh
        info[t["id"]] = (tw, th, fs, lines)
        if fs < (20 if lines[0].startswith("출처") else 26):   # 출처 표기는 작게 두는 게 맞다
            msgs.append(f"글씨 작음 {fs:.0f}px: {lines[0][:14]}")
        if len(lines) >= 3 and fs < 60:
            msgs.append(f"문단형 글상자({len(lines)}줄): {lines[0][:14]} → 2줄 이하로")
        if tw > W - 120:
            msgs.append(f"한 줄이 화면보다 김({tw:.0f}px): {lines[0][:14]} → 줄바꿈이나 글자 줄이기")
        if t["top"] + th > H - 30:
            if lines[0].startswith("출처"):   # 출처는 알아서 올린다
                ops.append({"type": "position_element", "locator_id": t["locator_id"], "top": round(H - 40 - th), "left": round(t["left"])})
            else:
                msgs.append(f"아래 가장자리 침범: {lines[0][:14]}")
    pairs = []
    for b in boxes:
        inside = [t for t in texts if b["left"] <= t["left"] + 5 and t["top"] + 5 >= b["top"]
                  and t["top"] < b["top"] + b["height"] and t["left"] < b["left"] + b["width"]]
        if inside:
            pairs.append((b, inside))
    for b, inside in pairs:
        tw = max(info[t["id"]][0] for t in inside)
        th = sum(info[t["id"]][1] for t in inside) + 8 * (len(inside) - 1)
        b["_w"], b["_h"] = min(W - 2 * 60, tw + 2 * PAD_X), th + 2 * PAD_Y
        if abs(b["width"] - b["_w"]) > 40 or abs(b["height"] - b["_h"]) > 20:
            msgs.append(f"글상자 크기 안 맞음 {b['width']:.0f}x{b['height']:.0f} → {b['_w']:.0f}x{b['_h']:.0f}: "
                        f"{info[inside[0]['id']][3][0][:14]}")
    pairs.sort(key=lambda p: p[0]["top"])
    cur = prev_bottom = None
    placed = {}
    for b, inside in pairs:
        # 원래 배치에서 앞 상자와 60px 안으로 붙어 있던 상자만 한 묶음으로 다시 쌓는다
        stacked = prev_bottom is not None and b["top"] - prev_bottom < 60
        top = cur + GAP if stacked else b["top"]
        prev_bottom = b["top"] + b["height"]
        cur = top + b["_h"]
        ops.append({"type": "resize_element", "locator_id": b["locator_id"], "width": round(b["_w"]), "height": round(b["_h"])})
        ops.append({"type": "position_element", "locator_id": b["locator_id"], "top": round(top), "left": round(b["left"])})
        y = top + PAD_Y
        for t in sorted(inside, key=lambda t: t["top"]):
            th = info[t["id"]][1]
            ops.append({"type": "resize_element", "locator_id": t["locator_id"], "width": round(b["_w"] - 2 * PAD_X + 12)})
            ops.append({"type": "position_element", "locator_id": t["locator_id"], "top": round(y), "left": round(b["left"] + PAD_X)})
            placed[t["id"]] = y
            y += th + 8
    for i, t1 in enumerate(texts):
        for t2 in texts[i + 1:]:
            y1, y2 = placed.get(t1["id"], t1["top"]), placed.get(t2["id"], t2["top"])
            h1, h2 = info[t1["id"]][1], info[t2["id"]][1]
            w1, w2 = min(t1["width"], info[t1["id"]][0]), min(t2["width"], info[t2["id"]][0])
            if (t1["left"] < t2["left"] + w2 and t2["left"] < t1["left"] + w1 and y1 < y2 + h2 and y2 < y1 + h1):
                msgs.append(f"글자 겹침: {info[t1['id']][3][0][:10]} / {info[t2['id']][3][0][:10]}")
    return ops, msgs


def _load_design(path):
    d = json.loads(open(path, encoding="utf-8").read())
    if isinstance(d, list):
        d = json.loads(d[0]["text"])
    return d


def cmd_qa(a):
    """캔바 read-design 결과(JSON 파일)로 레이아웃·가독성을 점검하고 고칠 edit-design 동작을 만든다.
    `SIL qa <read-design 결과 파일>` → 문제 목록 + 2_소재/_qa_ops.json({쪽번호: [동작…]}).
    점검: 글상자와 글자 크기 불일치(촌스러움의 주원인, 피드백), 한 줄 넘침, 본문 26px 미만, 겹침, 아래 가장자리."""
    proj = find_project(a.p)
    pages = _load_design(a.args[0])["design_content"]["pages"]
    ops_all, problems = {}, 0
    for pi, pg in enumerate(pages, 1):
        ops, msgs = _fit_page(pg)
        ops_all[pi] = ops if msgs else []
        problems += len(msgs)
        print(f"── {pi:02d}쪽: " + ("통과" if not msgs else f"{len(msgs)}건"))
        for m in msgs:
            print("   ·", m)
    out = os.path.join(proj, "2_소재", "_qa_ops.json")
    json.dump(ops_all, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"문제 {problems}건 · 고칠 동작 → {out}")
    print("반복: 동작 적용 → read-design 다시 → SIL qa → 썸네일 눈으로 확인. 문제 0건 + 눈 확인 통과까지.")


def _roles(pg):
    """템플릿에서 복사한 페이지의 요소를 역할별로 나눈다(글자 크기·위치 기준)."""
    W = pg["dimensions"]["width"]
    els = pg["elements"]
    R = {"media": None, "extra_video": [], "boxes": [], "free": {}}
    for e in els:
        if e["type"] == "rect":
            if e["width"] >= W * 0.97 and R["media"] is None:
                R["media"] = e
            elif e["fill"]["media"]["type"] == "video":
                R["extra_video"].append(e)
    texts = [e for e in els if e["type"] == "text"]
    shapes = [e for e in els if e["type"] == "shape" and e["width"] < W * 0.97]
    used = set()
    for b in sorted(shapes, key=lambda b: b["top"]):
        inside = sorted([t for t in texts if b["left"] <= t["left"] + 5 and t["top"] + 5 >= b["top"]
                         and t["top"] < b["top"] + b["height"] and t["left"] < b["left"] + b["width"]],
                        key=lambda t: t["top"])
        if not inside:
            continue
        used.update(t["id"] for t in inside)
        if b["width"] < 320 and b["top"] < 260:
            R["free"]["라벨"] = (b, inside[0])
        else:
            R["boxes"].append((b, inside))
    for t in texts:
        if t["id"] in used:
            continue
        c = t["textRegions"][0]["characters"]
        fs = t["textRegions"][0]["formatting"]["fontSize"]
        role = ("계정" if c.startswith("@") else "제목" if fs >= 70 else "출처" if fs <= 24
                else "번호" if t["top"] < 200 and fs >= 40 else "작은글")
        R["free"][role] = (None, t)
    return R


def cmd_assemble_ops(a):
    """조립을 한 번에(2026-09-28): 조립.json + 방금 합친 디자인의 read-design 결과 → 장마다 넣을 동작(소재·문구·안 쓰는 칸 삭제)과
    글자에 맞춘 글상자 크기까지 한 목록으로 만든다. 결과 2_소재/_assemble_ops.json({쪽: [동작…]}).
    조립.json: {"01": {"media": "01", "제목": "첫 줄\\n둘째 줄", "번호": "01", "라벨": "기준 ①",
                       "박스": ["한 줄", "두 줄\\n이어서"] 또는 질문 장은 [["Q. …", "답\\n둘째 줄"], …],
                       "작은글": "…", "출처": "…", "계정": "@…"}, …}
    media는 설정.json canva.media(사진) 또는 canva.video(영상)의 키. 조립.json에 없는 칸은 지운다."""
    import copy
    proj = find_project(a.p)
    s = settings(proj)
    plan = json.load(open(os.path.join(proj, "조립.json"), encoding="utf-8"))
    pages = _load_design(a.args[0])["design_content"]["pages"]
    media, video = s.get("canva", {}).get("media", {}), s.get("canva", {}).get("video", {})
    fix = lambda v: v   # 줄바꿈은 JSON의 \n. " / "는 글자 그대로 둔다("유당 / 글루텐"처럼 빗금이 내용일 때가 있다)
    out, total = {}, 0
    for pi, pg in enumerate(pages, 1):
        nn = f"{pi:02d}"
        want = plan.get(nn)
        if want is None:
            print(f"── {nn}쪽: 조립.json에 없음, 건너뜀")
            continue
        R = _roles(pg)
        ops, gone, newtext = [], set(), {}
        for v in R["extra_video"]:
            ops.append({"type": "delete_element", "locator_id": v["locator_id"]})
            gone.add(v["id"])
        key = want.get("media")
        if key and R["media"]:
            if key in video:
                ops.append({"type": "update_fill", "locator_id": R["media"]["locator_id"], "asset_type": "video",
                            "asset_id": video[key], "alt_text": want.get("alt", f"{nn}장 영상")})
            elif key in media:
                ops.append({"type": "update_fill", "locator_id": R["media"]["locator_id"], "asset_type": "image",
                            "asset_id": media[key], "alt_text": want.get("alt", f"{nn}장 사진")})
            else:
                print(f"   ! {nn}쪽: 소재 '{key}'가 설정.json canva.media/video에 없음 (먼저 올리기)")
        for role, (b, t) in R["free"].items():
            if want.get(role):
                newtext[t["id"]] = fix(want[role])
            else:
                gone.add(t["id"])
                if b:
                    gone.add(b["id"])
        boxes = want.get("박스", [])
        if len(boxes) > len(R["boxes"]):
            print(f"   ! {nn}쪽: 박스 {len(boxes)}개인데 템플릿 칸은 {len(R['boxes'])}개 → 남는 문구는 다른 칸에 합치거나 레이아웃 바꾸기")
        for i, (b, inside) in enumerate(R["boxes"]):
            if i >= len(boxes):
                gone.add(b["id"])
                gone.update(t["id"] for t in inside)
                continue
            val = boxes[i] if isinstance(boxes[i], list) else [boxes[i]]
            for j, t in enumerate(inside):
                if j < len(val):
                    newtext[t["id"]] = fix(val[j])
                else:
                    gone.add(t["id"])
        for tid, txt in newtext.items():
            loc = next(e["locator_id"] for e in pg["elements"] if e["id"] == tid)
            ops.append({"type": "replace_text", "locator_id": loc, "text": txt})
        for e in pg["elements"]:
            if e["id"] in gone and e["type"] != "rect":
                ops.append({"type": "delete_element", "locator_id": e["locator_id"]})
        sim = copy.deepcopy(pg)
        sim["elements"] = [e for e in sim["elements"] if e["id"] not in gone]
        for e in sim["elements"]:
            if e["id"] in newtext:
                e["textRegions"][0]["characters"] = newtext[e["id"]]
        fit_ops, msgs = _fit_page(sim)
        ops += fit_ops
        out[pi] = ops
        msgs = [m for m in msgs if not m.startswith("글상자 크기")]   # 크기는 방금 맞췄다
        total += len(msgs)
        print(f"── {nn}쪽: 동작 {len(ops)}개" + ("" if not msgs else f" · 남은 문제 {len(msgs)}건"))
        for m in msgs:
            print("   ·", m)
    path = os.path.join(proj, "2_소재", "_assemble_ops.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"→ {path} · 남은 문제 {total}건")
    print("다음: 쪽마다 edit-design(keep_open)으로 이 동작을 그대로 적용 → SIL preview로 눈 확인 → 필요하면 SIL qa 한 바퀴")


def cmd_plan_qa(a):
    """기획.md 기계 점검(피드백: 내용 검수가 없다). 기획_가이드 3절의 도구 점검 항목.
    잡는 것: 장수, 메시지 줄, 글상자 수, 줄 길이, 숫자-근거, 1·2장 제품명, 마지막 장 행동, 레이아웃 3연속, 소재 반복."""
    proj = find_project(a.p)
    plan = open(os.path.join(proj, "기획.md"), encoding="utf-8").read()
    head = plan.split("\n## ", 1)[0]
    m = re.search(r"-\s*제품:\s*(.+)", head)
    product = [] if not m or m.group(1).strip() in ("없음", "") else \
        [w for w in re.split(r"[\s,/·()]+", m.group(1)) if len(w) >= 2]
    secs = [s for s in re.split(r"\n(?=## \d{2} · )", plan) if re.match(r"## \d{2} · ", s)]
    issues = []
    n = len(secs)
    if not 8 <= n <= 13:
        issues.append(f"전체: 장수 {n}장 (8~13장 권장)")
    for k in ("방향:", "누구에게:", "저장할 이유:", "핵심 카피:", "1장 감정:"):
        if k not in head:
            issues.append(f"전체: 머리말에 '{k}' 없음 (기획안에서 정한 내용)")
    pm = re.search(r"-\s*문단형 본문:\s*(\d+)", head)
    para_ok = int(pm.group(1)) if pm else 0   # 사용자 "본문 더 자세하게" — 본문을 서너 줄 문단으로 쓰는 스타일 허용
    num_re = re.compile(r"\d[\d,.]*\s*(억|만|천|%|배|개월|주|일|년|원|CFU|mg|g|kg|시간|분|명|회|위)")
    layouts, media = [], {}
    for s in secs:
        no = s[3:5]
        body = s.split("\n", 1)[1] if "\n" in s else ""
        text_part = body.split("소재", 1)[0]
        src_part = body.split("소재", 1)[1] if "소재" in body else ""
        msg = re.search(r"메시지:\s*(.+)", body)
        if not msg:
            issues.append(f"{no}장: '메시지:' 한 줄 없음")
        elif len(re.split(r"[,.]| 그리고 | 또 ", msg.group(1).strip())) > 2:
            issues.append(f"{no}장: 메시지가 두 개 이상으로 보임 → 쪼개기")
        bullets = [l.strip()[2:] for l in text_part.splitlines() if l.strip().startswith("- ")]
        boxes = [b for b in bullets if not re.match(r"(라벨|출처|계정명|제목)", b)]
        if len(boxes) > 4:
            issues.append(f"{no}장: 글상자 {len(boxes)}개 (4개 이하)")
        for b in bullets:
            key, _, val = b.partition(":")
            for line in val.split(" / "):
                line = line.strip()
                # 사용자 "너무 좁게 쓰고 있어. 넓게 써도 돼": 문단형 본문 스타일은 문장 단위로 적는다.
                # 한 줄 29자(영문·빈칸은 반 글자) = 40px 글자가 화면 폭을 꽉 채우는 길이. 화면 줄바꿈은 조립 때 `SIL text-check`가 폭을 재서 잡는다.
                # 글상자 스타일(캔바 길, 머리말에 '문단형 본문'이 없는 기획)은 22자·12자 그대로
                is_title = key.strip().startswith("제목")
                lim = (12 if (no == "01" or not para_ok) else 19) if is_title else (29 if para_ok else 22)
                # 문단형은 화면 폭 기준이라 영문·숫자·빈칸을 반 글자로 센다(한글 26자 + 빈칸 ≈ 40px 글자의 한 줄)
                ln = round(sum(0.55 if ord(ch) < 128 else 1 for ch in line)) if para_ok else len(line)
                if ln > lim and not line.startswith("("):
                    issues.append(f"{no}장: {key.strip()} 한 줄 {ln}자 > {lim}자: {line[:16]}…")
        if num_re.search(text_part) and "근거" not in src_part and "출처" not in text_part:
            issues.append(f"{no}장: 숫자가 있는데 소재에 '근거:' 없음")
        if no in ("01", "02") and product:
            title = " ".join(b for b in bullets if b.startswith("제목"))
            if any(p in title for p in product):
                issues.append(f"{no}장: 제목에 제품 이름({', '.join(product)}) — 첫 두 장은 내 이야기로")
        card = " ".join(b.partition(":")[2] for b in bullets if not re.match(r"(작은|출처|라벨|계정)", b))
        weak = re.findall(r"(수 있습니다|수 있어요|수 있음|것 같아요|것 같습니다|건 어떨까요|해 보세요\?)", card)
        if weak:
            issues.append(f"{no}장: 약한 끝맺음 '{weak[0]}' → 단정형으로 (법정 기능성·개인차 고지는 작은 글로)")
        # "무조건"은 2026-09-30에 뺐다: 사용자가 표지 제목에 직접 쓴 말("무조건 설치해야 할"). 효능 과장이 아닌 강조는 막지 않는다
        ads = [w for w in ("강력 추천", "강추", "인생템", "역대급", "완벽한", "최고의") if w in card]
        if ads:
            issues.append(f"{no}장: 광고 말투 '{ads[0]}'")
        emo = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", card.replace("✓", "")))
        if emo > 1:
            issues.append(f"{no}장: 이모지 {emo}개 (한 장 1개 이하)")
        for b in bullets:
            key, _, val = b.partition(":")
            parts = [x.strip() for x in val.split(" / ")]
            is_list = "목록" in key or "칸" in key or key.strip().startswith("표") or all(x.startswith("✓") for x in parts)   # 2026-10-05: `- 표:` 기한표·비교표는 줄마다 한 칸이라 문단이 아니다
            if para_ok and key.strip().startswith("본문") and len(parts) <= para_ok:
                avg = sum(len(x) for x in parts) / max(1, len(parts))
                if len(parts) >= 3 and avg < 17:
                    issues.append(f"{no}장: 본문을 잘게 끊었다(한 줄 평균 {avg:.0f}자) → 문장 단위로 적기. 짧은 줄이 왼쪽에 몰리면 좁아 보인다")
                continue   # 문단형 본문이 정체인 스타일(S-005 등) — 머리말 `- 문단형 본문: 4줄`
            if len(parts) >= 3 and not key.strip().startswith("제목") and not is_list:
                issues.append(f"{no}장: 글상자 하나가 3줄 이상 → 문단형, 쪼개거나 줄이기: {b[:18]}…")
                break
        lay = re.search(r"레이아웃:\s*(\S+)", src_part)
        layouts.append(lay.group(1) if lay else "?")
        src_chosen = "\n".join(l for l in src_part.splitlines() if "후보 →" not in l and "<고르기>" not in l)
        for f in re.findall(r"(V\d{2}\s*[\d.]+[~\-][\d.]+|V\d{2}\s*[\d.]+초|P\d{2}|리서치/캡처/\S+|AI 그림)", src_chosen):
            if f != "AI 그림":
                media.setdefault(f, []).append(no)
    if secs:
        t1 = " ".join(l for l in secs[0].split("소재", 1)[0].splitlines() if "제목" in l)
        if not (re.search(r"\?|\d", t1) or "!" in t1):
            issues.append("01장: 표지 제목에 질문·숫자가 없음 → 강한 키워드로 멈추게 하는지 눈 점검에서 꼭 확인")
        if "장치" not in plan or not all(k in plan for k in ("저장할 문장", "공유할 문장", "댓글 질문")):
            issues.append("전체: '장치'(저장할 문장·공유할 문장·댓글 질문) 표시 없음")
        if n > 13:
            issues.append(f"전체: {n}장 → 시리즈 2편으로 나누는 안 검토")
        last = secs[-1]
        acts = [w for w in ("저장", "댓글", "팔로우", "링크", "공유", "DM") if w in last.split("소재", 1)[0]]
        if not acts:
            issues.append(f"{secs[-1][3:5]}장: 마지막 장에 행동(저장·댓글·링크 등) 없음")
        elif len(acts) > 1:
            issues.append(f"{secs[-1][3:5]}장: 행동이 {len(acts)}개({', '.join(acts)}) → 하나만")
    # 시리즈형 스타일(S-005·S-006처럼 같은 틀을 반복하는 게 정체인 스타일)은 머리말 `- 반복 틀: 본문`으로 3연속 점검에서 뺀다(2026-09-30)
    rep = re.search(r"-\s*반복 틀:\s*(.+)", head)
    repeat_ok = set(re.split(r"[\s,·/]+", rep.group(1).strip())) if rep else set()
    for i in range(len(layouts) - 2):
        if layouts[i] in repeat_ok:
            continue
        if layouts[i] == layouts[i + 1] == layouts[i + 2] and layouts[i] != "?":
            issues.append(f"{secs[i][3:5]}~{secs[i + 2][3:5]}장: '{layouts[i]}' 레이아웃 3장 연속 → 리듬이 단조로움")
    for f, nos in media.items():
        if len(nos) > 1:
            issues.append(f"소재 반복: {f} → {', '.join(nos)}장 (자르는 부분을 달리했는지 확인)")
    print(f"기획 점검 · {n}장 · 문제 {len(issues)}건")
    for i in issues:
        print("  ·", i)
    print("다음: 고치고 다시 plan-qa → 0건이면 눈 점검 7개(멈춤·한 장 한 메시지·흐름·글·저장/공유/댓글·말투/광고·계정다움) → 통과 후 사용자에게 공개")


def cmd_sheet(a):
    """2_소재/_소재모음.jpg: 기획.md의 장 순서대로, 영상(빨강·재생 표시)·사진(파랑)·AI 그림(회색) 구분 표시."""
    proj = find_project(a.p)
    settings(proj)
    from PIL import Image, ImageDraw
    plan = open(os.path.join(proj, "기획.md"), encoding="utf-8").read()
    secs = re.split(r"\n(?=## \d{2} · )", plan)
    cards = []
    for s in secs:
        m = re.match(r"## (\d{2}) · (.+)", s)
        if not m:
            continue
        nn, title = m.group(1), m.group(2).split("(")[0].strip()
        body = s.split("소재", 1)[-1]
        files = glob.glob(os.path.join(proj, "2_소재", f"{nn}.*"))
        f = files[0] if files else None
        if f and f.endswith(".mp4"):
            kind = "영상"
        elif "AI 그림" in body:
            kind = "AI 그림"
        elif "캡처" in body:
            kind = "사진+캡처" if "사진" in body.split("레이아웃")[0] and "콜라주" not in body else "캡처"
        else:
            kind = "사진" if f else "글자만"
        cards.append((nn, kind, title, f))
    col = {"영상": (214, 64, 47), "AI 그림": (120, 120, 120), "글자만": (120, 120, 120)}
    fb, fs = cn.font_for("Bold", 34), cn.font_for("Bold", 22)
    w, h, bar, per = 300, 400, 80, 6
    rows = (len(cards) + per - 1) // per
    sheet = Image.new("RGB", (per * (w + 10) + 10, rows * (h + bar + 20) + 10), "white")
    for i, (nn, kind, title, f) in enumerate(cards):
        c = col.get(kind, (40, 90, 170))
        if f and f.endswith(".mp4"):
            dur, _, _ = cn.video_info(f)
            tmp = os.path.join(proj, "2_소재", f".{nn}_thumb.jpg")
            cn.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", f, "-frames:v", "1", tmp])
            im = Image.open(tmp).convert("RGB").resize((w, h))
            os.remove(tmp)
            title = f"{dur:.1f}초 · {title}"
        elif f:
            im = cn.open_image(f).convert("RGB").resize((w, h))
        else:
            im = Image.new("RGB", (w, h), (235, 232, 225))
            ImageDraw.Draw(im).text((w // 2, h // 2), f"{kind}\n(아직 없음)", fill=(130, 130, 130), font=fb, anchor="mm", align="center")
        d = ImageDraw.Draw(im)
        if kind == "영상":
            d.polygon([(w // 2 - 35, h // 2 - 45), (w // 2 - 35, h // 2 + 45), (w // 2 + 45, h // 2)], fill=(255, 255, 255))
            d.rectangle([0, 0, w - 1, h - 1], outline=c, width=10)
        d.rectangle([0, 0, 70, 50], fill=(0, 0, 0))
        d.text((12, 6), nn, fill=(255, 255, 0), font=fb)
        x, y = 10 + (i % per) * (w + 10), 10 + (i // per) * (h + bar + 20)
        sheet.paste(im, (x, y))
        dd = ImageDraw.Draw(sheet)
        dd.rectangle([x, y + h, x + w, y + h + bar], fill=c)
        dd.text((x + 12, y + h + 6), kind, fill="white", font=fb)
        dd.text((x + 12, y + h + 48), title[:18], fill="white", font=fs)
    out = os.path.join(proj, "2_소재", "_소재모음.jpg")
    sheet.save(out, quality=90)
    print(out)


def cmd_gen(a):
    proj = find_project(a.p)
    ratio = settings(proj)["ratio"]
    nn = f"{int(a.args[0]):02d}"
    design = ""
    dm = os.path.join(proj, "디자인.md")
    if os.path.exists(dm):
        m = re.search(r"## design_prompt\s*\n(.+?)(\n##|\Z)", open(dm, encoding="utf-8").read(), re.S)
        design = m.group(1).strip() if m else ""
    prompt = (f"Illustration for an Instagram carousel card, portrait {ratio}.\n"
              f"Look & feel: {design}\nScene: {a.args[1]}\n"
              "Leave calm empty space where text boxes will be placed later. "
              "No text, letters, numbers, logos or watermarks anywhere.")
    out = os.path.join(proj, "2_소재", f"{nn}.png")
    cn.call_image(cn.client(), cn.load_config(), prompt, [], out)
    log(proj, f"gen {nn}")


# ─────────────── 리서치 캡처 ───────────────

def cmd_capture(a):
    proj = find_project(a.p)
    url, name = a.args[0], re.sub(r'[\\/:*?"<>|]', "", a.args[1])
    out = os.path.join(proj, "리서치", "캡처", f"{name}.png")
    shot = (f"await pg.locator({json.dumps(a.selector)}).first().screenshot({{type:'png'}})" if a.selector
            else f"await pg.screenshot({{type:'png', fullPage:{'true' if a.full else 'false'}}})")
    js = f"""
const pg = await openTab({json.dumps(url)});
try {{ await pg.setViewportSize({{width: 1080, height: 1350}}); }} catch (e) {{}}
await sleep(2500);
const buf = {shot};
const s = Buffer.from(buf).toString('base64');
for (let i = 0; i < s.length; i += 4000) console.log('C' + String(i / 4000).padStart(5, '0') + ':' + s.slice(i, i + 4000));
await closeTab(pg);
"""
    if not has_aside():   # 윈도우: 화면 없는 크롬·엣지로 찍는다(로그인 상태는 없음 — 로그인이 필요한 화면은 Claude 브라우저 도구로)
        b = _browser_bin()
        if not b:
            die("캡처할 브라우저(크롬·엣지)를 찾지 못했습니다.")
        if a.selector:
            print("(이 컴퓨터에서는 부분 캡처(--selector)를 못 해서 화면 전체를 찍습니다)")
        h = 6000 if a.full else 1350
        subprocess.run([b, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size=1080,{h}",
                        "--virtual-time-budget=4000", f"--screenshot={out}", url], capture_output=True, timeout=120)
        if not os.path.exists(out):
            die("캡처 실패: 브라우저가 그림을 만들지 못했습니다.")
    else:
        env = dict(os.environ, PATH="/opt/homebrew/bin:" + os.path.expanduser("~/.local/bin") + ":" + os.environ.get("PATH", ""))
        res = subprocess.run(["aside", "repl", js], capture_output=True, text=True, env=env, timeout=300)
        txt = re.sub(r"\x1b\[[0-9;]*m", "", res.stdout + res.stderr)
        chunks = sorted(re.findall(r"^C(\d{5}):(\S*)$", txt, re.M))
        if not chunks:
            die("캡처 실패: " + txt.strip()[-400:])
        with open(out, "wb") as f:
            f.write(base64.b64decode("".join(c for _, c in chunks)))
    with open(os.path.join(proj, "리서치", "출처.md"), "a", encoding="utf-8") as f:
        f.write(f"- {name}.png ← {url} ({dt.date.today()})\n")
    print(out)
    log(proj, f"capture {name}")


# ─────────────── 캔바 ───────────────

def cmd_upload(a):
    # 캔바 업로드 주소는 파이썬 urllib 접속을 403으로 막는다(2026-09-27 실측). curl은 통과한다.
    path, url = a.args[0], a.args[1]
    if not os.path.isabs(path) and not os.path.exists(path):   # 2026-10-05: 프로젝트 기준 상대경로(2_소재/01.jpg)를 못 찾아 주소 한 번을 날린 적 있음
        path = os.path.join(find_project(a.p), path)
    if not os.path.exists(path):
        die(f"파일이 없습니다: {path} (주소는 아직 안 썼으니 그대로 다시 쓰면 됩니다)")
    res = subprocess.run(["curl", "-s", "-w", "\n%{http_code}", "-X", "POST",
                          "-H", "Content-Type: application/octet-stream", "--data-binary", f"@{path}", url],
                         capture_output=True, text=True, timeout=600)
    body, _, code = res.stdout.rpartition("\n")
    if code not in ("200", "201") or "mediaId" not in body:  # 성공 응답이 201로 올 때도 있다(2026-09-27 실측)
        die(f"업로드 실패(응답 {code}): {body[:300]} — 주소는 한 번만 쓸 수 있으니 create-upload-url을 다시 받으세요.")
    print(body)


def cmd_video_upload(a):
    """영상은 캔바 연동 업로드가 거절한다(MP4·MOV·WebM 모두). 어사이드 브라우저로 캔바 편집 화면의
    '업로드 항목'에 직접 올리고, 올린 영상을 지금 보이는 페이지에 한 번씩 끼워 둔다.
    그 뒤 Claude가 read-design으로 videoId를 읽어 원하는 장에 update_fill 하고 끼워 둔 요소는 지운다.
    어사이드는 자기 작업 폴더 밖 파일을 못 올리므로, 잠깐 로컬 서버로 내보내 작업 폴더에 받아서 올린다."""
    import http.server
    import socketserver
    import threading
    proj = find_project(a.p)
    # 상대 경로는 prep처럼 프로젝트 폴더 기준으로 읽는다(2026-09-27: 다른 폴더에서 실행하면 못 찾던 버그)
    edit_url, files = a.args[0], [f if os.path.isabs(f) else os.path.join(proj, f) for f in a.args[1:]]
    if files and not has_aside():   # 윈도우: 사람이 끌어다 놓는다
        print("이 컴퓨터에서는 영상을 캔바에 자동으로 못 올립니다. 아래 순서로 부탁해 주세요:")
        print(f"  1. 캔바 편집 화면을 엽니다: {edit_url}")
        print("  2. 왼쪽 '업로드' → 열린 폴더의 영상들을 끌어다 놓습니다")
        print("  3. 다 올라가면 Claude에게 '올렸어'라고 말합니다 (그다음 장마다 끼우는 건 Claude가 합니다)")
        for f in files:
            print(f"     - {f}")
        cn.open_path(os.path.dirname(files[0]))
        sys.exit(3)
    if not files:
        die("올릴 영상 파일을 적어 주세요.")
    for f in files:
        if not os.path.exists(f):
            die(f"파일이 없습니다: {f}")
    # 캔바 업로드 목록에서 헷갈리지 않게 겹치지 않는 이름으로 복사해서 올린다: <프로젝트>_<원래이름>_<시각>.mp4
    import shutil
    import tempfile
    root = tempfile.mkdtemp()
    try:
        proj_tag = re.sub(r"[^\w가-힣]", "", os.path.basename(find_project(a.p)))[-16:]
    except SystemExit:
        proj_tag = "카드뉴스"
    stamp = dt.datetime.now().strftime("%H%M%S")
    mapping = []
    for f in files:
        base = os.path.splitext(os.path.basename(f))[0]
        name = f"{proj_tag}_{base}_{stamp}.mp4"
        shutil.copy(f, os.path.join(root, name))
        mapping.append((os.path.basename(f), name))

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *x, **k):
            super().__init__(*x, directory=root, **k)

        def log_message(self, *x):
            pass

    srv = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    names = [n for _, n in mapping]
    js = f"""
const names = {json.dumps(names, ensure_ascii=False)};
for (const n of names) {{
  const r = await fetch('http://127.0.0.1:{port}/' + encodeURIComponent(n));
  await fs.writeFile(n, Buffer.from(await r.arrayBuffer()));
}}
const ep = await openTab({json.dumps(edit_url)}); await sleep(12000);
const refOf = (tree, re) => (tree.match(re) || [])[1];
// 2026-11-02: 탭 이름이 계정·언어마다 다를 수 있어 여러 이름을 받는다. 못 찾으면 보이는 탭 이름을 오류에 싣는다
// (전에는 빈 ref 로 눌러 "Locator selector must be a non-empty string"만 남아 원인을 몰랐다)
const TAB_UP = /tab "(?:업로드 항목|업로드|Uploads)" \\[ref=(\\w+)\\]/;
const TAB_UP_ON = /tab "(?:업로드 항목|업로드|Uploads)" \\[ref=\\w+\\][^\\n]*\\[selected\\]/;
const TAB_VID = /tab "(?:동영상|비디오|Videos?)" \\[ref=(\\w+)\\]/;
let s = await snapshot(ep, {{interactive: true}});
const need = (ref, what) => {{ if (!ref) throw new Error('NOTFOUND ' + what + ' — 화면에 보이는 탭: ' + ((s.tree.match(/tab "[^"]+"/g) || []).join(', ') || '없음')); return ref; }};
// 2026-10-05: 새 디자인은 12초 안에 왼쪽 탭이 안 뜰 때가 있어 ref가 비어 실패했다 → 뜰 때까지 기다린다
for (let i = 0; i < 20 && !refOf(s.tree, TAB_UP); i++) {{ await sleep(2000); s = await snapshot(ep, {{interactive: true}}); }}
// 2026-10-05: 업로드 패널이 이미 열려 있으면([selected]) 누르는 순간 닫혀서 '동영상' 탭을 못 찾았다 → 닫혀 있을 때만 누른다
if (!TAB_UP_ON.test(s.tree)) await ep.locator(need(refOf(s.tree, TAB_UP), '업로드 탭')).click();
for (let i = 0; i < 15 && (await ep.locator('input[type=file]').count()) === 0; i++) await sleep(1000);  // 2026-10-04: 2.5초로는 파일 칸이 아직 없었다
// 2026-10-05: 패널이 다 그려지기 전에 파일을 넣으면 '동영상' 탭이 끝내 안 떴다 → 탭이 뜬 뒤에 넣는다
s = await snapshot(ep, {{interactive: true}});
for (let i = 0; i < 20 && !refOf(s.tree, TAB_VID); i++) {{ await sleep(1500); s = await snapshot(ep, {{interactive: true}}); }}
let vref = refOf(s.tree, TAB_VID);
// 2026-11-02: 올린 파일이 하나도 없는 계정은 업로드 패널에 '동영상' 탭 자체가 없다 → 그때는 파일부터 넣고 탭이 생기길 기다린다
if ((await ep.locator('input[type=file]').count()) === 0) need(null, '파일 넣는 칸(input[type=file])');
await ep.locator('input[type=file]').first().setInputFiles(names);
await sleep(3000);
for (let i = 0; i < 20 && !vref; i++) {{ s = await snapshot(ep, {{interactive: true}}); vref = refOf(s.tree, TAB_VID); if (!vref) await sleep(1500); }}
if (vref) await ep.locator(vref).click();   // 탭이 끝내 없으면 누르지 않고 올린 영상 단추를 바로 찾는다
let ok = false;
for (let i = 0; i < 60 && !ok; i++) {{
  await sleep(4000);
  s = await snapshot(ep, {{interactive: true}});
  ok = names.every(n => s.tree.includes('button "' + n + '"'));
}}
if (!ok) {{ console.log('RESULT=timeout'); }} else {{
  for (const n of names) {{
    s = await snapshot(ep, {{interactive: true}});
    const esc = n.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&');
    await ep.locator(need(refOf(s.tree, new RegExp('button "' + esc + '" \\\\[ref=(\\\\w+)\\\\]')), '올린 영상 ' + n)).click();
    await sleep(3000);
  }}
  await sleep(4000);
  console.log('RESULT=ok');
}}
"""
    env = dict(os.environ, PATH="/opt/homebrew/bin:" + os.path.expanduser("~/.local/bin") + ":" + os.environ.get("PATH", ""))
    try:
        res = subprocess.run(["aside", "repl", js], capture_output=True, text=True, env=env, timeout=600)
    finally:
        srv.shutdown()
        shutil.rmtree(root, ignore_errors=True)
    txt = re.sub(r"\x1b\[[0-9;]*m", "", res.stdout + res.stderr)
    if "RESULT=ok" not in txt:
        if "/login" in txt:
            die("어사이드 브라우저의 캔바 로그인이 풀렸습니다. 로그인 화면을 열어 드리고 다시 하세요.")
        # 스택 줄(at …)을 빼고 앞쪽 원인 줄을 보여 준다(뒤 500자만 자르면 경로 조각만 남았다, 2026-10-03)
        lines = [l for l in txt.splitlines() if l.strip() and not l.strip().startswith("at ")]
        die("영상 올리기 실패: " + "\n".join(lines[:12])[:1200])
    print("올리고 1페이지에 이 순서로 끼워 둠:")
    for i, (orig, name) in enumerate(mapping, 1):
        print(f"  {i}. {orig} → 캔바 이름 {name}")
    print("다음: read-design으로 1페이지 video 요소의 videoId를 읽고(끼운 순서대로 붙음, get-assets로 이름 확인) "
          "목표 장에 update_fill, 끼워 둔 요소는 delete_element")


def cmd_fetch(a):
    """URL만 주면 01부터 차례로, `07=URL`처럼 주면 그 장 번호로 저장한다.
    전 장 png를 받은 뒤 영상 장만 `07=mp4주소`로 받으면 07.png가 07.mp4로 바뀐다."""
    proj = find_project(a.p)
    settings(proj)
    outdir = os.path.join(proj, "5_최종")
    jobs, i = [], 1
    for arg in a.args:
        m = re.match(r"^(\d{1,2})=(.+)$", arg)
        start, src = (int(m.group(1)), m.group(2)) if m else (None, arg)
        # 캔바 export-design 결과를 파일로 저장해 넘기면 주소를 알아서 뽑는다(2026-09-28: 긴 주소 붙여넣기 실수 방지)
        urls = re.findall(r"https://export-download[^\s\"\\]+", open(src, encoding="utf-8").read()) \
            if os.path.exists(src) else [src]
        for k, u in enumerate(urls):
            no = (start + k) if start else i
            jobs.append((no, u))
            i = no + 1
    for no, url in jobs:
        ext = os.path.splitext(url.split("?")[0])[1].lower() or ".png"
        out = os.path.join(outdir, f"{no:02d}{ext}")
        for old in glob.glob(os.path.join(outdir, f"{no:02d}.*")):
            os.remove(old)
        cn.run(["curl", "-s", "-f", "-o", out, url])
        if ext == ".mp4":  # 캔바 mp4는 1286x1608처럼 크게 나온다. 비율을 지키며 카드 크기로 맞춘다
            tmp = out + ".tmp.mp4"
            cn.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-vf", cn.cover_filter(0.5),
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", tmp])
            os.replace(tmp, out)
        print(out)
    log(proj, f"fetch {len(jobs)}개")


def cmd_preview(a):
    """캔바 썸네일을 한 장으로(2026-09-28). read-design(thumbnails) 결과 파일이나 썸네일 주소들을 받아
    2_소재/_미리보기.jpg를 만들고 연다. 2_소재/NN.mp4가 있는 장은 빨간 '영상' 표시."""
    proj = find_project(a.p)
    settings(proj)
    from PIL import Image, ImageDraw
    pairs = []
    for arg in a.args:
        if os.path.exists(arg):
            txt = open(arg, encoding="utf-8").read()
            try:
                d = _load_design(arg)
                pairs += [(t["page"], t["url"]) for t in d.get("thumbnails", [])]
            except Exception:
                pairs += list(enumerate(re.findall(r"https://[^\s\"\\]+", txt), 1))
        else:
            pairs.append((len(pairs) + 1, arg))
    pairs.sort()
    tmpdir = os.path.join(proj, "2_소재", ".thumbs")
    os.makedirs(tmpdir, exist_ok=True)
    fnt = cn.font_for("Bold", 30)
    w, h, per = 360, 480, 6
    rows = (len(pairs) + per - 1) // per
    sheet = Image.new("RGB", (per * 370 + 10, rows * (h + 60) + 10), "white")
    for i, (pno, url) in enumerate(pairs):
        f = os.path.join(tmpdir, f"{pno:02d}.png")
        cn.run(["curl", "-s", "-f", "-o", f, url])
        im = Image.open(f).convert("RGB").resize((w, h))
        x, y = 10 + (i % per) * 370, 10 + (i // per) * (h + 60)
        sheet.paste(im, (x, y))
        vid = os.path.exists(os.path.join(proj, "2_소재", f"{pno:02d}.mp4"))
        d = ImageDraw.Draw(sheet)
        if vid:
            d.rectangle([x, y, x + w - 1, y + h - 1], outline=(214, 64, 47), width=6)
        d.text((x + 6, y + h + 12), f"{pno:02d}" + (" 영상" if vid else ""), font=fnt,
               fill=(214, 64, 47) if vid else (30, 30, 30))
    out = os.path.join(proj, "2_소재", "_미리보기.jpg")
    sheet.save(out, quality=90)
    cn.open_path(out)
    print(out)


BROWSER_GRAB = ("브라우저 길로 받으세요(몇 초, 2026-11-02부터 사진 게시물은 이 길이 먼저): Claude in Chrome으로 게시물 주소를 열고 "
                "scripts/insta_grab.js 내용을 javascript_exec로 그대로 실행 → 다운로드 폴더에 insta_<게시물코드>.zip이 생기면 "
                "같은 grab 명령을 다시 돌립니다(zip을 풀어 넣음). 브라우저 도구가 안 되면 같은 명령에 --slow(맥 어사이드 5~10분·윈도우 yt-dlp), "
                "그래도 안 되면 사용자에게 게시물을 받아 폴더째 달라고 하세요(SKILL.md 1단계 '게시물 받기' ④ — 순서는 묻지 않고 정한다).")


def _grab_ytdlp(url, src, env):
    """릴스(영상 한 개)는 yt-dlp가 로그인 없이 몇 초에 받는다(확인). 받으면 True.
    캐러셀은 사진 장을 못 받아(No video formats found) 장 번호가 어긋나므로 쓰지 않는다 — 받은 게 모자라면 지우고 False."""
    exe = shutil.which("yt-dlp", path=env.get("PATH"))
    cmd = ([exe] if exe else [sys.executable, "-m", "yt_dlp"]) + [
        "--no-warnings", "-o", os.path.join(src, "insta_%(autonumber)02d.%(ext)s"), "--write-description", url]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    total = max([int(n) for n in re.findall(r"Downloading item \d+ of (\d+)", r.stdout + r.stderr)] or [0])
    media = [f for f in glob.glob(os.path.join(src, "insta_*")) if f.lower().endswith(PHOTO + VIDEO)]
    if r.returncode or not media or len(media) < total:
        for f in glob.glob(os.path.join(src, "insta_*")):
            os.remove(f)
        return False
    return True


def _grab_zip(url, dest):
    """브라우저 받기(scripts/insta_grab.js)가 다운로드 폴더에 둔 insta_<게시물코드>.zip을 풀어 dest에 넣는다(2026-10-28).
    zip 안 _caption.txt(계정·게시일·캡션·댓글)는 _원본.md로 옮긴다. 푼 zip은 지운다."""
    m = re.search(r"/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)", url)
    zips = sorted(glob.glob(os.path.join(os.path.expanduser("~/Downloads"), f"insta_{m.group(1)}*.zip")),
                  key=os.path.getmtime) if m else []
    if not zips:
        return []
    import zipfile
    for old in glob.glob(os.path.join(dest, "insta_*")):
        os.remove(old)
    with zipfile.ZipFile(zips[-1]) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"insta_\d{2}\.(jpg|mp4)|_caption\.txt", n)]
        for n in names:
            z.extract(n, dest)
    cap = os.path.join(dest, "_caption.txt")
    if os.path.exists(cap):
        with open(os.path.join(dest, "_원본.md"), "w", encoding="utf-8") as f:
            f.write("# 원본 게시물\n\n" + open(cap, encoding="utf-8").read()
                    + "\n\n## 장마다 화면 글자\n(Claude가 받은 그림을 보고 적는다)\n")
        os.remove(cap)
    for z in zips:
        os.remove(z)
    return [n for n in names if n.startswith("insta_")]


def _grab_sheet(dest):
    """프로젝트 없이 받았을 때(--to) 장 순서대로 한 장에 붙인 _모음.jpg."""
    from PIL import Image, ImageDraw
    files = sorted(f for f in glob.glob(os.path.join(dest, "insta_*")) if f.lower().endswith(PHOTO + VIDEO))
    w, h, per = 360, 450, 5
    sheet = Image.new("RGB", (per * (w + 10) + 10, ((len(files) + per - 1) // per) * (h + 10) + 10), "white")
    d, fnt = ImageDraw.Draw(sheet), cn.font_for("Bold", 28)
    for i, f in enumerate(files):
        im = (cn.first_frame(f) if f.lower().endswith(VIDEO) else cn.open_image(f)).convert("RGB")
        im.thumbnail((w, h))
        x, y = 10 + (i % per) * (w + 10), 10 + (i // per) * (h + 10)
        sheet.paste(im, (x, y))
        vid = f.lower().endswith(VIDEO)
        d.rectangle([x, y, x + (110 if vid else 52), y + 38], fill=(214, 64, 47) if vid else (0, 0, 0))
        d.text((x + 6, y + 3), f"{i + 1:02d}" + (" 영상" if vid else ""), font=fnt, fill=(255, 255, 255))
    out = os.path.join(dest, "_모음.jpg")
    sheet.save(out, quality=88)
    cn.open_path(out)
    return out


def cmd_grab(a):
    """인스타 게시물을 재료로(2026-09-28): 캐러셀 이미지·영상을 재료/insta_NN.*로, 캡션·화면 글자를 재료/_원본.md로 받고
    inventory까지 돌린다. 영상은 장면 첫 컷도 뽑는다(frames). 남의 게시물은 재구성 연습·레퍼런스 용도로만.
    받는 길(2026-10-28): ① 다운로드 폴더에 브라우저로 받은 insta_<코드>.zip이 있으면 그걸 푼다
    ② 없으면 맥은 어사이드, 윈도우는 yt-dlp ③ 둘 다 못 받거나 장이 모자라면 BROWSER_GRAB 안내로 멈춘다.
    --to <폴더>: 프로젝트 없이(레퍼런스가 주제보다 먼저 왔을 때, 레퍼런스 저장 모드) 그 폴더에 받고 _모음.jpg만 만든다."""
    url = a.args[0]
    proj = None if a.to else find_project(a.p)
    src = os.path.abspath(a.to) if a.to else os.path.join(proj, "재료")
    os.makedirs(src, exist_ok=True)
    env = dict(os.environ, PATH="/opt/homebrew/bin:" + os.path.expanduser("~/.local/bin") + ":" + os.environ.get("PATH", ""))
    task = (f"{url} 게시물을 열어서 ① 캐러셀의 모든 이미지와 영상을 원본 최대 해상도로 이 폴더에 저장해줘: {src}/ "
            f"파일명은 캐러셀 순서대로 insta_01.jpg, insta_02.mp4 처럼. "
            f"② {src}/_원본.md 파일에 계정, 게시일, 캡션 전문, 장마다 화면에 보이는 글자를 순서대로 적고, "
            f"질문 형태의 상위 댓글 10개도 적어줘. 다 끝나면 저장한 파일 목록을 알려줘.")
    if _grab_zip(url, src):
        print("브라우저로 받은 묶음을 풀었습니다. 장마다 화면 글자는 받은 그림을 보고 _원본.md에 적어 주세요(Claude 몫).")
    elif re.search(r"/(?:reel|reels|tv)/", url) and _grab_ytdlp(url, src, env):
        print("릴스를 받았습니다(yt-dlp, 로그인 없이). 캡션·화면 글자는 받은 영상을 보고 _원본.md에 적어 주세요(Claude 몫).")
    elif not getattr(a, "slow", False):   # 사진 게시물: 느린 길(어사이드 5~10분)로 새지 않게 크롬 길부터
        die("사진 게시물은 크롬 길이 먼저입니다. " + BROWSER_GRAB)
    elif not has_aside():   # 윈도우: yt-dlp는 영상 장만 받는다. 사진 장이 있으면 브라우저 길로
        print("게시물 사진·영상을 받는 중입니다…")
        r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-warnings", "-o", os.path.join(src, "insta_%(autonumber)02d.%(ext)s"),
                            "--write-description", url], capture_output=True, text=True)
        total = max([int(n) for n in re.findall(r"Downloading item \d+ of (\d+)", r.stdout + r.stderr)] or [0])
        media = [f for f in glob.glob(os.path.join(src, "insta_*")) if f.lower().endswith(PHOTO + VIDEO)]
        if not media or len(media) < total:   # 일부만 받으면 장 번호가 어긋나므로 지우고 브라우저 길로
            for f in glob.glob(os.path.join(src, "insta_*")):
                os.remove(f)
            die(f"이 도구로는 {len(media)}/{total or '?'}장만 받혔습니다(yt-dlp는 사진 장을 못 받음). "
                + BROWSER_GRAB + "\n" + r.stderr[-300:])
        print("캡션·화면 글자는 받은 그림을 보고 _원본.md에 직접 적어 주세요(Claude 몫).")
    else:
        print("어사이드가 게시물을 받는 중입니다(5~10분)…")
        for attempt in (1, 2):   # 빈손이면 한 번 더 — 어사이드 연결이 잠깐 끊기면 몇 초 만에 빈손으로 끝난다(2026-11-02 "Replay buffer…")
            res = subprocess.run(["aside", task], capture_output=True, text=True, env=env)
            print(re.sub(r"\x1b\[[0-9;]*m", "", res.stdout)[-800:])
            if any(f.lower().endswith(PHOTO + VIDEO) for f in glob.glob(os.path.join(src, "insta_*"))):
                break
            print("어사이드 메시지:", re.sub(r"\x1b\[[0-9;]*m", "", res.stderr)[-800:], f"(종료 코드 {res.returncode})")
            if attempt == 1:
                print("빈손이라 한 번 더 시도합니다…")
    got = sorted(f for f in glob.glob(os.path.join(src, "insta_*")) if f.lower().endswith(PHOTO + VIDEO))
    if not got:
        die("받은 파일이 없습니다(비공개 게시물이거나 로그인이 필요할 수 있음). " + BROWSER_GRAB)
    print(f"{len(got)}장 받음: " + ", ".join(os.path.basename(g) for g in got))
    if proj is None:
        print(_grab_sheet(src))
        return
    cmd_inventory(a)
    for v in [g for g in got if g.lower().endswith(VIDEO)]:
        if _has_subs(v):
            a.args = [v]
            cmd_frames(a)
    log(proj, f"grab {url} → {len(got)}개")


# ─────────────── 라이브러리 (2026-09-28) ───────────────

LIB_KINDS = {"스타일": "S", "흐름": "F", "표지": "H"}


def _lib_dir():
    cfg = cn.load_config()
    d = cfg.get("library_dir")
    if not d or not os.path.isdir(d):
        die("라이브러리 폴더가 없습니다. ~/.config/cardnews/config.json 의 library_dir 를 확인하세요.")
    return d


def _lib_cards(kind):
    """종류 폴더의 카드 목록: (id, 이름, md경로, jpg경로, 머리말 dict)."""
    out = []
    for md in sorted(glob.glob(os.path.join(_lib_dir(), kind, "*.md"))):
        if os.path.basename(md).startswith("_"):
            continue
        txt = open(md, encoding="utf-8").read()
        head = {}
        m = re.match(r"---\n(.*?)\n---", txt, re.S)
        if m:
            for line in m.group(1).splitlines():
                k, _, v = line.partition(":")
                head[k.strip()] = v.strip()
        stem = os.path.splitext(md)[0]
        jpg = next((stem + e for e in (".템플릿_01.jpg", ".비교.jpg", ".흐름도.jpg") if os.path.exists(stem + e)), None)
        cid = head.get("id") or os.path.basename(stem).split("_")[0]
        name = head.get("이름") or os.path.basename(stem).partition("_")[2]
        out.append((cid, name, md, jpg, head))
    return out


def cmd_lib_new(a):
    """카드 뼈대 만들기: `SIL lib-new <스타일|흐름|표지> "<이름>" --preview <그림>` → 번호를 이어 붙여 md+jpg 생성.
    md 본문은 Claude가 이어서 채운다(원리·쓸 때·주의). 레퍼런스 저장 모드와 세트 끝 템플릿 저장 둘 다 이걸 쓴다."""
    kind, name = a.args[0], a.args[1]
    if kind not in LIB_KINDS:
        die("종류는 스타일·흐름·표지 중 하나")
    d = os.path.join(_lib_dir(), kind)
    nums = [int(c[0].split("-")[1]) for c in _lib_cards(kind) if re.match(r"[SFH]-\d+", c[0])]
    cid = f"{LIB_KINDS[kind]}-{(max(nums) + 1) if nums else 1:03d}"
    safe = re.sub(r'[\\/:*?"<>|]', "", name).strip().replace(" ", "")[:20]
    stem = os.path.join(d, f"{cid}_{safe}")
    if a.preview:
        im = cn.open_image(a.preview).convert("RGB")
        im.thumbnail((1200, 1200))
        im.save(stem + ".템플릿_01.jpg", quality=88)
    who = cn.load_config().get("user_name", "")
    body = {
        "스타일": "## 한 줄\n\n## 원리\n- 색:\n- 글상자:\n- 글꼴·크기:\n- 여백:\n- 사진 처리:\n- 강조:\n\n## 레이아웃 목록 (layout.json)\n| 페이지 | 쓰는 곳 |\n|---|---|\n\n## 어디에 맞나\n\n## 주의\n",
        "표지": "## 원본\n- 원문 제목:\n- 소재:\n\n## 레이아웃 (layout.json)\n\n## 후킹 포인트\n- 멈추게 하는 것:\n- 감정:\n- 넘기게 되는 이유:\n\n## 틀\n`\"<빈칸>\" → \"<빈칸>\"`\n\n## 어디에 맞나\n\n## 주의\n",
        "흐름": "## 원본\n- 원본 주제:\n- 원본 흐름:\n\n## 흐름 템플릿 (flow.json)\n| 장 | 역할 | 메모 | 소재 |\n|---|---|---|---|\n\n## 왜 좋은가\n\n## 어떤 주제에 맞나\n\n## 주의\n",
    }[kind]
    extra = {"스타일": "캔바템플릿: \n", "표지": "감정: \n소재: \n", "흐름": "유형: \n"}[kind]
    with open(stem + ".md", "w", encoding="utf-8") as f:
        f.write(f"---\nid: {cid}\n종류: {kind}\n이름: {name}\n만든날: {dt.date.today()}\n만든이: {who}\n출처: \n{extra}"
                f"쓴프로젝트: \n성과: \n---\n\n{body}")
    spec = stem + (".flow.json" if kind == "흐름" else ".layout.json")
    if not os.path.exists(spec):
        with open(spec, "w", encoding="utf-8") as f:
            f.write('{"name": "%s", "type": "", "pages": []}' % f"{cid} {name}" if kind == "흐름"
                    else '{"size": [1080, 1440], "colors": {"기본": "#F2F0C0", "강조": "#D1E1FB"}, "font": "", "pages": []}')
    print(stem + ".md")
    print(spec + "  ← 채운 뒤 SIL lib-render " + os.path.basename(stem) + ".md")


def _rgb(c, colors=None, default=(31, 31, 31)):
    """색 이름(colors 표) 또는 #hex → RGB."""
    if isinstance(c, (tuple, list)):
        return tuple(c)
    if not c:
        return default
    if colors and c in colors:
        return _rgb(colors[c])
    if isinstance(c, str) and c.startswith("#") and len(c) == 7:
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return default


def _photo_placeholder(w, h, tone="mid", seed=0):
    """사진·영상 자리를 회색 빗금 대신 사진처럼 보이는 자리표시로: 세로 그러데이션 + 흐린 덩어리 + 입자.
    피드백 — 미리보기가 와이어프레임이면 스타일이 안 보인다. 실제 시안처럼 그린다."""
    import random
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(seed)
    tones = {"light": ((241, 238, 232), (217, 212, 204)), "mid": ((142, 138, 133), (74, 71, 68)), "dark": ((74, 71, 68), (30, 28, 27))}
    a, b = tones.get(tone, tones["mid"])
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        t = y / max(1, h - 1)
        col = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
        for x in range(w):
            px[x, y] = col
    blobs = Image.new("RGB", (w, h), (0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    for _ in range(4):
        cx, cy = rnd.randint(0, w), rnd.randint(int(h * 0.2), h)
        r = rnd.randint(int(w * 0.25), int(w * 0.6))
        bd.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(rnd.randint(20, 48),) * 3)
    blobs = blobs.filter(ImageFilter.GaussianBlur(w // 8))
    im = Image.blend(im, Image.eval(blobs, lambda v: min(255, v * 3)).convert("RGB"), 0.0)  # 자리만 잡음
    from PIL import ImageChops
    im = ImageChops.add(im, blobs)
    noise = Image.effect_noise((w, h), 18).convert("RGB")
    im = Image.blend(im, noise, 0.08)
    return im


def _dashed_rect(d, box, color, width=3, dash=14, radius=0):
    """점선 사각형 — '대략 이 자리'(자유 배치)를 뜻한다. 실선은 고정 자리."""
    x0, y0, x1, y1 = box
    def seg(a, b, vertical=False):
        pos = a
        while pos < b:
            e = min(pos + dash, b)
            if vertical:
                d.line([(x0 if a is y0 else x1, pos), (x0 if a is y0 else x1, e)], fill=color, width=width)
            pos = e + dash
    # 위·아래
    for yy in (y0, y1):
        pos = x0
        while pos < x1:
            d.line([(pos, yy), (min(pos + dash, x1), yy)], fill=color, width=width)
            pos += dash * 2
    for xx in (x0, x1):
        pos = y0
        while pos < y1:
            d.line([(xx, pos), (xx, min(pos + dash, y1))], fill=color, width=width)
            pos += dash * 2


def _pill(im, center, text, size):
    """반투명 알약 라벨 — 사진·캡처 자리에 '무엇이 들어가는 자리'인지 적는다."""
    from PIL import Image, ImageDraw
    fnt = cn.font_for("Bold", max(9, int(size)))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    tw = d.textlength(text, font=fnt)
    x, y = center
    pad = size * 0.9
    d.rounded_rectangle([x - tw / 2 - pad, y - size * 0.9, x + tw / 2 + pad, y + size * 0.9], radius=size, fill=(0, 0, 0, 120))
    d.text((x, y), text, font=fnt, fill=(255, 255, 255, 235), anchor="mm")
    im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"))


def _paper_texture(w, h, seed=0):
    """구겨진 종이 질감: 밝은 회색 + 입자 + 옅은 주름 선."""
    import random
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(seed)
    base = Image.effect_noise((w, h), 26).convert("RGB")
    base = Image.blend(Image.new("RGB", (w, h), (232, 232, 232)), base, 0.10)
    lines = Image.new("RGB", (w, h), (128, 128, 128))
    ld = ImageDraw.Draw(lines)
    for _ in range(9):
        pts = [(rnd.randint(-w // 4, w), rnd.randint(0, h))]
        for _ in range(3):
            pts.append((pts[-1][0] + rnd.randint(w // 6, w // 2), pts[-1][1] + rnd.randint(-h // 3, h // 3)))
        ld.line(pts, fill=(rnd.choice([96, 160]),) * 3, width=rnd.randint(2, 5))
    lines = lines.filter(ImageFilter.GaussianBlur(3))
    from PIL import ImageChops
    return ImageChops.overlay(base, lines) if hasattr(ImageChops, "overlay") else base


_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")


def _wrap_text(d, text, fnt, max_w):
    """글자 폭에 맞춰 줄바꿈(\n은 그대로). 이모지는 글꼴에 없어 네모로 깨지므로 뺀다(캔바에서는 그대로 쓴다)."""
    out = []
    for raw in _EMOJI.sub("", str(text)).replace("  ", " ").split("\n"):
        line = ""
        for ch in raw:
            if d.textlength(line + ch, font=fnt) > max_w and line:
                out.append(line)
                line = ch
            else:
                line += ch
        out.append(line)
    return out


def _font(e, default_family, weight, size):
    fam = e.get("font") or default_family
    fam = fam if fam in cn.FAMILIES else default_family
    return cn.font_for(weight, max(8, int(size)), fam)


def _src_image(src, crop=None, box=None, fit="cover"):
    """레퍼런스 원본(라이브러리 기준 상대 경로)에서 crop(0~1 비율 [x,y,w,h])을 잘라 box 크기로. fit=cover(비율 유지, 넘치면 자름)|stretch."""
    from PIL import Image
    path = src if os.path.isabs(src) else os.path.join(_lib_dir(), src)
    if not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGB")
    if crop:
        x, y, w, h = crop
        im = im.crop((int(x * im.width), int(y * im.height), int((x + w) * im.width), int((y + h) * im.height)))
    if not box:
        return im
    bw, bh = box
    if fit == "stretch":
        return im.resize((bw, bh))
    r = max(bw / im.width, bh / im.height)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))))
    left, top = (im.width - bw) // 2, (im.height - bh) // 2
    return im.crop((left, top, left + bw, top + bh))


def _draw_page(pg, spec, scale, idx=0, caption=True):
    """layout.json 한 페이지를 실제 시안처럼 그린다(피드백: 회색 와이어프레임 → 스타일이 보이는 시안).
    요소 필드: type, box[x,y,w,h], text(설명) / sample(시안에 넣을 예시 문구, 없으면 text), size, color, fill, border, radius, align(left|center), font(고딕|손글씨|둥근|명조|나눔고딕), tone(photo: light|mid|dark), opacity(overlay).
    페이지·전체 필드: paper(true면 사진 자리를 종이 질감으로), font(기본 글꼴 가족)."""
    from PIL import Image, ImageDraw
    colors = {k: _rgb(v) for k, v in spec.get("colors", {}).items()}
    colors.setdefault("흰", (255, 255, 255))
    colors.setdefault("먹", (31, 31, 31))
    W, H = int(1080 * scale), int(1440 * scale)
    S = lambda v: int(round(v * scale))
    fam = spec.get("font_family") or pg.get("font_family") or "고딕"
    paper = pg.get("paper", spec.get("paper", False))
    im = Image.new("RGB", (W, H), colors.get("기본", (255, 255, 255)))
    d = ImageDraw.Draw(im)
    for e in pg["elements"]:
        t = e["type"]
        # 템플릿 시안은 "자리"를 보여 주는 것 — 레퍼런스 원본 사진·문구는 절대 넣지 않는다(사용자: "템플릿에 왜 원본이 있어").
        # 글자 자리에는 그 자리 설명(text)을 그 자리의 실제 크기·색·글꼴로 쓴다. 원본은 웹의 '원본' 줄에서 따로 보인다.
        txt = e.get("text", "")
        if t == "bg":
            d.rectangle([0, 0, W, H], fill=_rgb(e.get("color", "#FFFFFF"), colors))
        elif t == "photo":
            x, y, w, h = e.get("box", [0, 0, 1080, 1440])
            use_paper = e.get("paper", paper) or "종이" in e.get("text", "")
            ph = _paper_texture(S(w), S(h), seed=idx) if use_paper else _photo_placeholder(S(w), S(h), e.get("tone", "mid"), seed=idx * 7 + 3)
            im.paste(ph, (S(x), S(y)))
            if caption and not use_paper:   # 사진 자리 표시: 가운데 알약 모양 라벨
                _pill(im, (S(x + w / 2), S(y + h * e.get("label_y", 0.5))), "▶ " + (e.get("text") or "사진·영상 자리"), S(30))   # label_y: 글과 겹치면 라벨을 위아래로 옮긴다
                d = ImageDraw.Draw(im)
        elif t == "overlay":
            a = int(255 * e.get("opacity", 0.3))
            if e.get("gradient"):   # 아래쪽으로 갈수록 어두워지는 덮개(글이 아래에 있는 표지)
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                od = ImageDraw.Draw(ov)
                for yy in range(H):
                    od.line([(0, yy), (W, yy)], fill=(0, 0, 0, int(a * max(0, (yy / H - 0.35)) / 0.65)))
            else:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, a))
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(im)
        elif t == "image":
            x, y, w, h = e["box"]
            tone = e.get("tone", "light")
            inner = _photo_placeholder(S(w), S(h), tone, seed=idx * 11 + 5)
            im.paste(inner, (S(x), S(y)))
            d.rectangle([S(x), S(y), S(x + w), S(y + h)], outline=_rgb(e.get("border", "#CFCFCF")), width=max(1, S(3)))
            if caption:
                _pill(im, (S(x + w / 2), S(y + h / 2)), e.get("text") or "사진·캡처 자리", S(26))
                d = ImageDraw.Draw(im)
        elif t == "stickers":   # 흩어 붙이는 작은 스티커·태그: 개수 범위와 구역만 정한다(정확한 자리를 베끼지 않는다, 2026-09-29)
            x, y, w, h = e["zone"]
            _dashed_rect(d, [S(x), S(y), S(x + w), S(y + h)], (255, 255, 255), width=max(1, S(3)), dash=S(16))
            fill = _rgb(e.get("fill", "강조"), colors)
            fnt = _font(e, fam, "Bold", e.get("size", 30) * scale)
            sw, sh = S(e.get("w", 130)), S(e.get("h", 56))
            for j, (fx, fy) in enumerate([(0.62, 0.12), (0.12, 0.5), (0.6, 0.78)][:int(str(e.get("count", "2~3"))[0])]):
                bx, by = S(x) + int(S(w) * fx), S(y) + int(S(h) * fy)
                d.rounded_rectangle([bx, by, bx + sw, by + sh], radius=S(e.get("radius", 11)), fill=fill)
                d.text((bx + sw / 2, by + sh / 2), e.get("text", "스티커"), font=fnt, fill=_rgb(e.get("color"), colors, (255, 255, 255)), anchor="mm")
            fs = cn.font_for("Bold", max(9, S(26)))
            d.text((S(x + w / 2), S(y + h) - S(34)), f"{e.get('count', '2~3')}개 · 구역 안 자유 배치", font=fs, fill=(255, 255, 255), anchor="mm")
        elif t in ("box", "label"):
            x, y, w, h = e["box"]
            fill = _rgb(e.get("fill", "기본"), colors)
            radius = S(e.get("radius", 0))
            flex = e.get("flex", pg.get("flex", spec.get("flex", False)))
            if flex:   # 대략의 자리: 반투명 채움 + 점선 (자유롭게 옮겨도 되는 요소)
                ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
                od = ImageDraw.Draw(ov)
                od.rounded_rectangle([S(x), S(y), S(x + w), S(y + h)], radius=radius, fill=fill + (170,),
                                     outline=(_rgb(e["border"]) + (255,)) if e.get("border") else None, width=max(1, S(2)))
                im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
                d = ImageDraw.Draw(im)
                lum0 = 0.299 * fill[0] + 0.587 * fill[1] + 0.114 * fill[2]
                _dashed_rect(d, [S(x), S(y), S(x + w), S(y + h)], (40, 40, 40) if lum0 > 128 else (235, 235, 235), width=max(1, S(3)), dash=S(12))
            else:
                d.rounded_rectangle([S(x), S(y), S(x + w), S(y + h)], radius=radius, fill=fill,
                                    outline=_rgb(e["border"]) if e.get("border") else None, width=max(1, S(2)))
            lum = 0.299 * fill[0] + 0.587 * fill[1] + 0.114 * fill[2]
            col = _rgb(e.get("color"), colors, default=(255, 255, 255) if lum < 128 else colors["먹"])
            size = e.get("size", 34 if t == "label" else 40)
            weight = "Bold" if (t == "label" or e.get("bold")) else "Regular"
            for _ in range(8):   # 글이 상자를 넘치면 글자를 조금씩 줄인다(피드백: 가려지거나 튀어나가는 글)
                fnt = _font(e, fam, weight, size * scale)
                lines = _wrap_text(d, txt, fnt, S(w - 48))
                lh = int(size * scale * 1.32)
                if lh * len(lines) <= S(h) - S(12) or size <= 16:
                    break
                size = size * 0.9
            top = S(y + h / 2) - lh * len(lines) / 2 + lh * 0.1
            align = e.get("align", "center" if t == "label" else "left")
            for i, ln in enumerate(lines):
                if align == "center":
                    d.text((S(x + w / 2), top + i * lh), ln, font=fnt, fill=col, anchor="ma")
                else:
                    d.text((S(x + 34), top + i * lh), ln, font=fnt, fill=col)
        elif t in ("title", "small", "account"):
            x, y, w, h = e["box"]
            size = e.get("size", 80 if t == "title" else 36)
            fnt = _font(e, fam, "Bold" if t == "title" or e.get("bold") else "Regular", size * scale)
            col = _rgb(e.get("color", "흰"), colors, default=(255, 255, 255))
            lines = _wrap_text(d, txt, fnt, S(w))
            lh = int(size * scale * 1.3)
            align = e.get("align", "left")
            if e.get("flex", pg.get("flex", spec.get("flex", False))):
                _dashed_rect(d, [S(x) - S(10), S(y) - S(8), S(x + w) + S(10), S(y) + lh * len(lines) + S(8)], col, width=max(1, S(2)), dash=S(12))
            for i, ln in enumerate(lines):
                if align == "center":
                    d.text((S(x + w / 2), S(y) + i * lh), ln, font=fnt, fill=col, anchor="ma")
                else:
                    d.text((S(x), S(y) + i * lh), ln, font=fnt, fill=col)
    return im


def _render_layout(spec_path, out_path, per_row=8, first_out=None, page_stem=None):
    """layout.json → 페이지를 실제 시안처럼 그려 어두운 바탕에 가로로 나열(캐러셀 보듯). first_out에 1장만 따로 저장(격자 썸네일용)."""
    from PIL import Image, ImageDraw
    spec = json.load(open(spec_path, encoding="utf-8"))
    pages = spec["pages"]
    scale = 0.5
    pw, ph = int(1080 * scale), int(1440 * scale)
    gap, top, side = 28, 96, 40
    n = len(pages)
    per_row = max(1, min(per_row, n))
    rows = (n + per_row - 1) // per_row
    sheet = Image.new("RGB", (side * 2 + per_row * pw + (per_row - 1) * gap, top + rows * (ph + 44) + 20), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    fb, fs = cn.font_for("Bold", 34), cn.font_for("Regular", 22)
    d.text((side, 26), spec.get("name") or os.path.basename(spec_path).split(".")[0].replace("_", " "), font=fb, fill=(255, 255, 255))
    meta = " · ".join(x for x in [spec.get("font", ""), " ".join(f"{k} {v}" for k, v in spec.get("colors", {}).items() if k in ("기본", "강조", "포인트"))] if x)
    if meta:
        d.text((side, 68), meta, font=fs, fill=(160, 160, 160))
    if spec.get("flex"):
        d.text((sheet.width - side, 68), "점선 = 대략의 자리(주제에 맞게 옮김) · 실선 = 고정 · 스티커는 개수·구역만", font=fs, fill=(200, 170, 90), anchor="ra")
    for i, pg in enumerate(pages):
        x = side + (i % per_row) * (pw + gap)
        y = top + (i // per_row) * (ph + 44)
        d.text((x, y), f"{i + 1:02d}  {pg.get('name', '')}  ·  {pg.get('use', '')}", font=fs, fill=(170, 170, 170))
        page = _draw_page(pg, spec, scale, idx=i)
        sheet.paste(page, (x, y + 30))
        if i == 0 and first_out:
            page.save(first_out, quality=90)
        if page_stem:   # 장별 파일(<카드>.템플릿_01.jpg …) — 웹에서 가로 줄로, 01은 격자 썸네일
            page.save(f"{page_stem}.템플릿_{i + 1:02d}.jpg", quality=90)
    sheet.save(out_path, quality=90)
    return out_path


def _render_flow(spec_path, out_path):
    """flow.json → 장별 역할 흐름도."""
    from PIL import Image, ImageDraw
    spec = json.load(open(spec_path, encoding="utf-8"))
    pages = spec["pages"]
    w, h, per = 190, 250, 6
    rows = (len(pages) + per - 1) // per
    im = Image.new("RGB", (per * (w + 12) + 12, rows * (h + 12) + 64), "white")
    d = ImageDraw.Draw(im)
    fb, fs = cn.font_for("Bold", 24), cn.font_for("Bold", 17)
    d.text((12, 14), spec.get("name", "") + "  " + " → ".join(dict.fromkeys(p["role"].split("·")[0] for p in pages)), font=fs, fill=(60, 60, 60))
    strong = {"강": (214, 64, 47), "중": (209, 225, 251), "약": (238, 238, 238)}
    for i, p in enumerate(pages):
        x, y = 12 + (i % per) * (w + 12), 56 + (i // per) * (h + 12)
        c = strong.get(p.get("weight", "약"), (238, 238, 238))
        fg = (255, 255, 255) if c == strong["강"] else (30, 30, 30)
        d.rectangle([x, y, x + w, y + h], fill=c, outline=(120, 120, 120))
        d.text((x + 10, y + 8), str(p.get("n", i + 1)), font=fb, fill=fg)
        d.text((x + 10, y + 52), p["role"], font=fb, fill=fg)
        memo = p.get("memo", "")
        for j in range(0, min(len(memo), 44), 11):
            d.text((x + 10, y + 100 + (j // 11) * 24), memo[j:j + 11], font=fs, fill=fg)
        if p.get("kind"):
            d.text((x + 10, y + h - 30), ("▶ " if p["kind"] == "영상" else "") + p["kind"], font=fs, fill=fg)
    im.save(out_path, quality=90)
    return out_path


def cmd_lib_render(a):
    """카드 그림 다시 그리기: `SIL lib-render <카드 md>`. 파일 이름이 곧 정체다(사용자: "생성할 때부터 파일명을 잘 구분").
    스타일: <카드>.템플릿.jpg(가로 나열) + <카드>.템플릿_NN.jpg(장별, 01이 격자 썸네일)
    표지:   <카드>.원본표지.jpg(사람이 넣는 실제 원본 1장) → <카드>.템플릿_01.jpg + <카드>.비교.jpg(원본표지 | 템플릿)
    흐름:   <카드>.흐름도.jpg
    옛 이름(.jpg, .1.jpg, .pNN.jpg, .원본.jpg)은 지우거나 바꾼다."""
    from PIL import Image, ImageDraw
    md = a.args[0]
    stem = os.path.splitext(md)[0]
    lay, flow, orig = stem + ".layout.json", stem + ".flow.json", stem + ".원본표지.jpg"
    if os.path.exists(stem + ".원본.jpg") and not os.path.exists(orig):
        os.rename(stem + ".원본.jpg", orig)
    for old in [stem + ".jpg", stem + ".1.jpg", stem + ".비교.jpg", stem + ".흐름도.jpg"] + glob.glob(stem + ".p[0-9][0-9].jpg") + glob.glob(stem + ".템플릿*.jpg"):
        if os.path.exists(old):
            os.remove(old)
    if os.path.exists(flow):
        out = stem + ".흐름도.jpg"
        _render_flow(flow, out)
    elif os.path.exists(lay):
        if os.path.exists(orig):   # 표지 카드
            spec = json.load(open(lay, encoding="utf-8"))
            page = _draw_page(spec["pages"][0], spec, 0.5, idx=0)
            page.save(stem + ".템플릿_01.jpg", quality=90)
            o = Image.open(orig).convert("RGB")
            o = o.resize((page.height * o.width // o.height, page.height))
            gap = 28
            sheet = Image.new("RGB", (o.width + page.width + gap * 3, page.height + gap * 2 + 36), (18, 18, 18))
            fs = cn.font_for("Regular", 22)
            d = ImageDraw.Draw(sheet)
            d.text((gap, 12), "원본 표지", font=fs, fill=(170, 170, 170))
            d.text((o.width + gap * 2, 12), "템플릿 (빈칸을 내 이야기로)", font=fs, fill=(170, 170, 170))
            sheet.paste(o, (gap, 36 + gap // 2))
            sheet.paste(page, (o.width + gap * 2, 36 + gap // 2))
            out = stem + ".비교.jpg"
            sheet.save(out, quality=90)
        else:
            out = stem + ".템플릿.jpg"
            _render_layout(lay, out, page_stem=stem)
    else:
        die("옆에 .layout.json 이나 .flow.json 이 없습니다.")
    print(out)


def _hex(c, colors):
    v = colors.get(c, c) if isinstance(c, str) else c
    return v if isinstance(v, str) and v.startswith("#") else "#FFFFFF"


def cmd_template_ops(a):
    """스타일 설계도(layout.json)로 캔바 템플릿 만들 동작 뽑기(2026-09-28).
    1차 `SIL template-ops <layout.json> --placeholder M…` → 페이지마다 add_page + 요소 넣기 동작(page_id 자리는 <PAGE_ID>).
       빈 디자인(create-design)에서 read-design으로 트랜잭션을 열고, add_page 한 뒤 read-design으로 새 page_id를 받아 넣어 적용한다.
    2차 `SIL template-ops <layout.json> --design <read-design 결과>` → 글자 크기·색·굵기(format_text)와 라벨 정렬 동작. 글 내용으로 요소를 찾는다.
    끝나면 config canva_templates에 등록하고 카드 md 캔바템플릿에 번호를 적는다."""
    spec = json.load(open(a.args[0], encoding="utf-8"))
    colors = spec.get("colors", {})
    W, H = spec.get("size", [1080, 1440])
    if not a.design:
        out = []
        for pg in spec["pages"]:
            ops = []
            for e in pg["elements"]:
                t = e["type"]
                if t == "photo":
                    x, y, w, h = e.get("box", [0, 0, W, H])
                    ops.append({"type": "insert_fill", "page_id": "<PAGE_ID>", "asset_type": "image",
                                "asset_id": a.placeholder or "<PLACEHOLDER_MEDIA_ID>", "alt_text": e.get("text", "사진 자리"),
                                "top": y, "left": x, "width": w, "height": h})
                elif t == "overlay":
                    ops.append({"type": "insert_shape", "page_id": "<PAGE_ID>", "top": 0, "left": 0, "width": W, "height": H,
                                "path": "M0 0 H100 V100 H0 Z", "view_box_width": 100, "view_box_height": 100,
                                "color": "#000000", "opacity": e.get("opacity", 0.3)})
                elif t == "bg":
                    ops.append({"type": "insert_shape", "page_id": "<PAGE_ID>", "top": 0, "left": 0, "width": W, "height": H,
                                "path": "M0 0 H100 V100 H0 Z", "view_box_width": 100, "view_box_height": 100, "color": e.get("color", "#FFFFFF")})
                elif t in ("box", "label", "image"):
                    x, y, w, h = e["box"]
                    ops.append({"type": "insert_shape", "page_id": "<PAGE_ID>", "top": y, "left": x, "width": w, "height": h,
                                "path": "M0 0 H100 V100 H0 Z", "view_box_width": 100, "view_box_height": 100,
                                "color": "#DDDDDD" if t == "image" else _hex(e.get("fill", "기본"), colors)})
                    if e.get("text"):
                        pad = 34 if t == "box" else 0
                        ops.append({"type": "add_text", "page_id": "<PAGE_ID>", "text": e["text"], "top": y + 20, "left": x + pad,
                                    "width": max(60, w - 2 * pad)})
                elif t in ("title", "small", "account"):
                    x, y, w, h = e["box"]
                    ops.append({"type": "add_text", "page_id": "<PAGE_ID>", "text": e.get("text", t), "top": y, "left": x, "width": w})
            out.append({"add_page": {"type": "add_page", "width": W, "height": H, "title": pg.get("name", "")}, "ops": ops})
        path = os.path.splitext(a.args[0])[0] + ".template_ops.json"
        json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{len(out)}페이지 · {sum(len(p['ops']) for p in out)}개 동작 → {path}")
        print("순서: 페이지마다 add_page → read-design(page_metadata)로 새 page_id → ops의 <PAGE_ID> 바꿔 edit-design → 다 넣은 뒤 --design 으로 2차")
        return
    pages = _load_design(a.design)["design_content"]["pages"]
    out, miss = {}, []
    spec_pages = {p.get("name"): p for p in spec["pages"]}
    for pi, pg in enumerate(pages, 1):
        sp = spec_pages.get(pg.get("title")) or (spec["pages"][pi - 1] if pi - 1 < len(spec["pages"]) else None)
        if not sp:
            continue
        tels = [e for e in pg["elements"] if e["type"] == "text"]
        texts = {e["textRegions"][0]["characters"]: e for e in tels}
        ops, used = [], set()
        for e in sp["elements"]:
            if e["type"] not in ("title", "small", "account", "label", "box"):
                continue
            key = e.get("text")
            el = texts.get(key)
            if not el and "box" in e:   # 글이 다르면(손으로 만든 템플릿 등) 자리로 찾는다: 위치 60px 안
                x, y = e["box"][0], e["box"][1]
                pad = 34 if e["type"] == "box" else 0
                near = [t for t in tels if t["id"] not in used and abs(t["left"] - (x + pad)) < 60 and abs(t["top"] - y) < 60]
                el = min(near, key=lambda t: abs(t["top"] - y)) if near else None
            if not el:
                if key:
                    miss.append(f"{pi}쪽 '{key[:12]}'")
                continue
            used.add(el["id"])
            if e["type"] == "title":
                fmt = {"font_size": e.get("size", 78), "font_weight": "bold", "color": _hex(e.get("color", "흰"), colors), "line_height": 1.3}
            elif e["type"] == "small":
                fmt = {"font_size": e.get("size", 38), "color": _hex(e.get("color", "흰"), colors), "line_height": 1.4}
            elif e["type"] == "account":
                fmt = {"font_size": e.get("size", 34), "font_weight": "bold", "color": _hex(e.get("color", "흰"), colors)}
            elif e["type"] == "label":
                fmt = {"font_size": e.get("size", 40), "font_weight": "bold", "color": _hex(colors.get("먹", "#1F1F1F"), colors), "text_align": "center"}
            else:
                bold = "굵게" in (e.get("text") or "") or e.get("fill") == "강조"
                fmt = {"font_size": e.get("size", 44 if bold else 40), "font_weight": "bold" if bold else "normal",
                       "color": _hex(colors.get("먹", "#1F1F1F"), colors), "line_height": 1.3}
            ops.append({"type": "format_text", "locator_id": el["locator_id"], "formatting": fmt})
            if e["type"] == "label":
                x, y, w, h = e["box"]
                ops.append({"type": "resize_element", "locator_id": el["locator_id"], "width": w})
                ops.append({"type": "position_element", "locator_id": el["locator_id"], "top": round(y + (h - fmt["font_size"] * 1.2) / 2), "left": x})
        out[pi] = ops
    path = os.path.splitext(a.args[0])[0] + ".template_format.json"
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"2차 서식 동작 → {path}" + (f" · 못 찾은 글 {len(miss)}개: " + ", ".join(miss[:6]) if miss else ""))
    print("적용 후 SIL qa 로 0건 확인 → commit → config canva_templates 등록 → 카드 md 캔바템플릿에 번호")


ROLE_LAYOUT = {"훅": "표지", "공감": "사진+글상자", "원리": "설명", "증거": "캡처", "기준": "기준", "제품": "사진+글상자",
               "변화": "사진+글상자", "질문": "질문", "마무리": "마무리", "장소": "기준", "방법": "기준", "요약": "캡처"}


def cmd_plan_draft(a):
    """흐름 카드로 기획.md 뼈대 만들기(2026-09-28). `SIL plan-draft <F카드.md|flow.json> [--hook H카드.md] [--style S카드.md] [--force]`
    장마다 역할·메시지 칸·문구 칸·소재 후보(재료 목록에서 종류 맞는 것)·레이아웃을 깔아 둔다. 기획은 '빈 종이'가 아니라 '빈칸 채우기'가 된다."""
    proj = find_project(a.p)
    out = os.path.join(proj, "기획.md")
    if os.path.exists(out) and not a.force:
        die("기획.md가 이미 있습니다. 덮어쓰려면 --force")
    src = a.args[0]
    flow_path = src if src.endswith(".json") else os.path.splitext(src)[0] + ".flow.json"
    flow = json.load(open(flow_path, encoding="utf-8"))
    fid = flow.get("name", "").split(" ")[0]
    hook_line, hook_id, emo = "", "", ""
    if a.hook:
        txt = open(a.hook, encoding="utf-8").read()
        m = re.search(r"## 틀\n+`?(.+?)`?\n", txt)
        hook_line = m.group(1).strip() if m else ""
        hook_id = re.search(r"id:\s*(\S+)", txt).group(1)
        me = re.search(r"감정:\s*(.+)", txt)
        emo = me.group(1).strip() if me else ""
    style_id, layouts = "", list(dict.fromkeys(ROLE_LAYOUT.values()))
    if a.style:
        txt = open(a.style, encoding="utf-8").read()
        style_id = re.search(r"id:\s*(\S+)", txt).group(1)
        lp = os.path.splitext(a.style)[0] + ".layout.json"
        if os.path.exists(lp):
            layouts = [p.get("name") for p in json.load(open(lp, encoding="utf-8"))["pages"]]
    mats = {"사진": [], "영상": [], "캡처": []}
    lst = os.path.join(proj, "재료", "_목록.md")
    if os.path.exists(lst):
        for line in open(lst, encoding="utf-8"):
            m = re.match(r"\|\s*([PV]\d{2})\s*\|\s*(\S+)\s*\|\s*(사진|영상)", line)
            if m:
                mats[m.group(3)].append(f"{m.group(1)} {os.path.basename(m.group(2))}")
    for c in sorted(glob.glob(os.path.join(proj, "리서치", "캡처", "*.png"))):
        mats["캡처"].append("리서치/캡처/" + os.path.basename(c))
    combo = " + ".join(x for x in (style_id, fid, hook_id) if x)
    L = [f"# <제목>", "", f"- 조합: {combo}", f"- 방향: <기획안 한 줄> · 유형: {flow.get('type', '')}",
         "- 누구에게: <저장할 사람과 지금의 고민>", "- 핵심 카피: <결국 하는 말 한 문장>", f"- 1장 감정: {emo or '<호기심/두려움/욕망>'}",
         f"- 재료: 사진 {len(mats['사진'])}장, 영상 {len(mats['영상'])}개, 캡처 {len(mats['캡처'])}장", "- 제품: <제품 이름, 없으면 없음>",
         f"- 장수: {len(flow['pages'])}장 · 광고 여부: <협찬/내돈내산/없음>", ""]
    if hook_line:
        L += [f"표지 틀({hook_id}): {hook_line}", "표지 제목 후보: ① <…> ② <…> ③ <…>", ""]
    for p in flow["pages"]:
        n, role = p.get("n"), p["role"]
        lay = next((v for k, v in ROLE_LAYOUT.items() if role.startswith(k)), "사진+글상자")
        if lay not in layouts and layouts:
            lay = layouts[0]
        kind = p.get("kind", "사진").split("·")[0]
        cands = mats.get("영상" if kind == "영상" else "캡처" if kind == "캡처" else "사진", [])[:3]
        L += ["---", "", f"## {n:02d} · {role}", "", f"메시지: <{p.get('memo', '')}>", "", "문구", "- 제목: <두 줄>"]
        L += ["- 질문 카드 1: Q <…> / 답 <…>", "- 질문 카드 2: Q <…> / 답 <…>", "- 질문 카드 3: Q <…> / 답 <…>"] if lay == "질문" else ["- 글상자: <한 줄>"]
        L += ["", "소재", f"- {kind}: <고르기> 후보 → {', '.join(cands) if cands else '(재료 목록 없음)'}"]
        if p.get("weight") == "강" or role.startswith(("기준", "증거")):
            L.append("- 근거: <리서치.md 번호>")
        L += [f"- 레이아웃: {lay}", ""]
    L += ["---", "", "장치", "- 저장할 문장: <몇 장, 무엇>", "- 공유할 문장: <몇 장, 무엇>", "- 댓글 질문: <…>", "", "출처", "- <리서치.md에서 쓴 것만>", ""]
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print(out)
    print(f"{len(flow['pages'])}장 뼈대 · 조합 {combo} · <…> 칸을 채운 뒤 SIL plan-qa")
    log(proj, f"plan-draft {combo}")


def cmd_lib_check(a):
    """카드 점검(2026-09-28): `SIL lib-check [카드.md]` 없으면 전체. md 필수 항목, json 유효성·화면 밖 요소, 미리보기 최신 여부."""
    targets = a.args or [c[2] for k in LIB_KINDS for c in _lib_cards(k)]
    total = 0
    for md in targets:
        stem = os.path.splitext(md)[0]
        txt = open(md, encoding="utf-8").read()
        head = dict(re.findall(r"^(\w+):\s*(.*)$", txt.split("---")[1], re.M)) if txt.startswith("---") else {}
        kind = head.get("종류", "")
        probs = []
        for k in ("id", "이름", "출처"):
            if not head.get(k):
                probs.append(f"머리말 '{k}' 비어 있음")
        need = {"스타일": ["## 한 줄", "## 원리", "## 레이아웃 목록", "## 어디에 맞나", "## 주의"],
                "표지": ["## 원본", "## 레이아웃", "## 후킹 포인트", "## 틀", "## 어디에 맞나", "## 주의"],
                "흐름": ["## 원본", "## 흐름 템플릿", "## 왜 좋은가", "## 어떤 주제에 맞나", "## 주의"]}.get(kind, [])
        for sec in need:
            m = re.search(re.escape(sec) + r".*?\n(.*?)(?=\n## |\Z)", txt, re.S)
            body = re.sub(r"[\s|\-:]+", "", m.group(1)) if m else ""
            if not m or len(body) < 6:
                probs.append(f"'{sec[3:]}' 항목 비어 있음")
        if kind == "표지":
            mt = re.search(r"## 틀\n+(.+)", txt)
            if "<" not in (mt.group(1) if mt else ""):
                probs.append("'틀'에 빈칸(<…>)이 없음 → 원문 그대로라 베낀 게 됨")
            if not os.path.exists(stem + ".원본표지.jpg"):
                probs.append("원본 표지(.원본표지.jpg) 없음 — 실제 원본 게시물 1장을 이 이름으로")
            if not head.get("감정"):
                probs.append("머리말 '감정' 비어 있음")
        spec = stem + (".flow.json" if kind == "흐름" else ".layout.json")
        if not os.path.exists(spec):
            probs.append(f"설계 파일 없음: {os.path.basename(spec)}")
        else:
            try:
                sp = json.load(open(spec, encoding="utf-8"))
                pages = sp.get("pages", [])
                if not pages:
                    probs.append("설계 파일 pages 비어 있음")
                if kind == "흐름":
                    for i, p in enumerate(pages, 1):
                        if p.get("n") != i:
                            probs.append(f"flow {i}번째 장 n={p.get('n')} (순서 어긋남)")
                        if not p.get("role"):
                            probs.append(f"flow {i}장 role 없음")
                        if p.get("weight") not in ("강", "중", "약", None):
                            probs.append(f"flow {i}장 weight '{p.get('weight')}' (강·중·약)")
                    if pages and not any(p.get("weight") == "강" for p in pages):
                        probs.append("flow에 '강' 장이 없음 (훅·증거·마무리 중 표시)")
                else:
                    W, H = sp.get("size", [1080, 1440])
                    for v in sp.get("colors", {}).values():
                        if not re.match(r"#[0-9A-Fa-f]{6}$", str(v)):
                            probs.append(f"색 '{v}' 형식 아님 (#RRGGBB)")
                    for pg in pages:
                        for e in pg.get("elements", []):
                            if "box" in e:
                                x, y, w, h = e["box"]
                                if x < 0 or y < 0 or x + w > W + 1 or y + h > H + 1:
                                    probs.append(f"{pg.get('name')} '{str(e.get('text', e['type']))[:10]}' 화면 밖 {e['box']}")
                                if e["type"] == "box" and w > W - 120:
                                    probs.append(f"{pg.get('name')} 글상자가 거의 꽉 찬 폭({w}) → 글자 폭에 맞출 것")
                        if not any(e["type"] in ("photo", "bg") for e in pg.get("elements", [])):
                            probs.append(f"{pg.get('name')} 사진·영상 자리(photo)나 배경(bg) 없음")
                jpg = stem + {"스타일": ".템플릿.jpg", "표지": ".비교.jpg", "흐름": ".흐름도.jpg"}[kind]
                if not os.path.exists(jpg):
                    probs.append(f"그림({jpg[len(stem):]}) 없음 → SIL lib-render")
                elif os.path.getmtime(jpg) < os.path.getmtime(spec) - 1:
                    probs.append("그림이 설계 파일보다 오래됨 → SIL lib-render")
            except Exception as ex:
                probs.append(f"설계 파일 읽기 실패: {ex}")
        total += len(probs)
        print(f"── {head.get('id', os.path.basename(md))} {head.get('이름', '')}: " + ("통과" if not probs else f"{len(probs)}건"))
        for p_ in probs:
            print("   ·", p_)
    # 파일 이름 규칙 점검 — 이름만 보고 원본·템플릿·완성본이 구분돼야 한다(2026-09-29). 어긋난 파일은 여기서 잡는다
    stray = []
    lib = _lib_dir()
    ok_card = re.compile(r"^[SFH]-\d{3}_[^.]+\.(md|layout\.json|flow\.json|템플릿\.jpg|템플릿_\d{2}\.jpg|원본표지\.jpg|비교\.jpg|흐름도\.jpg)$")
    for kind in LIB_KINDS:
        for f in os.listdir(os.path.join(lib, kind)):
            if not f.startswith((".", "_")) and not ok_card.match(f):
                stray.append(f"{kind}/{f} — 카드 파일 이름 규칙 밖(원본인지 템플릿인지 이름으로 알 수 없음)")
    for d in glob.glob(os.path.join(lib, "_레퍼런스원본", "*")):
        if os.path.basename(d).startswith("_") or not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if not re.match(r"^(insta_\d{2}\.(jpg|jpeg|png|mp4)|_원본\.md|_측정_\d{2}\.(json|jpg)|_aside\.log|\..*)$", f):
                stray.append(f"_레퍼런스원본/{os.path.basename(d)}/{f} — 원본 폴더엔 insta_NN.*과 _원본.md만 (재제작본·소재는 프로젝트 폴더에)")
    for f in os.listdir(os.path.join(lib, "프로젝트")):
        if not f.startswith((".", "_")) and not re.match(r"^\d{4}-\d{2}-\d{2}_.+\.(md|완성미리보기\.jpg)$", f):
            stray.append(f"프로젝트/{f} — 프로젝트 파일은 <날짜_제목>.md 와 .완성미리보기.jpg 만")
    if stray:
        print("── 파일 이름 규칙")
        for x in stray:
            print("   ·", x)
    total += len(stray)
    print(f"카드 {len(targets)}장 · 문제 {total}건")


def _measure_page(path):
    """원본 한 장에서 '상자'와 '글자 덩어리'를 잰다(사용자: 템플릿 싱크가 눈대중이라 떨어진다 → 기계로 잰다).
    좌표는 1080 폭 기준, 세로는 1440 캔버스 가운데 정렬(4:5 원본이면 위아래 45px 여백). 반환: 요소 목록."""
    import cv2
    import numpy as np
    img = cv2.imread(path)
    H0, W0 = img.shape[:2]
    sc = 1080 / W0
    img = cv2.resize(img, (1080, int(round(H0 * sc))), interpolation=cv2.INTER_AREA)
    H, W = img.shape[:2]
    yoff = (1440 - H) // 2
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    sat, val = hsv[:, :, 1], hsv[:, :, 2]
    out, boxmask = [], np.zeros((H, W), np.uint8)

    def hexof(bgr):
        return "#%02X%02X%02X" % (int(bgr[2]), int(bgr[1]), int(bgr[0]))

    def add_boxes(mask, kind):
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            x, y, w, h = cv2.boundingRect(c)
            if w < 90 or h < 34 or w * h < 0.004 * W * H or (w > W * 0.98 and h > H * 0.98):
                continue
            fillr = cv2.contourArea(c) / float(w * h)
            if fillr < 0.82:
                continue
            r = 0   # 둥글기: 모서리에서 대각선으로 들어가며 처음 마스크가 켜지는 거리
            for k in range(0, min(w, h) // 2):
                if mask[y + k, x + k]:
                    r = k
                    break
            radius = int(r * 1.4) if r > 2 else 0
            inner = img[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4]
            fill = np.median(inner.reshape(-1, 3), axis=0)
            g = gray[y:y + h, x:x + w]
            diff = np.abs(g.astype(int) - int(np.median(g))) > 60
            rows = diff.sum(axis=1) > w * 0.02
            lines, prev = 0, False
            for v in rows:
                if v and not prev:
                    lines += 1
                prev = v
            tcol = img[y:y + h, x:x + w][diff]
            out.append({"type": "box", "box": [x, y + yoff, w, h], "fill": hexof(fill), "radius": radius, "lines": lines,
                        "textColor": hexof(np.median(tcol, axis=0)) if len(tcol) > 50 else None, "kind": kind})
            cv2.rectangle(boxmask, (x, y), (x + w, y + h), 255, -1)

    add_boxes(((gray > 232) & (sat < 40)).astype(np.uint8) * 255, "흰 상자")
    add_boxes(((sat > 90) & (val > 120)).astype(np.uint8) * 255, "색 상자")
    add_boxes(((gray < 45)).astype(np.uint8) * 255, "검정 상자")

    def add_text(mask, color_name):
        mask = cv2.bitwise_and(mask, cv2.bitwise_not(boxmask))
        mask = cv2.dilate(mask, np.ones((3, 31), np.uint8))
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        lines = []
        for c in cnts:
            x, y, w, h = cv2.boundingRect(c)
            if 18 <= h <= 170 and w >= 70 and w > h * 1.2:
                lines.append([x, y, w, h])
        lines.sort(key=lambda b: b[1])
        blocks = []
        for ln in lines:   # 세로로 가깝고 x가 겹치는 줄은 한 덩어리
            for b in blocks:
                if ln[1] - (b["box"][1] + b["box"][3]) < b["lh"] * 0.9 and min(ln[0] + ln[2], b["box"][0] + b["box"][2]) - max(ln[0], b["box"][0]) > 0 and abs(ln[3] - b["lh"]) < b["lh"] * 0.6:
                    x0, y0 = min(b["box"][0], ln[0]), b["box"][1]
                    x1, y1 = max(b["box"][0] + b["box"][2], ln[0] + ln[2]), ln[1] + ln[3]
                    b["box"] = [x0, y0, x1 - x0, y1 - y0]
                    b["n"] += 1
                    break
            else:
                blocks.append({"box": ln[:], "lh": ln[3], "n": 1})
        for b in blocks:
            x, y, w, h = b["box"]
            size = int(round(b["lh"] * 1.05))
            out.append({"type": "title" if size >= 54 else "small", "box": [x, y + yoff, w, h], "size": size, "lines": b["n"], "color": color_name})

    # 같은 상자가 두 마스크에서 겹쳐 잡히면 하나만(겹침 80% 이상)
    keep = []
    for e in out:
        x, y, w, h = e["box"]
        dup = False
        for k in keep:
            kx, ky, kw, kh = k["box"]
            ix, iy = max(0, min(x + w, kx + kw) - max(x, kx)), max(0, min(y + h, ky + kh) - max(y, ky))
            if ix * iy > 0.8 * min(w * h, kw * kh):
                dup = True
                break
        if not dup:
            keep.append(e)
    out[:] = keep
    page_light = float(np.median(gray)) > 170   # 밝은 종이·흰 바탕이면 흰 글자는 잡음(질감)이라 안 잰다
    if not page_light:
        add_text(((gray > 215) & (sat < 60)).astype(np.uint8) * 255, "#FFFFFF")
    if float(np.median(gray)) > 80:
        add_text(((gray < 70)).astype(np.uint8) * 255, "#111111")
    out.sort(key=lambda e: e["box"][1])
    vis = img.copy()
    for i, e in enumerate(out):
        x, y, w, h = e["box"]
        y -= yoff
        col = (0, 200, 0) if e["type"] == "box" else (255, 120, 0)
        cv2.rectangle(vis, (x, y), (x + w, y + h), col, 3)
        cv2.putText(vis, f"{i} {e['type']} {w}x{h}" + (f" r{e['radius']}" if e['type'] == 'box' else f" {e['size']}px"), (x + 4, max(14, y - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
    return out, vis, (W, H, yoff)


def cmd_lib_measure(a):
    """`SIL lib-measure <게시물ID> <NN,NN…>` → _레퍼런스원본/<ID>/_측정_NN.json(요소 목록, 1080x1440 좌표) + _측정_NN.jpg(잰 자리를 그린 확인 그림).
    layout.json은 이 수치로 적는다(눈대중 금지). type box=상자(fill·radius·줄 수·글자색), title/small=상자 밖 글자 덩어리(size·줄 수)."""
    import cv2
    rid = a.args[0]
    d = os.path.join(_lib_dir(), "_레퍼런스원본", rid)
    for n in a.args[1].split(","):
        n = n.strip().zfill(2)
        src = next((os.path.join(d, f"insta_{n}.{e}") for e in ("jpg", "png") if os.path.exists(os.path.join(d, f"insta_{n}.{e}"))), None)
        if not src:
            print(f"  {n}: 원본 없음")
            continue
        els, vis, (W, H, yoff) = _measure_page(src)
        json.dump({"source": f"{rid}/insta_{n}", "size_1080": [W, H], "yoff": yoff, "elements": els}, open(os.path.join(d, f"_측정_{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        cv2.imwrite(os.path.join(d, f"_측정_{n}.jpg"), vis, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(f"  {n}: 요소 {len(els)}개 → _측정_{n}.json/.jpg")
        for i, e in enumerate(els):
            print(f"     {i:2d} {e['type']:5s} {e['box']}" + (f" fill {e['fill']} r{e['radius']} 줄{e['lines']} 글자{e['textColor']}" if e['type'] == 'box' else f" {e['size']}px 줄{e['lines']} {e['color']}"))


def cmd_lib_compare(a):
    """`SIL lib-compare <카드.md> "<페이지이름>=<게시물ID>/<NN>,…"` → 원본 | 템플릿 | 겹침(반투명) 나란히 → ~/Documents/카드뉴스/_싱크점검/<카드>_<페이지>.jpg
    겹침에서 상자·글자 자리가 어긋나면 layout.json 좌표를 _측정 수치로 고친다."""
    from PIL import Image, ImageDraw
    md = a.args[0]
    stem = os.path.splitext(md)[0]
    spec = json.load(open(stem + ".layout.json", encoding="utf-8"))
    outdir = os.path.expanduser("~/Documents/카드뉴스/_싱크점검")
    os.makedirs(outdir, exist_ok=True)
    pages = {p["name"]: (i, p) for i, p in enumerate(spec["pages"])}
    for pair in a.args[1].split(","):
        name, ref = [x.strip() for x in pair.split("=")]
        rid, n = ref.split("/")
        if name not in pages:
            print(f"  {name}: layout.json에 없는 페이지")
            continue
        i, pg = pages[name]
        d = os.path.join(_lib_dir(), "_레퍼런스원본", rid)
        src = next((os.path.join(d, f"insta_{n.zfill(2)}.{e}") for e in ("jpg", "png") if os.path.exists(os.path.join(d, f"insta_{n.zfill(2)}.{e}"))), None)
        if not src:
            print(f"  {name}: 원본 {ref} 없음")
            continue
        tpl = _draw_page(pg, spec, 0.5, idx=i)
        o = Image.open(src).convert("RGB")
        o = o.resize((540, round(o.height * 540 / o.width)))
        canvas = Image.new("RGB", (540, 720), (0, 0, 0))
        canvas.paste(o, (0, (720 - o.height) // 2))
        blend = Image.blend(canvas, tpl, 0.5)
        sheet = Image.new("RGB", (540 * 3 + 40, 720 + 40), (18, 18, 18))
        dr = ImageDraw.Draw(sheet)
        fs = cn.font_for("Regular", 20)
        for k, (im, label) in enumerate([(canvas, f"원본 {ref}"), (tpl, f"템플릿 {name}"), (blend, "겹침 — 어긋난 곳을 본다")]):
            sheet.paste(im, (10 + k * 550, 30))
            dr.text((10 + k * 550, 6), label, font=fs, fill=(200, 200, 200))
        out = os.path.join(outdir, f"{os.path.basename(stem)}_{name}.jpg")
        sheet.save(out, quality=88)
        print(out)


def cmd_library(a):
    """라이브러리 보기: `SIL library [스타일|흐름|표지|전체] [--by 성과]` → 카드 미리보기+번호+한 줄을 한 장으로 붙여 연다."""
    from PIL import Image, ImageDraw
    kinds = list(LIB_KINDS) if not a.args or a.args[0] == "전체" else [a.args[0]]
    if a.text:
        # 3단계 0-1 틀 고르기용: 카드마다 유형·감정·한 줄·틀·어디에 맞나·성과를 글로
        for kind in kinds:
            cards = _lib_cards(kind)
            cards.sort(key=lambda c: -len(c[4].get("성과", "")))
            print(f"[{kind}] {len(cards)}장")
            for cid, name, md, jpg, head in cards:
                meta = " · ".join(f"{k}: {head[k]}" for k in ("유형", "감정", "소재", "성과") if head.get(k))
                print(f"{cid} {name}" + (f" · {meta}" if meta else ""))
                txt = open(md, encoding="utf-8").read()
                for sec in ("한 줄", "틀", "어디에 맞나", "어떤 주제에 맞나"):
                    m = re.search(r"^## " + sec + r"[^\n]*\n+(.*?)(?=\n## |\Z)", txt, re.S | re.M)
                    if m:
                        lines = [l.strip(" -") for l in m.group(1).strip().splitlines() if l.strip()]
                        print(f"  {sec}: " + " / ".join(lines[:3])[:240])
            print()
        return
    fb, fs = cn.font_for("Bold", 30), cn.font_for("Bold", 22)
    w, h, per, bar = 300, 400, 5, 96
    rows = []
    for kind in kinds:
        cards = _lib_cards(kind)
        if a.by == "성과":
            cards.sort(key=lambda c: -len(c[4].get("성과", "")))
        rows.append((kind, cards))
    total_rows = sum(max(1, (len(c) + per - 1) // per) for _, c in rows)
    sheet = Image.new("RGB", (per * (w + 10) + 10, total_rows * (h + bar + 16) + 50 * len(rows) + 10), "white")
    d = ImageDraw.Draw(sheet)
    y = 10
    for kind, cards in rows:
        d.text((12, y), f"{kind}  ({len(cards)}장)", font=fb, fill=(30, 30, 30))
        y += 50
        if not cards:
            d.text((12, y + 20), "아직 없음", font=fs, fill=(150, 150, 150))
            y += h + bar + 16
            continue
        for i, (cid, name, md, jpg, head) in enumerate(cards):
            x = 10 + (i % per) * (w + 10)
            yy = y + (i // per) * (h + bar + 16)
            im = Image.open(jpg).convert("RGB") if jpg else Image.new("RGB", (w, h), (235, 232, 225))
            im.thumbnail((w, h))
            tile = Image.new("RGB", (w, h), (245, 245, 245))
            tile.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
            sheet.paste(tile, (x, yy))
            d.rectangle([x, yy, x + 120, yy + 40], fill=(0, 0, 0))
            d.text((x + 8, yy + 4), cid, font=fb, fill=(255, 255, 0))
            line = re.search(r"## 한 줄\n+(.+)", open(md, encoding="utf-8").read())
            d.text((x + 4, yy + h + 6), name[:16], font=fb, fill=(30, 30, 30))
            d.text((x + 4, yy + h + 44), (line.group(1).strip() if line else "")[:22], font=fs, fill=(90, 90, 90))
            perf = head.get("성과", "")
            if perf:
                d.text((x + 4, yy + h + 70), perf[:24], font=fs, fill=(214, 64, 47))
        y += ((len(cards) + per - 1) // per) * (h + bar + 16)
    out = os.path.join(_lib_dir(), f"_라이브러리_{'전체' if len(kinds) > 1 else kinds[0]}.jpg")
    sheet.save(out, quality=88)
    cn.open_path(out)
    for kind, cards in rows:
        print(f"[{kind}] " + (", ".join(f"{c[0]} {c[1]}" for c in cards) if cards else "없음"))
    print(out)


def cmd_project_register(a):
    """세트를 라이브러리 프로젝트/에 등록: 조합·캔바 링크·완성 폴더·독자 검토·성과 칸. `SIL project-register [--combo "S-001 + F-001"]`."""
    import shutil
    proj = find_project(a.p)
    s = settings(proj)
    name = os.path.basename(proj).replace("_실사", "")
    plan_path = os.path.join(proj, "기획.md")
    plan = open(plan_path, encoding="utf-8").read() if os.path.exists(plan_path) else ""
    m = re.search(r"조합:\s*(.+)", plan)
    combo = a.combo or (m.group(1).strip() if m else "")
    title = plan.splitlines()[0].lstrip("# ").strip() if plan else name
    who = re.search(r"누구에게:\s*(.+)", plan)
    review = os.path.join(proj, "기획_독자검토.md")
    rv = ""
    if os.path.exists(review):
        lines = [l for l in open(review, encoding="utf-8").read().splitlines() if l.startswith("결과:")]
        rv = lines[0][3:].strip() if lines else ""
    canva = s.get("canva", {})
    final = sorted(os.path.basename(f) for f in glob.glob(os.path.join(proj, "5_최종", "*.*")) if not os.path.basename(f).startswith(("_", "캡션")))
    vids = [f for f in final if f.endswith(".mp4")]
    out = os.path.join(_lib_dir(), "프로젝트", f"{name}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"---\n제목: {title}\n날짜: {name[:10]}\n조합: {combo}\n누구에게: {who.group(1).strip() if who else ''}\n"
                f"장수: {len(final)} (영상 {len(vids)})\n캔바: {canva.get('edit_url', '')}\n완성파일: {proj}/5_최종\n"
                f"독자검토: {rv}\n성과: \n---\n\n## 배운 것\n\n## 성과 기록 (올린 뒤 3일·7일)\n- \n")
    for cand in ("_미리보기.jpg", "_조립미리보기.jpg"):
        prev = os.path.join(proj, "2_소재", cand)
        if os.path.exists(prev):
            shutil.copy(prev, os.path.join(_lib_dir(), "프로젝트", f"{name}.완성미리보기.jpg"))
            break
    else:   # 합성 길에는 2_소재 미리보기가 없다 → 5_최종으로 한 장 모음을 만든다(2026-09-30)
        _final_sheet(proj, os.path.join(_lib_dir(), "프로젝트", f"{name}.완성미리보기.jpg"))
    print(out)
    log(proj, f"project-register → {out}")


def _md_sections(txt):
    """md 본문을 `## 제목` 단위로 잘라 {제목: 본문} — 라이브러리 카드 글을 웹에 그대로 보여 주기 위해."""
    body = re.sub(r"^---\n.*?\n---\n", "", txt, count=1, flags=re.S)
    out, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"##\s+(.+)", line)
        if m:
            cur = re.sub(r"\s*\(.*?\)\s*$", "", m.group(1)).strip()  # "레이아웃 목록 (layout.json)" → "레이아웃 목록"
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items() if "\n".join(v).strip()}


def _ascii_slug(s):
    """썸네일 API가 영문·숫자 파일 이름만 받으므로 한글 이름은 짧은 해시로 바꾼다."""
    import hashlib
    return s if re.fullmatch(r"[A-Za-z0-9_-]+", s) else "h" + hashlib.md5(s.encode()).hexdigest()[:10]


def _supabase_env():
    """콘텐츠 대시보드 저장소의 .env.local에서 Supabase 주소·키를 읽는다. 값은 절대 출력하지 않는다."""
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SERVICE_ROLE")
    if not (url and key):
        repo = cn.load_config().get("content_agent_dir")
        if not repo:
            die("대시보드 올리기 설정이 없습니다(config.json 의 content_agent_dir 또는 팀 설치본 team.json 의 push_url).")
        envf = os.path.join(repo, ".env.local")
        if not os.path.exists(envf):
            die(f"콘텐츠 대시보드 저장소의 .env.local 이 없습니다: {envf}\n(config.json 의 content_agent_dir 로 저장소 위치를 알려 주세요)")
        for line in open(envf, encoding="utf-8"):
            m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$", line)
            if m and not line.strip().startswith("#"):
                v = m.group(2).strip("\"'")
                if m.group(1) == "SUPABASE_URL":
                    url = v
                elif m.group(1) == "SUPABASE_SERVICE_ROLE":
                    key = v
    if not (url and key):
        die(".env.local 에 SUPABASE_URL, SUPABASE_SERVICE_ROLE 이 없습니다")
    return url.rstrip("/"), key


def _sb_req(url, key, path, data=None, method="POST", headers=None):
    h = {"Authorization": f"Bearer {key}", "apikey": key}
    h.update(headers or {})
    req = urllib.request.Request(url + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


class _PushDirect:
    """운영자 컴퓨터: 콘텐츠 대시보드 저장소의 관리자 열쇠로 Supabase에 바로."""
    def __init__(self):
        self.url, self.key = _supabase_env()

    def list(self, search):
        st, body = _sb_req(self.url, self.key, "/storage/v1/object/list/ca-thumbs",
                           json.dumps({"prefix": "", "search": search, "limit": 5000}).encode(), headers={"Content-Type": "application/json"})
        return {x["name"] for x in json.loads(body)} if st == 200 else None

    def upload(self, name, data, ctype):
        st, body = _sb_req(self.url, self.key, f"/storage/v1/object/ca-thumbs/{name}", data, headers={"x-upsert": "true", "Content-Type": ctype})
        return None if st in (200, 201) else f"{st} {body[:120].decode(errors='ignore')}"

    def delete(self, names):
        _sb_req(self.url, self.key, "/storage/v1/object/ca-thumbs", json.dumps({"prefixes": names}).encode(), method="DELETE", headers={"Content-Type": "application/json"})

    def save(self, payload):
        st, body = _sb_req(self.url, self.key, "/rest/v1/ca_app_data", json.dumps({"key": "cardnews_library", "value": payload}, ensure_ascii=False).encode(),
                           headers={"Content-Type": "application/json", "Prefer": "resolution=merge-duplicates,return=minimal"})
        return None if st in (200, 201, 204) else f"{st} {body[:200].decode(errors='ignore')}"


class _PushChannel:
    """팀 컴퓨터(2026-10-26): 대시보드의 올리기 전용 통로(/api/cardnews-push). 열쇠는 팀 .env의 CARDNEWS_PUSH_TOKEN —
    라이브러리 한 칸과 lib_* 그림만 바꿀 수 있다. 관리자 열쇠는 팀 컴퓨터에 두지 않는다."""
    def __init__(self, url, token):
        self.url, self.token = url, token

    def _call(self, body):
        req = urllib.request.Request(self.url, data=json.dumps(body, ensure_ascii=False).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "x-cardnews-token": self.token})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read() or b"{}")
            except ValueError:
                return e.code, {}

    def list(self, search):
        st, j = self._call({"op": "list", "search": search})
        if st == 401:
            die("대시보드 올리기 열쇠가 맞지 않습니다. 운영자에게 열쇠 교체를 부탁해 주세요.")
        return set(j.get("names", [])) if st == 200 else None

    def upload(self, name, data, ctype):
        if len(data) > 3 * 1024 * 1024:
            return "3MB 넘음(웹 미리보기에서 빠짐)"
        st, j = self._call({"op": "upload", "name": name, "data": base64.b64encode(data).decode()})
        return None if st == 200 else f"{st} {j.get('error', '')}"

    def delete(self, names):
        for i in range(0, len(names), 200):
            self._call({"op": "delete", "names": names[i:i + 200]})

    def save(self, payload):
        st, j = self._call({"op": "save", "value": payload})
        return None if st == 200 else f"{st} {j.get('error', '')}"


def _push_backend():
    cfg = cn.load_config()
    cn.load_env()
    if cfg.get("push_url"):
        tok = os.environ.get("CARDNEWS_PUSH_TOKEN")
        if not tok:
            die("대시보드 올리기 열쇠(CARDNEWS_PUSH_TOKEN)가 팀 폴더 .env에 없습니다. 운영자에게 부탁해 주세요.")
        return _PushChannel(cfg["push_url"], tok)
    return _PushDirect()


def _jpg_bytes(path, max_w):
    from io import BytesIO
    im = cn.open_image(path).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)))
    buf = BytesIO()
    im.save(buf, "JPEG", quality=82)
    return buf.getvalue()


def cmd_lib_push(a):
    """라이브러리 → 지금 계정(SIL ws)의 콘텐츠 대시보드. `SIL lib-push`
    카드 md(머리말+본문 절)·프로젝트 md를 ca_app_data['cardnews_library'] 한 덩어리로, 미리보기·원본 이미지는 ca-thumbs 저장소에 `lib_…jpg`로 올린다.
    웹은 보기 전용이라 여기서 올린 것이 정본. 카드를 만들거나 고친 뒤(lib-render 다음) 실행한다. 원본 이미지는 이미 올라간 것은 건너뛴다."""
    lib = _lib_dir()
    be = _push_backend()
    who = cn.load_config().get("user_name", "")
    uploaded = failed = skipped = 0
    used = set()   # 이번에 올렸거나 그대로 둔 파일 이름 — 끝에 나머지 lib_* 를 지운다(옛 이름 찌꺼기 방지)

    def upload(name, path, max_w, always=True):
        nonlocal uploaded, failed, skipped
        used.add(name)
        if not always and name in remote:
            skipped += 1
            return f"thumbs/{name}"
        if name.endswith(".mp4"):   # 프로젝트 완성본 영상 장 — 웹에서 반복 재생하려고 540px h264로 줄여 올린다(피드백)
            import tempfile
            tmp = os.path.join(tempfile.gettempdir(), name)
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf", "scale=540:-2", "-c:v", "libx264", "-crf", "28",
                                "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", tmp])
            if r.returncode != 0 or not os.path.exists(tmp):
                failed += 1
                return None
            data, ctype = open(tmp, "rb").read(), "video/mp4"
        else:
            data, ctype = _jpg_bytes(path, max_w), "image/jpeg"
        err = be.upload(name, data, ctype)
        if not err:
            uploaded += 1
            return f"thumbs/{name}"
        failed += 1
        print(f"  ⚠️ {name}: {err}")
        return None

    # 이미 올라간 원본 이미지 목록 (lib_ref_ 접두)
    remote = set()
    for pre in ("lib_ref_", "lib_proj_"):
        remote |= be.list(pre) or set()

    # 원본 게시물 폴더: _레퍼런스원본/<게시물ID>/ → 링크·계정·이미지들
    originals = {}
    for d in sorted(glob.glob(os.path.join(lib, "_레퍼런스원본", "*"))):
        rid = os.path.basename(d)
        if not os.path.isdir(d) or rid.startswith("_"):
            continue
        note = os.path.join(d, "_원본.md")
        txt = open(note, encoding="utf-8").read() if os.path.exists(note) else ""
        link = re.search(r"https?://\S+", txt)
        acct = re.search(r"계정 이름:\s*(\S+)", txt)
        posted = re.search(r"게시일:\s*(\d{4}-\d{2}-\d{2})", txt)
        imgs = []
        for i, f in enumerate(sorted(glob.glob(os.path.join(d, "insta_*.jpg")) + glob.glob(os.path.join(d, "insta_*.png"))), 1):
            t = upload(f"lib_ref_{_ascii_slug(rid)}_{i:02d}.jpg", f, 480, always=False)
            if t:
                imgs.append(t)
        originals[rid] = {"id": rid, "link": link.group(0).rstrip(")") if link else None,
                          "account": acct.group(1) if acct else None, "postedAt": posted.group(1) if posted else None,
                          "images": imgs, "videos": len(glob.glob(os.path.join(d, "insta_*.mp4")))}

    cards = []
    for kind in LIB_KINDS:
        for cid, name, md, jpg, head in _lib_cards(kind):
            txt = open(md, encoding="utf-8").read()
            secs = _md_sections(txt)
            src = head.get("출처", "")
            refs = []
            for m in re.finditer(r"_레퍼런스원본/([^\s·()]+(?:,\s*[^\s·()]+)*)", src):
                refs += [r.strip() for r in m.group(1).split(",") if r.strip() in originals and r.strip() not in refs]
            # 자체 제작 세트가 '원본'인 카드만: 출처에 "원본 프로젝트/<이름>"이라고 적었을 때. 재제작·사용 기록(쓴프로젝트)은 원본이 아니다(사용자 지적)
            proj_refs = re.findall(r"원본\s+프로젝트/([^\s·(),]+)", src)
            links = [l.rstrip(")·,") for l in re.findall(r"https?://[^\s)]+", src)]
            card = {
                "id": cid, "kind": kind, "name": name, "madeAt": head.get("만든날", ""), "by": head.get("만든이", ""),
                "source": src, "links": links, "refs": refs,
                "projects": [p.strip() for p in re.split(r"[,、]", head.get("쓴프로젝트", "")) if p.strip()],
                "perf": head.get("성과", ""), "canva": head.get("캔바템플릿", ""),
                "type": head.get("유형", ""), "emotion": head.get("감정", ""), "material": head.get("소재", ""),
                "sections": secs, "projectRefs": proj_refs,
            }
            stem = os.path.splitext(md)[0]
            # 그림 파일 — 이름이 곧 정체: 템플릿(자리표시) / 원본표지 / 비교 / 흐름도. 웹 필드 이름도 같은 뜻으로
            if os.path.exists(stem + ".템플릿.jpg"):
                card["template"] = upload(f"lib_{cid}_tpl.jpg", stem + ".템플릿.jpg", 1600)
            tpl_pages = sorted(glob.glob(stem + ".템플릿_[0-9][0-9].jpg"))
            if tpl_pages:
                card["thumb"] = upload(f"lib_{cid}_tpl_01.jpg", tpl_pages[0], 540)
            if os.path.exists(stem + ".원본표지.jpg"):
                card["originalCover"] = upload(f"lib_{cid}_origcover.jpg", stem + ".원본표지.jpg", 720)
            if os.path.exists(stem + ".비교.jpg"):
                card["compare"] = upload(f"lib_{cid}_compare.jpg", stem + ".비교.jpg", 1400)
            if os.path.exists(stem + ".흐름도.jpg"):
                card["flow_img"] = upload(f"lib_{cid}_flow.jpg", stem + ".흐름도.jpg", 1400)
            spec = os.path.splitext(md)[0] + (".flow.json" if kind == "흐름" else ".layout.json")
            if os.path.exists(spec):
                try:
                    sj = json.load(open(spec, encoding="utf-8"))
                    card["pages"] = [p.get("name") or f"{p.get('n')} {p.get('role', '')}".strip() for p in sj.get("pages", [])]
                    if tpl_pages and kind == "스타일":
                        card["templatePages"] = [{"n": i + 1, "name": card["pages"][i] if i < len(card["pages"]) else "", "src": upload(f"lib_{cid}_tpl_{i + 1:02d}.jpg", f, 720)} for i, f in enumerate(tpl_pages)]
                    if kind == "흐름":
                        card["flow"] = [{"n": p.get("n"), "role": p.get("role"), "memo": p.get("memo", ""), "kind": p.get("kind", ""), "weight": p.get("weight", "")} for p in sj.get("pages", [])]
                    else:
                        card["colors"] = sj.get("colors", {})
                        card["font"] = sj.get("font", "")
                except (ValueError, OSError):
                    pass
            cards.append(card)

    projects = []
    for md in sorted(glob.glob(os.path.join(lib, "프로젝트", "*.md")), reverse=True):
        if os.path.basename(md).startswith("_"):
            continue
        txt = open(md, encoding="utf-8").read()
        head = {}
        m = re.match(r"---\n(.*?)\n---", txt, re.S)
        if m:
            for line in m.group(1).splitlines():
                k, _, v = line.partition(":")
                head[k.strip()] = v.strip()
        stem = os.path.splitext(md)[0]
        pname = os.path.basename(stem)
        jpg = stem + ".완성미리보기.jpg" if os.path.exists(stem + ".완성미리보기.jpg") else None
        secs = _md_sections(txt)
        projects.append({
            "name": pname, "title": head.get("제목", pname), "date": head.get("날짜", pname[:10]),
            "combo": head.get("조합", ""), "cards": re.findall(r"[SFH]-\d{3}", head.get("조합", "")),
            "who": head.get("누구에게", ""), "pages": head.get("장수", ""), "canva": head.get("캔바", ""),
            "review": head.get("독자검토", ""), "perf": head.get("성과", ""),
            "learned": secs.get("배운 것", ""), "perfLog": secs.get("성과 기록", ""),
            "cover": upload(f"lib_proj_{_ascii_slug(pname)}_cover.jpg", jpg, 1000) if jpg else None,
            "pages": [],
        })
        # 완성본 장별 파일(5_최종/NN.png|mp4) — 이 컴퓨터에 있을 때만. 영상 장은 mp4 그대로(웹에서 반복 재생)
        final_dir = head.get("완성파일", "")
        if final_dir and os.path.isdir(final_dir):
            slug = _ascii_slug(pname)
            for f in sorted(os.listdir(final_dir)):
                m = re.match(r"(\d{2})\.(png|jpe?g|mp4)$", f, re.I)
                if not m:
                    continue
                n, ext = m.group(1), m.group(2).lower()
                name = f"lib_proj_{slug}_{n}." + ("mp4" if ext == "mp4" else "jpg")
                t = upload(name, os.path.join(final_dir, f), 720, always=False)
                if t:
                    projects[-1]["pages"].append({"n": int(n), "type": "video" if ext == "mp4" else "image", "src": t})

    # 옛 이름 찌꺼기 정리 — 이번 payload 가 가리키지 않는 lib_* 파일은 저장소에서 지운다
    names = be.list("lib_")
    if names is not None:
        stale = [n for n in names if n.startswith("lib_") and n not in used]
        if stale:
            be.delete(stale)
            print(f"옛 이름 파일 {len(stale)}개 정리")
    payload = {
        "updatedAt": dt.datetime.now().isoformat(timespec="seconds"), "pushedBy": who,
        "libraryDir": os.path.relpath(lib, os.path.dirname(os.path.dirname(lib))),  # 팀 드라이브 기준 상대 경로만 (개인 경로 노출 안 함)
        "cards": cards, "projects": projects, "originals": originals,
    }
    err = be.save(payload)
    if err:
        die(f"대시보드 저장 실패: {err}")
    print(f"카드 {len(cards)}장 · 프로젝트 {len(projects)}개 · 원본 게시물 {len(originals)}개 → 대시보드 '카드뉴스 라이브러리' 탭")
    print(f"이미지 {uploaded}장 올림, {skipped}장은 이미 있어 건너뜀" + (f", {failed}장 실패" if failed else ""))


def cmd_check_canva(a):
    """어사이드 브라우저에 캔바가 로그인돼 있는지 확인한다(영상 올리기에 필요)."""
    if not has_aside():
        print("이 컴퓨터에는 어사이드가 없어 확인을 건너뜁니다(영상은 사람이 캔바에 끌어다 놓습니다)")
        return
    env = dict(os.environ, PATH="/opt/homebrew/bin:" + os.path.expanduser("~/.local/bin") + ":" + os.environ.get("PATH", ""))
    js = ("const pg = await openTab('https://www.canva.com/projects'); await sleep(4000);"
          "console.log('URL=' + pg.url()); await closeTab(pg);")
    res = subprocess.run(["aside", "repl", js], capture_output=True, text=True, env=env, timeout=120)
    txt = re.sub(r"\x1b\[[0-9;]*m", "", res.stdout + res.stderr)
    m = re.search(r"URL=(\S+)", txt)
    if not m:
        die("어사이드 브라우저에 연결하지 못했습니다. 어사이드 앱을 켜 주세요: " + txt.strip()[-200:])
    if "/login" in m.group(1):
        print("캔바 로그인 필요")
        sys.exit(2)
    print("캔바 로그인됨")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("-p")
    ap.add_argument("--to")
    ap.add_argument("--slow", action="store_true")
    ap.add_argument("--ratio", default="3:4", choices=list(RATIOS))
    ap.add_argument("--focus", type=float, default=0.5)
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--selector")
    ap.add_argument("--box")
    ap.add_argument("--keep-subs", action="store_true")
    ap.add_argument("--preview")
    ap.add_argument("--by")
    ap.add_argument("--text", action="store_true")
    ap.add_argument("--combo")
    ap.add_argument("--placeholder")
    ap.add_argument("--design")
    ap.add_argument("--hook")
    ap.add_argument("--style")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--fit", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--accent")
    ap.add_argument("--seconds", type=int)
    ap.add_argument("--resolution")
    ap.add_argument("--model")
    ap.add_argument("--noloop", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--solid", type=float, default=0.68)
    ap.add_argument("--strength", type=float, default=0.94)
    ap.add_argument("--left", type=float, default=0.0)
    ap.add_argument("--top", type=float, default=0.0)
    ap.add_argument("--color", default="#0B0B0C")
    a = ap.parse_args()
    fn = globals().get(f"cmd_{a.cmd.replace('-', '_')}")
    if not fn:
        die(f"알 수 없는 명령: {a.cmd}\n{__doc__}")
    fn(a)


if __name__ == "__main__":
    main()
