#!/usr/bin/env python3
"""카드뉴스 스킬 도구 모음.

사용: ~/.config/cardnews/venv/bin/python cn.py <명령> [대상] [-p 프로젝트폴더]
  new "<제목>"          새 카드뉴스 폴더
  status                최근 프로젝트와 진행 단계
  context ["주제 키워드"] [--dir 경로]  계정 파악: 계정 정체성·내 게시물·같은 주제 내 게시물 (1-1단계)
  model                 사용할 최신 이미지 모델
  gen   <번호|all>      AI 배경(클린이미지) 생성 [--extra "추가 지시"]
  draft <번호|all>      클린이미지 위에 글자 얹은 시안 생성 [--extra]
  scenes <번호|all>     내 영상 장면표 (시간 붙은 썸네일 모음) [--file 내소재/x.mov]
  prep  <번호|all>      내 사진·영상을 1080x1350으로 맞춤
  fit   <번호|all>      힉스필드 결과(3_애니/NN_원본.mp4)를 1080x1350으로
  preview <번호|all>    slides.json 수치로 합성 미리보기 + 시안과 나란히 비교
  render  <번호|all>    완성본 5_최종/NN.png|mp4
  edit                  브라우저 편집기 (글자 끌어 옮기기·바로 고치기, 저장하면 완성본 갱신)
  capcut  <번호|all>    CapCut 편집용 프로젝트 생성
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
import tempfile
import time

W, H = 1080, 1350
GEN_SIZE = "1088x1360"          # 4:5, 16의 배수
FALLBACK_SIZE = "1024x1536"     # 사용자 지정 크기를 못 받는 옛 모델용
HOME_DIR = os.path.expanduser("~/.config/cardnews")
CONFIG = os.path.join(HOME_DIR, "config.json")
CURRENT = os.path.join(HOME_DIR, "current")
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIRS = [os.path.join(SKILL_DIR, "assets", "fonts"), os.path.join(HOME_DIR, "fonts"),
             os.path.expanduser("~/Library/Fonts"), "/Library/Fonts"]
WEIGHTS = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"]
# 글꼴 종류: (파일 이름 앞부분, 있는 굵기, GPT 시안에 전할 설명)
FAMILIES = {
    "고딕": ("Pretendard", ["Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"],
             "clean modern Korean sans-serif like Pretendard"),
    "명조": ("NanumMyeongjo", ["Regular", "Bold", "ExtraBold"], "elegant Korean serif (Myeongjo style)"),
    "나눔고딕": ("NanumGothic", ["Regular", "Bold", "ExtraBold"], "classic plain Korean gothic sans-serif"),
    "둥근": ("Jua", ["Regular"], "rounded, soft and friendly bold Korean display type"),
    "손글씨": ("NanumPenScript", ["Regular"], "casual handwritten Korean pen script"),
}
SUBDIRS = ["레퍼런스", "내소재", "1_시안", "2_클린", "3_애니", "4_캡컷", "5_최종"]
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".heic")
HDR_TRANSFERS = ("arib-std-b67", "smpte2084")


# ───────────────────────── 공통 ─────────────────────────

def die(msg: str):
    print(f"오류: {msg}", file=sys.stderr)
    sys.exit(1)


def load_config() -> dict:
    cfg = {"projects_dir": os.path.expanduser("~/Documents/카드뉴스"), "image_model": "",
           "image_quality": "high", "dashboard_dir": "", "photo_tone_ref": False}
    if os.path.exists(CONFIG):
        with open(CONFIG, encoding="utf-8") as f:
            cfg.update(json.load(f))
    cfg["projects_dir"] = os.path.expanduser(cfg["projects_dir"])
    # 계정별 작업 공간: 계정마다 라이브러리·대시보드·계정 이름을 따로 쓸 수 있다(팀 설치본은 team.json 하나).
    # 정하는 순서: 환경변수 CARDNEWS_WS → 지금 프로젝트 설정.json의 workspace → config의 workspace(SIL ws로 바꿈)
    # 팀 설치본(2026-10-26): 스킬 폴더에 team.json이 있으면 그 계정 하나만 쓴다. 라이브러리 위치는 스킬 폴더 기준
    # 상대 경로라, 팀원 컴퓨터마다 구글 드라이브가 걸린 경로(맥 CloudStorage, 윈도우 G: 등)가 달라도 같은 폴더를 찾는다.
    team = _team_config()
    if team:
        cfg["workspaces"] = {team["workspace"]: team}
        cfg["workspace"] = team["workspace"]
    wss = cfg.get("workspaces") or {}
    name = os.environ.get("CARDNEWS_WS") or _project_workspace() or cfg.get("workspace")
    if name in wss:
        cfg.update(wss[name])
        cfg["workspace"] = name
    return cfg


def _team_config() -> dict:
    path = os.path.join(SKILL_DIR, "team.json")
    if not os.path.exists(path):
        return {}
    t = json.load(open(path, encoding="utf-8"))
    for k in ("library_rel", "dashboard_fetch"):
        if t.get(k):
            t[k.replace("_rel", "_dir") if k == "library_rel" else k] = os.path.normpath(os.path.join(SKILL_DIR, t[k]))
    # 2026-10-28: 팀 작업 폴더도 팀 드라이브에(팀원끼리 만드는 중인 세트를 같이 본다). 없으면 각 컴퓨터 ~/Documents/카드뉴스
    if t.get("projects_rel"):
        t["projects_dir"] = os.path.normpath(os.path.join(SKILL_DIR, t["projects_rel"]))
    return t


def team_env_file() -> str | None:
    """팀 설치본이면 팀 폴더 맨 위의 .env (스킬 폴더 → .claude → 팀 폴더). 팀 공용 열쇠(CARDNEWS_PUSH_TOKEN 등)가 들어 있다."""
    if not os.path.exists(os.path.join(SKILL_DIR, "team.json")):
        return None
    d = SKILL_DIR
    for _ in range(4):
        d = os.path.dirname(d)
        if os.path.exists(os.path.join(d, ".env")):
            return os.path.join(d, ".env")
    return None


def open_path(path: str):
    """폴더·파일·주소를 기본 앱으로 연다(맥 open, 윈도우 start, 리눅스 xdg-open).
    CN_NO_OPEN=1 이면 열지 않는다 — 시험할 때 사용자 화면에 창이 뜨지 않게(2026-11-02)."""
    if os.environ.get("CN_NO_OPEN"):
        return
    if sys.platform == "darwin":
        subprocess.run(["open", path])
    elif os.name == "nt":
        os.startfile(path)  # noqa: 윈도우 전용
    else:
        subprocess.run(["xdg-open", path])


def _project_workspace() -> str:
    for ptr in (os.path.join(HOME_DIR, "current_real"), CURRENT):
        try:
            proj = open(ptr, encoding="utf-8").read().strip()
            return json.load(open(os.path.join(proj, "설정.json"), encoding="utf-8")).get("workspace", "")
        except Exception:
            continue
    return ""


def save_config(cfg: dict):
    os.makedirs(HOME_DIR, exist_ok=True)
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def load_env():
    for path in (os.path.join(HOME_DIR, ".env"), team_env_file()):
        if path and os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                if "=" in line and not line.startswith("#"):
                    k, v = line.strip().split("=", 1)
                    os.environ.setdefault(k, v.strip().strip("\"'"))


def run(cmd: list, **kw) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        die(f"{os.path.basename(cmd[0])} 실패\n{r.stderr[-1500:]}")
    return r


def find_project(arg: str | None) -> str:
    if arg:
        p = os.path.abspath(os.path.expanduser(arg))
    elif os.path.exists("진행.md"):
        p = os.getcwd()
    elif os.path.exists(CURRENT):
        p = open(CURRENT, encoding="utf-8").read().strip()
    else:
        cfg = load_config()
        cands = sorted(glob.glob(os.path.join(cfg["projects_dir"], "*/진행.md")), key=os.path.getmtime)
        if not cands:
            die("카드뉴스 프로젝트가 없습니다. 먼저 new로 만드세요.")
        p = os.path.dirname(cands[-1])
    if not os.path.isdir(p):
        die(f"프로젝트 폴더가 없습니다: {p}")
    return p


def load_slides(proj: str) -> dict:
    path = os.path.join(proj, "slides.json")
    if not os.path.exists(path):
        die("slides.json이 없습니다. 2단계 기획을 먼저 확정하세요.")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("style", {})
    return data


def pick(data: dict, target: str) -> list:
    slides = data["slides"]
    if target == "all":
        return slides
    nos = {int(x) for x in target.split(",")}
    chosen = [s for s in slides if s["no"] in nos]
    if not chosen:
        die(f"{target}번 장이 slides.json에 없습니다.")
    return chosen


def nn(s: dict) -> str:
    return f"{s['no']:02d}"


def probe(path: str) -> dict:
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(r.stdout)


def video_info(path: str) -> tuple[float, bool, bool]:
    """(길이, HDR 여부, 소리 여부)"""
    info = probe(path)
    dur = float(info["format"].get("duration", 0))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    hdr = v.get("color_transfer") in HDR_TRANSFERS
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    return dur, hdr, audio


def encode_args(hdr: bool) -> list:
    if hdr:  # 아이폰 HDR은 그대로 유지 (brew ffmpeg에는 톤매핑 필터가 없음)
        return ["-c:v", "hevc_videotoolbox", "-profile:v", "main10", "-pix_fmt", "p010le", "-b:v", "12M",
                "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc",
                "-tag:v", "hvc1"]
    return ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]


def cover_filter(focus: float = 0.5) -> str:
    return (f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*{focus},setsar=1")


def open_image(path: str):
    from PIL import Image
    if path.lower().endswith(".heic"):
        try:  # 윈도우엔 sips가 없다 — pillow-heif가 있으면 그걸로(setup.sh가 설치)
            import pillow_heif
            pillow_heif.register_heif_opener()
        except ImportError:
            tmp = tempfile.mktemp(suffix=".png")
            run(["sips", "-s", "format", "png", path, "--out", tmp])
            path = tmp
    img = Image.open(path)
    try:
        from PIL import ImageOps
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass
    return img.convert("RGB")


def cover(img, focus: float = 0.5):
    from PIL import Image
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    left = (img.width - W) // 2
    top = int((img.height - H) * focus)
    return img.crop((left, top, left + W, top + H))


def first_frame(video: str):
    tmp = tempfile.mktemp(suffix=".png")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-frames:v", "1", tmp])
    return open_image(tmp)


def log_progress(proj: str, line: str):
    with open(os.path.join(proj, "진행.md"), "a", encoding="utf-8") as f:
        f.write(f"- {dt.datetime.now():%m-%d %H:%M} {line}\n")


# ───────────────────────── new / status ─────────────────────────

def cmd_new(a):
    cfg = load_config()
    safe = re.sub(r'[\\/:*?"<>|]', "", a.target).strip().replace(" ", "_")[:40]
    proj = os.path.join(cfg["projects_dir"], f"{dt.date.today():%Y-%m-%d}_{safe}")
    for d in SUBDIRS:
        os.makedirs(os.path.join(proj, d), exist_ok=True)
    prog = os.path.join(proj, "진행.md")
    if not os.path.exists(prog):
        with open(prog, "w", encoding="utf-8") as f:
            f.write(f"# 진행 기록 · {a.target}\n\n- 현재 단계: 1 주제 선정\n- 다음 할 일: 2단계 내용 기획\n\n"
                    "## 결정\n\n## 로그\n")
    with open(CURRENT, "w", encoding="utf-8") as f:
        f.write(proj)
    print(proj)


def cmd_status(a):
    cfg = load_config()
    progs = sorted(glob.glob(os.path.join(cfg["projects_dir"], "*/진행.md")), key=os.path.getmtime, reverse=True)
    if not progs:
        print(f"아직 프로젝트가 없습니다. ({cfg['projects_dir']})")
        return
    cur = open(CURRENT, encoding="utf-8").read().strip() if os.path.exists(CURRENT) else ""
    for p in progs[:8]:
        proj = os.path.dirname(p)
        text = open(p, encoding="utf-8").read()
        stage = re.search(r"현재 단계:\s*(.+)", text)
        mark = " ← 지금" if proj == cur else ""
        done = len(glob.glob(os.path.join(proj, "5_최종", "*")))
        print(f"{os.path.basename(proj)} | {stage.group(1) if stage else '?'} | 완성 {done}장{mark}")
        print(f"   {proj}")


# ───────────────────────── context (대시보드) ─────────────────────────

def find_dashboard(cfg: dict, given: str | None) -> str | None:
    def ok(d):
        return d and os.path.exists(os.path.join(d, "data", "refs.json"))
    if given:
        d = os.path.abspath(os.path.expanduser(given))
        if not ok(d):
            die(f"{d} 안에 data/refs.json이 없습니다. 수집기 폴더(시작.command가 있는 곳)를 알려 주세요.")
        cfg["dashboard_dir"] = d
        save_config(cfg)
        return d
    for d in [cfg.get("dashboard_dir"), os.environ.get("REELS_REFS_DIR")]:
        if ok(d):
            return d
    d = os.getcwd()
    while os.path.dirname(d) != d:   # 맨 위 폴더에서 멈춤(윈도우 드라이브 맨 위 포함)
        if ok(d):
            return d
        d = os.path.dirname(d)
    for base in ["~/Desktop", "~/Documents", "~/Downloads", "~"]:
        base = os.path.expanduser(base)
        try:
            r = subprocess.run(["find", base, "-maxdepth", "4", "-path", "*/data/refs.json",
                                "-not", "-path", "*/Library/*", "-not", "-path", "*/node_modules/*"],
                               capture_output=True, text=True, timeout=20)
        except subprocess.TimeoutExpired:
            continue
        hits = [os.path.dirname(os.path.dirname(x)) for x in r.stdout.split()]
        if hits:
            cfg["dashboard_dir"] = hits[0]
            save_config(cfg)
            return hits[0]
    return None


def jload(path: str, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def cmd_context(a):
    cfg = load_config()
    kw = a.target if a.target and a.target != "all" else ""   # 2026-10-28: 주제 키워드를 주면 같은 주제 내 게시물·레퍼런스도 찾는다(계정 파악 단계)
    if cfg.get("dashboard_fetch"):   # 팀 대시보드(Supabase)를 릴스대본기획의 조회 도구로 읽는다(팀 설치본, 운영자 맥의 팀 계정)
        # 조회 도구는 팀 폴더(계정/·.env가 있는 곳)에서 돌아야 한다 — fetch.sh 기준 네 단계 위(2026-10-28, 다른 폴더에서 열면 실패하던 것)
        root = os.path.normpath(os.path.join(os.path.dirname(cfg["dashboard_fetch"]), "..", "..", "..", ".."))
        for args in (["ctx"], ["my_top", "15"]) + ((["refs", kw],) if kw else ()):
            r = subprocess.run(["bash", cfg["dashboard_fetch"], *args], capture_output=True, text=True, encoding="utf-8", cwd=root)
            print(r.stdout or r.stderr)
        docs = os.path.join(root, "계정", (cfg.get("handle") or "").lstrip("@"))
        have = [d for d in ("프로필.md", "DNA.md", "안티패턴.md", "형식.md", "훅.md") if os.path.exists(os.path.join(docs, d))]
        if have:
            print(f"## 계정 문서 (Claude가 직접 읽는다): {docs}/  " + " · ".join(have))
        print("(내 게시물 하나의 대본·구조: bash " + cfg["dashboard_fetch"] + " card M-###)")
        return
    root = find_dashboard(cfg, a.dir)
    if not root:
        print("콘텐츠 대시보드 폴더를 찾지 못했습니다. 수집기 폴더 위치를 물어보고 context --dir <경로>로 알려 주세요.")
        return
    conf = jload(os.path.join(root, "data", "config.json"), {})
    handle = conf.get("myHandle", "")
    print(f"# 대시보드: {root}\n# 내 계정: @{handle}\n")
    ch = conf.get("channel", {})
    if isinstance(ch, dict):
        for k, v in ch.items():
            print(f"## channel.{k}\n{v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)}\n")
    for doc in ["프로필.md", "DNA.md", "안티패턴.md"]:
        p = os.path.join(root, "계정", handle, doc)
        if os.path.exists(p):
            lines = open(p, encoding="utf-8").read().splitlines()[:80]
            print(f"## 계정 문서 {doc}\n" + "\n".join(lines) + "\n")
    comp = jload(os.path.join(root, "data", "competitors.json"), {})
    mine = comp.get("reels", {}).get(handle, {})
    items = list(mine.values()) if isinstance(mine, dict) else list(mine)
    items.sort(key=lambda x: x.get("views") or 0, reverse=True)
    if items:
        print("## 내 게시물 조회순 상위 15 (무슨 주제를 다뤄 왔는지 파악용)")
        for i, r in enumerate(items[:15], 1):
            cap = (r.get("caption") or "").replace("\n", " ")[:90]
            print(f"M-{i:03d} | 조회 {r.get('views', 0):,} | {cap}")
        print()
    if kw and items:
        words = [w for w in kw.split() if w]
        hits = [r for r in items if any(w in (r.get("caption") or "") for w in words)]
        print(f"## 같은 주제 내 게시물 ('{kw}' 캡션 검색, {len(hits)}건 중 조회순 10)")
        for r in hits[:10]:
            cap = (r.get("caption") or "").replace("\n", " ")[:120]
            print(f"- 조회 {r.get('views', 0):,} | {cap}")
        print()
    refs = [r for r in jload(os.path.join(root, "data", "refs.json"), []) if not r.get("hidden")]
    refs.sort(key=lambda x: x.get("views") or 0, reverse=True)
    print(f"## 레퍼런스 카드 {len(refs)}개 중 조회 상위 15")
    for r in refs[:15]:
        an = r.get("analysis") or {}
        cp = an.get("차용포인트", "")
        cp = " / ".join(cp) if isinstance(cp, list) else str(cp)
        print(f"{r.get('id')} | @{r.get('account')} | 조회 {r.get('views', 0):,}\n"
              f"  주제: {an.get('주제', '')}\n  후킹: {str(an.get('후킹', ''))[:160]}\n  차용: {cp[:160]}")


# ───────────────────────── 이미지 생성 (OpenAI) ─────────────────────────

def client():
    load_env()
    if not os.environ.get("OPENAI_API_KEY"):
        die("OpenAI API 키가 없습니다. 터미널 앱에서 setup.sh key를 실행해 주세요.")
    from openai import OpenAI
    return OpenAI()


def latest_model(c, cfg: dict) -> str:
    if cfg.get("image_model"):
        return cfg["image_model"]
    ids = [m.id for m in c.models.list() if m.id.startswith("gpt-image")]
    pref = {"sunburst": 0, None: 1, "flare": 2, "mini": 3}
    best = None
    for i in ids:
        if re.search(r"-\d{4}-\d{2}-\d{2}$", i):
            continue
        m = re.match(r"gpt-image-(\d+(?:\.\d+)?)(?:-(.+))?$", i)
        if not m:
            continue
        key = (float(m.group(1)), -pref.get(m.group(2), 4))
        if best is None or key > best[0]:
            best = (key, i)
    if not best:
        die("사용할 수 있는 gpt-image 모델이 없습니다. OpenAI 계정의 조직 인증 여부를 확인하세요.")
    return best[1]


def call_image(c, cfg: dict, prompt: str, refs: list, out: str, fidelity: bool = False):
    model = latest_model(c, cfg)
    quality = cfg.get("image_quality", "high")
    for size in (GEN_SIZE, FALLBACK_SIZE):
        kw = dict(model=model, prompt=prompt, size=size, quality=quality)
        try:
            if refs:
                files = [open(p, "rb") for p in refs]
                extra = {"input_fidelity": "high"} if fidelity else {}
                try:
                    res = c.images.edit(image=files, **kw, **extra)
                except Exception as e:
                    if extra and "input_fidelity" in str(e):
                        res = c.images.edit(image=[open(p, "rb") for p in refs], **kw)
                    else:
                        raise
            else:
                res = c.images.generate(**kw)
            break
        except Exception as e:
            if size == GEN_SIZE and "size" in str(e).lower():
                continue
            die(f"이미지 생성 실패 ({model}): {e}")
    from PIL import Image
    import io
    img = Image.open(io.BytesIO(base64.b64decode(res.data[0].b64_json))).convert("RGB")
    cover(img).save(out)
    print(f"{out}  ({model}, {quality})")


AREA = {"top": "top third", "middle": "center band", "bottom": "bottom third"}


def ref_images(proj: str, data: dict, s: dict) -> list:
    # 디자인 레퍼런스 이미지는 GPT에 넣지 않는다. 넣으면 소재·배치·무늬까지 베낀다.
    # 레퍼런스는 Claude가 보고 스타일 원리만 디자인.md에 글로 옮긴다. 1장 확정 뒤에는 우리 1장이 톤 기준이다.
    refs = []
    if load_config().get("send_design_refs"):
        refs = sorted(p for p in glob.glob(os.path.join(proj, "레퍼런스", "*")) if p.lower().endswith(IMG_EXT))[:4]
        refs = [p for p in refs if not p.lower().endswith(".heic")]
    # 톤 기준은 그림자를 입히기 전 그림(01_원그림.png)이 있으면 그것. 그림자 입힌 그림을 보내면 아래가 검게 따라 나온다
    first = next((p for p in (os.path.join(proj, "2_클린", "01_원그림.png"), os.path.join(proj, "2_클린", "01_클린.png"))
                  if os.path.exists(p)), "")
    if s["no"] != 1 and first:
        refs.insert(0, first)
    if not load_config().get("photo_tone_ref"):  # 기본은 내 사진을 외부로 보내지 않음
        return refs
    for o in data["slides"]:  # 실사 장의 톤을 맞추기 위한 참고
        p = os.path.join(proj, "2_클린", f"{nn(o)}_클린.png")
        if o["bg"].get("source") == "photo" and os.path.exists(p) and len(refs) < 6:
            refs.append(p)
    return refs


def cmd_gen(a):
    proj, cfg = find_project(a.p), load_config()
    data = load_slides(proj)
    c = None
    for s in pick(data, a.target):
        if s["bg"].get("source", "ai") != "ai":
            print(f"{nn(s)}: 실사 소재 장이라 건너뜀 (prep 사용)")
            continue
        c = c or client()
        refs = ref_images(proj, data, s)
        # 사용자 승인 "캐릭터를 장마다 같게": slides.json "character"(우리가 만든 그림, `SIL character`)를 첫 참고 그림으로 넘긴다.
        # 레퍼런스 게시물이 아니라 우리 그림이라 베끼기 금지 원칙과 부딪히지 않는다
        char = os.path.join(proj, data.get("character") or "")
        char = char if data.get("character") and os.path.exists(char) else ""
        if char:
            refs = [char] + [r for r in refs if os.path.abspath(r) != os.path.abspath(char)][:2]
        prompt = (
            "Background image for an Instagram carousel card, portrait 4:5.\n"
            f"Look & feel: {data.get('design_prompt', '')}\n"
            f"Scene: {s['bg'].get('prompt', '')}\n"
            f"Keep the {AREA.get(s.get('text_area', 'bottom'), 'bottom third')} calm, uncluttered and low-detail "
            "so headline text can be placed there later.\n"
            "No text, letters, numbers, logos or watermarks anywhere in the image."
        )
        if char:
            prompt = ("The FIRST attached image shows our recurring mascot character. Draw this exact same character in the new scene: "
                      "same body shape and silhouette, same number and shape of rays or limbs, same color and material, same eyes, "
                      "same proportions. Change only its pose and what it is doing. "
                      "Do not copy that image's background, props, camera angle or composition.\n"
                      + ("Use any other attached image only as a style reference (palette, lighting, texture, mood); "
                         "do not copy its layout.\n" if len(refs) > 1 else "")) + prompt
        elif refs:
            prompt = ("Use the attached images only as style references (palette, lighting, texture, mood). "
                      "Do not copy their subjects, layout or any text.\n") + prompt
        if a.extra:
            prompt += f"\nAdditional direction: {a.extra}"
        call_image(c, cfg, prompt, refs, os.path.join(proj, "2_클린", f"{nn(s)}_클린.png"), fidelity=bool(char))
    log_progress(proj, f"gen {a.target}")


def describe_texts(s: dict, style: dict) -> str:
    rows = []
    for i, t in enumerate(s.get("texts", []), 1):
        size = t.get("size", 64)
        kind = "large headline" if size >= 80 else "body text"
        rows.append(
            f'{i}. "{t["text"].replace(chr(10), " / ")}" — {kind}, {t.get("weight", style.get("font", "Bold"))} weight, '
            f'color {t.get("color", style.get("text_color", "#FFFFFF"))}, {t.get("align", "left")}-aligned, '
            f'starting about {round(t.get("x", 0.06) * 100)}% from the left and {round(t.get("y", 0.6) * 100)}% from the top')
    return "\n".join(rows)


def cmd_draft(a):
    proj, cfg = find_project(a.p), load_config()
    data = load_slides(proj)
    style = data["style"]
    c = None
    for s in pick(data, a.target):
        png = os.path.join(proj, "2_클린", f"{nn(s)}_클린.png")
        if s["bg"].get("source", "ai") != "ai":
            # 실사 장은 외부로 보내지 않고 얼굴도 바뀌면 안 되므로 로컬 합성으로 시안을 만든다
            build_preview(proj, data, s, os.path.join(proj, "1_시안", f"{nn(s)}_시안.png"))
            continue
        if not os.path.exists(png):
            print(f"{nn(s)}: 클린이미지가 없어 건너뜀 (gen 먼저)")
            continue
        base = png
        c = c or client()
        prompt = (
            "Add Korean typography to this image for an Instagram card-news slide. Keep the photo/illustration "
            "itself exactly as it is — same composition, colors and details. Only add the text below.\n"
            f"{describe_texts(s, style)}\n"
            f"Words inside [square brackets] are highlighted in {style.get('accent_color', '#FFD54A')}: color every "
            "character of the bracketed phrase and nothing else in that line; do not draw the brackets. "
            "' / ' means a line break.\n"
            "Keep all text exactly where described and never let it overlap the illustrated object.\n"
            f"Typeface: {FAMILIES.get(style.get('family', '고딕'), FAMILIES['고딕'])[2]}. "
            + ("Soft drop shadow for legibility. " if style.get("shadow", True) else "")
            + "Spell every Korean character exactly as given."
        )
        if a.extra:
            prompt += f"\nAdditional direction: {a.extra}"
        call_image(c, cfg, prompt, [base], os.path.join(proj, "1_시안", f"{nn(s)}_시안.png"), fidelity=True)
    log_progress(proj, f"draft {a.target}")


# ───────────────────────── 실사 소재 / 애니 맞춤 ─────────────────────────

def cmd_prep(a):
    proj = find_project(a.p)
    data = load_slides(proj)
    for s in pick(data, a.target):
        bg = s["bg"]
        src = bg.get("source", "ai")
        if src == "ai":
            continue
        f = os.path.join(proj, bg["file"])
        if not os.path.exists(f):
            die(f"{nn(s)}장 소재 파일이 없습니다: {f}")
        focus = float(bg.get("focus", 0.5))
        if src == "photo":
            out = os.path.join(proj, "2_클린", f"{nn(s)}_클린.png")
            cover(open_image(f), focus).save(out)
        else:
            out = os.path.join(proj, "2_클린", f"{nn(s)}_클린.mp4")
            _, hdr, audio = video_info(f)
            start = float(bg.get("start", 0))
            end = bg.get("end")
            dur = float(end) - start if end is not None else float(s.get("duration", 5))
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-t", f"{dur:.3f}", "-i", f,
                   "-vf", cover_filter(focus) + ",fps=30", *encode_args(hdr)]
            cmd += ["-c:a", "aac", "-b:a", "192k"] if (audio and bg.get("audio")) else ["-an"]
            run(cmd + ["-movflags", "+faststart", out])
        print(out)
    log_progress(proj, f"prep {a.target}")


def contact_sheet(video: str, out_prefix: str, cols: int = 6, per_sheet: int = 36) -> list:
    """영상에서 일정 간격으로 장면을 뽑아 시간표가 붙은 장면표 png를 만든다."""
    from PIL import Image, ImageDraw
    dur = video_info(video)[0]
    step = max(0.5, round(dur / 72, 1)) if dur > 36 else 0.5
    tmp = tempfile.mkdtemp()
    run(["ffmpeg", "-loglevel", "error", "-i", video, "-vf", f"fps=1/{step},scale=240:-2",
         os.path.join(tmp, "f_%05d.jpg")])
    frames = sorted(glob.glob(os.path.join(tmp, "f_*.jpg")))
    fnt = font_for("Bold", 22)
    sheets = []
    for k in range(0, len(frames), per_sheet):
        chunk = frames[k:k + per_sheet]
        tw, th = Image.open(chunk[0]).size
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (tw + 6) + 6, rows * (th + 6) + 6), "white")
        d = ImageDraw.Draw(sheet)
        for i, fp in enumerate(chunk):
            x, y = 6 + (i % cols) * (tw + 6), 6 + (i // cols) * (th + 6)
            sheet.paste(Image.open(fp), (x, y))
            t = (k + i) * step
            label = f"{int(t // 60)}:{t % 60:04.1f}"
            d.rectangle([x, y, x + fnt.getlength(label) + 10, y + 28], fill=(0, 0, 0))
            d.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 0))
        out = f"{out_prefix}_{len(sheets) + 1}.png"
        sheet.save(out)
        sheets.append(out)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"# {os.path.basename(video)} · 길이 {dur:.1f}초 · {step}초 간격")
    return sheets


def cmd_scenes(a):
    proj = find_project(a.p)
    if a.file:  # 기획 전에 통파일만 먼저 훑어볼 때
        f = os.path.join(proj, a.file) if not os.path.isabs(a.file) else a.file
        base = os.path.splitext(os.path.basename(f))[0]
        for p in contact_sheet(f, os.path.join(proj, "내소재", f"{base}_장면표")):
            print(p)
        return
    data = load_slides(proj)
    for s in pick(data, a.target):
        if s["bg"].get("source") != "video":
            continue
        f = os.path.join(proj, s["bg"]["file"])
        for p in contact_sheet(f, os.path.join(proj, "내소재", f"{nn(s)}_장면표")):
            print(p)


def cmd_fit(a):
    proj = find_project(a.p)
    data = load_slides(proj)
    for s in pick(data, a.target):
        raw = os.path.join(proj, "3_애니", f"{nn(s)}_원본.mp4")
        if not os.path.exists(raw):
            print(f"{nn(s)}: 3_애니/{nn(s)}_원본.mp4 없음, 건너뜀")
            continue
        out = os.path.join(proj, "3_애니", f"{nn(s)}_애니.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-vf", cover_filter(0.5) + ",fps=30",
             *encode_args(False), "-an", "-movflags", "+faststart", out])
        print(out)
    log_progress(proj, f"fit {a.target}")


# ───────────────────────── 글자 합성 ─────────────────────────

_fonts: dict = {}


def nearest_weight(weight: str, have: list) -> str:
    want = WEIGHTS.index(weight) if weight in WEIGHTS else WEIGHTS.index("Bold")
    return min(have, key=lambda w: abs(WEIGHTS.index(w) - want))


def font_for(weight: str, size: int, family: str = "고딕"):
    from PIL import ImageFont
    key = (family, weight, size)
    if key not in _fonts:
        path = weight if os.path.exists(os.path.expanduser(weight)) else None
        if not path:
            prefix, have, _ = FAMILIES.get(family, FAMILIES["고딕"])
            name = f"{prefix}-{nearest_weight(weight, have)}"
            for d in FONT_DIRS:
                for ext in ("otf", "ttf"):
                    p = os.path.join(d, f"{name}.{ext}")
                    if os.path.exists(p) and not path:
                        path = p
            if not path:
                die(f"글꼴 {name}을 찾지 못했습니다. 스킬 폴더 assets/fonts를 확인하세요.")
        _fonts[key] = ImageFont.truetype(os.path.expanduser(path), size)
    return _fonts[key]


def hex_rgba(h: str, alpha: int = 255) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def split_runs(line: str) -> list:
    """'아내가 [출산]하던 날' → [('아내가 ', False), ('출산', True), ('하던 날', False)]"""
    return [(p.strip("[]"), p.startswith("[")) for p in re.split(r"(\[[^\]]*\])", line) if p]


def block_box(t: dict, style: dict) -> tuple:
    """글자 덩어리의 (왼쪽, 위, 폭, 높이) px"""
    size = int(t.get("size", 64))
    fnt = font_for(t.get("weight", style.get("font", "Bold")), size, t.get("family", style.get("family", "고딕")))
    lines = t["text"].split("\n")
    lh = size * float(t.get("line_gap", 1.3))
    widths = [sum(fnt.getlength(r) for r, _ in split_runs(l)) for l in lines]
    bw, bh = max(widths or [0]), lh * (len(lines) - 1) + size
    x = t.get("x", 0.06) * W
    align = t.get("align", "left")
    left = x - bw / 2 if align == "center" else (x - bw if align == "right" else x)
    return left, t.get("y", 0.6) * H, bw, bh, widths, lh, fnt


_ink_cache: dict = {}


def ink_texture(layer, amount: float = 1.0):
    """종이에 찍힌 인쇄 글자처럼: 가장자리 잉크 번짐 + 잉크가 덜 묻은 얼룩. 글자 모양·색은 그대로 둔다."""
    from PIL import Image, ImageChops, ImageFilter
    r, g, b, a = layer.split()
    bleed = a.filter(ImageFilter.GaussianBlur(0.7 * amount)).point(lambda v: min(255, int(v * 1.2)))
    a = ImageChops.lighter(a, bleed)
    # 큰 얼룩(잉크 농도 차이)은 옅게, 잔 점(빠진 잉크)은 드물게 — 가까이 봐야 보이는 정도.
    # 무늬는 한 번만 만들어 재사용한다. 편집기에서 다시 그릴 때마다 질감이 바뀌어 깜빡이지 않게.
    if amount not in _ink_cache:
        blot = Image.effect_noise((W // 8, H // 8), 70).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4))
        grain = Image.effect_noise((W, H), 100).filter(ImageFilter.GaussianBlur(0.6))
        _ink_cache[amount] = ImageChops.multiply(
            blot.point(lambda v: 255 - int(max(0, 128 - v) * 0.35 * amount)),
            grain.point(lambda v: 255 if v > 38 else int(255 - 110 * amount)))
    a = ImageChops.multiply(a, _ink_cache[amount])
    return Image.merge("RGBA", (r, g, b, a))


def text_layer(s: dict, style: dict):
    from PIL import Image, ImageDraw, ImageFilter
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(shadow)
    stroke = int(style.get("stroke", 0))
    for t in s.get("texts", []):
        left, top, bw, _, widths, lh, fnt = block_box(t, style)
        color = hex_rgba(t.get("color", style.get("text_color", "#FFFFFF")))
        accent = hex_rgba(t.get("accent_color", style.get("accent_color", "#FFD54A")))
        align = t.get("align", "left")
        for i, line in enumerate(t["text"].split("\n")):
            lw = widths[i]
            x = left + (bw - lw) / 2 if align == "center" else (left + bw - lw if align == "right" else left)
            y = top + i * lh
            for text, hl in split_runs(line):
                kw = dict(font=fnt, stroke_width=stroke, stroke_fill=(0, 0, 0, 255)) if stroke else dict(font=fnt)
                ds.text((x, y + max(2, fnt.size // 22)), text, fill=(0, 0, 0, 170), **kw)
                d.text((x, y), text, fill=accent if hl else color, **kw)
                x += fnt.getlength(text)
    if style.get("ink"):
        layer = ink_texture(layer, float(style.get("ink_amount", 1.0)))
    if style.get("shadow", True):
        shadow = shadow.filter(ImageFilter.GaussianBlur(max(3, int(style.get("shadow_blur", 8)))))
        shadow.alpha_composite(layer)
        return shadow
    return layer


def background_for(proj: str, s: dict) -> tuple[str, str]:
    """('png'|'mp4', 경로) — 애니 > 실사 영상 > 클린 png"""
    ani = os.path.join(proj, "3_애니", f"{nn(s)}_애니.mp4")
    mp4 = os.path.join(proj, "2_클린", f"{nn(s)}_클린.mp4")
    png = os.path.join(proj, "2_클린", f"{nn(s)}_클린.png")
    if s.get("motion", {}).get("use") and os.path.exists(ani):
        return "mp4", ani
    if os.path.exists(mp4):
        return "mp4", mp4
    if os.path.exists(png):
        return "png", png
    return "", ""


MARGIN = 40  # 캔버스 가장자리 여백(px). 인스타 프로필 격자는 4:5를 3:4로 양옆 약 34px씩 자른다


def check_overflow(s: dict, style: dict):
    for t in s.get("texts", []):
        left, top, bw, bh, *_ = block_box(t, style)
        if left < MARGIN or left + bw > W - MARGIN or top < MARGIN or top + bh > H - MARGIN:
            first = t["text"].split("\n")[0][:12]
            print(f"  경고 {nn(s)}장 '{first}…': 글자가 화면 밖이나 가장자리에 닿습니다. "
                  f"size를 줄이거나 줄을 나누세요 (폭 {int(bw)}px, 위치 {int(left)},{int(top)})")


def placeholder(s: dict):
    """실사 소재가 아직 없을 때 그 자리를 표시하는 홀더"""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), (58, 58, 62))
    d = ImageDraw.Draw(img)
    for x in range(40, W - 40, 36):  # 점선 테두리
        d.line([(x, 40), (x + 18, 40)], fill=(150, 150, 155), width=4)
        d.line([(x, H - 40), (x + 18, H - 40)], fill=(150, 150, 155), width=4)
    for y in range(40, H - 40, 36):
        d.line([(40, y), (40, y + 18)], fill=(150, 150, 155), width=4)
        d.line([(W - 40, y), (W - 40, y + 18)], fill=(150, 150, 155), width=4)
    bg = s["bg"]
    kind = "내 영상" if bg.get("source") == "video" else "내 사진"
    lines = [f"{kind} 자리", bg.get("desc") or os.path.basename(bg.get("file", "")) or ""]
    y = H * 0.40
    for i, line in enumerate(l for l in lines if l):
        f = font_for("Bold" if i == 0 else "Regular", 56 if i == 0 else 38)
        d.text(((W - f.getlength(line)) / 2, y), line, font=f, fill=(200, 200, 205))
        y += 80
    return img


def build_preview(proj: str, data: dict, s: dict, out: str) -> bool:
    kind, bg = background_for(proj, s)
    if not kind and s["bg"].get("source", "ai") == "ai":
        print(f"{nn(s)}: 배경 없음, 건너뜀 (gen 먼저)")
        return False
    if not kind:
        base = placeholder(s).convert("RGBA")
        print(f"{nn(s)}: 실사 소재가 아직 없어 홀더로 시안을 만듭니다")
    else:
        base = (first_frame(bg) if kind == "mp4" else open_image(bg)).convert("RGBA")
    base.alpha_composite(text_layer(s, data["style"]))
    base.convert("RGB").save(out)
    check_overflow(s, data["style"])
    print(out)
    return True


def cmd_preview(a):
    from PIL import Image
    proj = find_project(a.p)
    data = load_slides(proj)
    for s in pick(data, a.target):
        out = os.path.join(proj, "1_시안", f"{nn(s)}_미리보기.png")
        if not build_preview(proj, data, s, out):
            continue
        base = open_image(out)
        draft = os.path.join(proj, "1_시안", f"{nn(s)}_시안.png")
        if os.path.exists(draft) and s["bg"].get("source", "ai") == "ai":
            pair = Image.new("RGB", (W * 2 + 20, H), "white")
            pair.paste(open_image(draft).resize((W, H)), (0, 0))
            pair.paste(base.convert("RGB"), (W + 20, 0))
            pair.save(os.path.join(proj, "1_시안", f"{nn(s)}_비교.png"))


def cmd_render(a):
    proj = find_project(a.p)
    data = load_slides(proj)
    outdir = os.path.join(proj, "5_최종")
    for s in pick(data, a.target):
        kind, bg = background_for(proj, s)
        if not kind:
            print(f"{nn(s)}: 배경 없음, 건너뜀")
            continue
        for old in glob.glob(os.path.join(outdir, f"{nn(s)}.*")):
            os.remove(old)
        check_overflow(s, data["style"])
        layer = text_layer(s, data["style"])
        if kind == "png":
            base = open_image(bg).convert("RGBA")
            base.alpha_composite(layer)
            out = os.path.join(outdir, f"{nn(s)}.png")
            base.convert("RGB").save(out)
        else:
            lp = os.path.join(proj, "4_캡컷", f"{nn(s)}_글자.png")
            layer.save(lp)
            _, hdr, audio = video_info(bg)
            out = os.path.join(outdir, f"{nn(s)}.mp4")
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", bg, "-i", lp,
                   "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto[v]", "-map", "[v]", *encode_args(hdr)]
            cmd += ["-map", "0:a", "-c:a", "aac", "-b:a", "192k"] if audio else ["-an"]
            run(cmd + ["-movflags", "+faststart", out])
        print(out)
    log_progress(proj, f"render {a.target}")


def cmd_edit(a):
    """브라우저 편집기: 글자를 끌어 옮기고 바로 고친다. 저장하면 slides.json과 5_최종이 갱신된다."""
    import editor
    editor.serve(find_project(a.p))


# ───────────────────────── CapCut ─────────────────────────

def capcut_store() -> str:
    if os.environ.get("CAPCUT_DRAFT_DIR"):
        return os.environ["CAPCUT_DRAFT_DIR"]
    r = subprocess.run(["capcut", "doctor"], capture_output=True, text=True)
    try:
        for c in json.loads(r.stdout)["checks"]:
            if c["name"] == "draft-dir" and c["status"] == "ok" and "CapCut" in c["detail"]:
                return re.search(r"\((/.+)\)", c["detail"]).group(1)
    except Exception:
        pass
    die("CapCut 프로젝트 폴더를 찾지 못했습니다. CapCut 앱을 한 번 열고 새 프로젝트를 만든 뒤 다시 시도하세요.")


def quit_capcut():
    if os.name == "nt":
        if "CapCut.exe" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout:
            die("CapCut 앱이 켜져 있습니다. 앱을 닫고 다시 실행해 주세요.")
        return
    if subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0:
        print("CapCut 앱이 켜져 있어 종료합니다.")
        subprocess.run(["osascript", "-e", 'tell application "CapCut" to quit'])
        for _ in range(20):
            time.sleep(0.5)
            if subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode != 0:
                return
        die("CapCut 앱이 종료되지 않았습니다. 앱을 직접 닫고 다시 실행해 주세요.")


def cmd_capcut(a):
    proj = find_project(a.p)
    data = load_slides(proj)
    style = data["style"]
    quit_capcut()
    store = capcut_store()
    title = re.sub(r"[^\w가-힣]+", "_", data.get("title", os.path.basename(proj)))[:30]
    names = []
    for s in pick(data, a.target):
        kind, bg = background_for(proj, s)
        if not kind:
            print(f"{nn(s)}: 배경 없음, 건너뜀")
            continue
        dur = video_info(bg)[0] if kind == "mp4" else float(s.get("duration", 5))
        spec_dir = os.path.join(proj, "4_캡컷")
        items = []
        for i, t in enumerate(s.get("texts", [])):
            left, top, bw, bh, *_ = block_box(t, style)
            cx, cy = left + bw / 2, top + bh / 2
            items.append({
                "ref": f"t{i}", "text": re.sub(r"[\[\]]", "", t["text"]), "start": 0, "duration": round(dur, 3),
                "fontSize": round(int(t.get("size", 64)) / 6.5, 1),
                "color": t.get("color", style.get("text_color", "#FFFFFF")),
                "x": round((cx - W / 2) / (W / 2), 4), "y": round(-(cy - H / 2) / (H / 2), 4),
            })
        spec = {
            "name": f"카드뉴스_{title}_{nn(s)}", "width": W, "height": H, "fps": 30,
            "tracks": [
                {"type": "video", "items": [{"path": os.path.relpath(bg, spec_dir), "start": 0,
                                             "duration": round(dur, 3), "type": "photo" if kind == "png" else "video"}]},
                *[{"type": "text", "name": f"글자{i + 1}", "items": [it]} for i, it in enumerate(items)],  # 같은 트랙에 겹치면 CapCut이 거부
            ],
            "operations": [{"op": "text-style", "target": it["ref"], "style": {"shadow": True}}
                           for it in items] if style.get("shadow", True) else [],
        }
        sp = os.path.join(spec_dir, f"{nn(s)}_spec.json")
        with open(sp, "w", encoding="utf-8") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)
        dest = os.path.join(store, spec["name"])
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        run(["capcut", "compile", sp, "--out", dest])
        run(["capcut", "register", dest, "--apply"])
        names.append(spec["name"])
        print(f"{nn(s)} → CapCut 프로젝트 '{spec['name']}'")
    with open(os.path.join(proj, "4_캡컷", "프로젝트목록.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(names) + "\n")
    log_progress(proj, f"capcut {a.target}")


# ───────────────────────── main ─────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd")
    ap.add_argument("target", nargs="?", default="all")
    ap.add_argument("-p", help="프로젝트 폴더 (생략하면 현재 프로젝트)")
    ap.add_argument("--extra", help="이미지 생성에 덧붙일 지시")
    ap.add_argument("--dir", help="콘텐츠 대시보드(수집기) 폴더")
    ap.add_argument("--file", help="scenes: 기획 전 통파일 하나를 훑을 때 그 파일")
    a = ap.parse_args()
    if a.cmd == "model":
        print(latest_model(client(), load_config()))
        return
    fn = globals().get(f"cmd_{a.cmd}")
    if not fn:
        die(f"알 수 없는 명령: {a.cmd}\n{__doc__}")
    fn(a)


if __name__ == "__main__":
    main()
