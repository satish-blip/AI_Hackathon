#!/usr/bin/env python3
"""Zero-dependency HTTP & JSON API Server for the Actuarial Skill-RAG Studio (View B).

Serves:
  - GET  /                         -> static/index.html
  - GET  /static/*                 -> CSS / JS assets
  - GET  /sample_outputs/*         -> Downloadable formula-driven .xlsx and .html files
  - GET  /docs/*                   -> Pipeline Architecture PDF
  - GET  /api/logs                 -> Recent queries.jsonl audit records
  - POST /api/evaluate             -> Live two-method RAG evaluation for any user query
"""

from __future__ import annotations

import argparse
import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from generate_sample_outputs import main as ensure_samples
from ingest import INDEX_OUT_PATH, build_index
from rag_engine import SkillRAGEngine

APP_DIR = Path(__file__).resolve().parent
PREWORK_DIR = APP_DIR.parent
STATIC_DIR = APP_DIR / "static"
SAMPLES_DIR = APP_DIR / "sample_outputs"
DOCS_DIR = PREWORK_DIR / "docs"
HUMAN_VOTES_PATH = APP_DIR / "logs" / "human_evaluations.jsonl"

ENGINE: SkillRAGEngine


class StudioRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: object) -> None:
        return  # Keep console clean

    def _send_json(self, data: object, status: int = 200) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, file_path: Path, download: bool = False) -> None:
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        ctype, _ = mimetypes.guess_type(str(file_path))
        if file_path.suffix == ".xlsx":
            ctype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif not ctype:
            ctype = "application/octet-stream"

        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{file_path.name}"')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        req_path = unquote(parsed.path)

        if req_path in ("/", "/index.html"):
            self._serve_file(STATIC_DIR / "index.html")
            return
        if req_path == "/api/logs":
            self._send_json({"logs": ENGINE.recent_logs(10)})
            return
        if req_path == "/api/human-votes":
            votes = []
            if HUMAN_VOTES_PATH.exists():
                for line in HUMAN_VOTES_PATH.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                        if isinstance(obj, dict):
                            votes.append(obj)
                    except json.JSONDecodeError:
                        continue
            self._send_json({"votes": votes})
            return
        if req_path == "/api/index":
            self._send_json(ENGINE.index)
            return
        if req_path.startswith("/static/"):
            rel = req_path[len("/static/") :]
            target = (STATIC_DIR / rel).resolve()
            if str(target).startswith(str(STATIC_DIR.resolve())):
                self._serve_file(target)
                return
        if req_path.startswith("/sample_outputs/"):
            rel = req_path[len("/sample_outputs/") :]
            target = (SAMPLES_DIR / rel).resolve()
            if str(target).startswith(str(SAMPLES_DIR.resolve())):
                self._serve_file(target, download=target.suffix == ".xlsx")
                return
        if req_path.startswith("/docs/"):
            rel = req_path[len("/docs/") :]
            target = (DOCS_DIR / rel).resolve()
            if str(target).startswith(str(DOCS_DIR.resolve())):
                self._serve_file(target)
                return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in ("/api/evaluate", "/api/human-votes"):
            self.send_error(HTTPStatus.NOT_FOUND, "Unknown endpoint")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON body"}, status=400)
            return

        if parsed.path == "/api/human-votes":
            if not isinstance(payload, dict) or not str(payload.get("question", "")).strip() or not str(payload.get("winner", "")).strip():
                self._send_json({"error": "Missing required question or winner field"}, status=400)
                return
            HUMAN_VOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
            with HUMAN_VOTES_PATH.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(payload, ensure_ascii=False) + "\n")
            self._send_json({"ok": True, "saved_id": str(payload.get("id", ""))})
            return

        result = ENGINE.evaluate_query(
            query=str(payload.get("query", "")),
            stage=str(payload.get("stage", "stage1")),
            selected_option=payload.get("selected_option"),
            log_event=bool(payload.get("log_event", True)),
        )
        result["recent_logs"] = ENGINE.recent_logs(8)
        self._send_json(result)


def main() -> None:
    global ENGINE
    parser = argparse.ArgumentParser(description="Run Actuarial Skill-RAG Studio Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8505)
    args = parser.parse_args()

    build_index()
    if not (SAMPLES_DIR / "governed_excel_pricing_demo.xlsx").exists():
        ensure_samples()
    ENGINE = SkillRAGEngine()

    server = ThreadingHTTPServer((args.host, args.port), StudioRequestHandler)
    print(f"Actuarial Skill-RAG Studio running at http://{args.host}:{args.port} (Index: {INDEX_OUT_PATH.name})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
