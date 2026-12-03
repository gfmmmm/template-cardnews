"""카드뉴스 브라우저 편집기 서버.

`cn.py edit`가 띄운다. 화면의 그림은 완성본과 같은 합성 함수(cn.text_layer)로 그리므로
편집기에서 보이는 모양이 그대로 5_최종에 나온다.
"""
from __future__ import annotations

import base64
import io
import json
import os
import shutil
import socket
import subprocess
import threading
import types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cn

HERE = os.path.dirname(os.path.abspath(__file__))
_bg_cache: dict = {}


def _background(proj: str, s: dict):
    kind, bg = cn.background_for(proj, s)
    key = (bg, os.path.getmtime(bg)) if bg else ("holder", s["no"])
    if key not in _bg_cache:
        if not kind:
            img = cn.placeholder(s)
        else:
            img = cn.first_frame(bg) if kind == "mp4" else cn.open_image(bg)
        _bg_cache[key] = img.convert("RGBA")
    return _bg_cache[key]


def render_slide(proj: str, s: dict, style: dict, width: int = 720) -> dict:
    base = _background(proj, s).copy()
    base.alpha_composite(cn.text_layer(s, style))
    img = base.convert("RGB").resize((width, int(width * cn.H / cn.W)))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    boxes = []
    for t in s.get("texts", []):
        left, top, bw, bh, *_ = cn.block_box(t, style)
        boxes.append([left, top, bw, bh])
    return {"img": base64.b64encode(buf.getvalue()).decode(), "boxes": boxes}


def free_port(start: int = 8765) -> int:
    for p in range(start, start + 50):
        with socket.socket() as sk:
            if sk.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise RuntimeError("빈 포트를 찾지 못했습니다")


def serve(proj: str):
    path = os.path.join(proj, "slides.json")
    families = {k: v[1] for k, v in cn.FAMILIES.items()}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code: int, body: bytes, ctype: str):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                with open(os.path.join(HERE, "editor.html"), "rb") as f:
                    self._send(200, f.read(), "text/html; charset=utf-8")
            elif self.path == "/api/state":
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                self._json({"data": data, "families": families, "W": cn.W, "H": cn.H,
                            "project": os.path.basename(proj)})
            else:
                self._send(404, b"not found", "text/plain")

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            try:
                if self.path == "/api/preview":
                    self._json(render_slide(proj, body["slide"], body["style"], int(body.get("width", 720))))
                elif self.path == "/api/save":
                    shutil.copy(path, path + ".bak")  # 직전 저장본 하나는 남겨 둔다
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(body["data"], f, ensure_ascii=False, indent=2)
                    out = io.StringIO()
                    import contextlib
                    with contextlib.redirect_stdout(out):
                        cn.cmd_render(types.SimpleNamespace(p=proj, target="all"))
                    warns = [l.strip() for l in out.getvalue().splitlines() if "경고" in l]
                    self._json({"ok": True, "warnings": warns})
                elif self.path == "/api/open-final":
                    cn.open_path(os.path.join(proj, "5_최종"))
                    self._json({"ok": True})
                elif self.path == "/api/quit":
                    self._json({"ok": True})
                    threading.Thread(target=server.shutdown, daemon=True).start()
                else:
                    self._send(404, b"not found", "text/plain")
            except Exception as e:  # 편집 중 오류는 화면에 보여 주고 서버는 계속 띄워 둔다
                self._json({"error": str(e)}, 500)

    port = free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"편집기: {url}  (창을 닫거나 '편집 끝'을 누르면 종료)", flush=True)
    cn.open_path(url)
    server.serve_forever()
    print("편집기를 닫았습니다.")
