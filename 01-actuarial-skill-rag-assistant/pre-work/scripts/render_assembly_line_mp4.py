#!/usr/bin/env python3
"""Deterministic headless Chrome CDP frame renderer for rag_assembly_line_animation.html.

Captures exact 1280x620 PNG frames over Chrome's --remote-debugging-pipe (zero TCP ports,
100% offline/sandbox-safe) so they can be encoded cleanly to H.264 .mp4.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEFAULT_HTML = (
    Path(__file__).resolve().parent.parent / "docs" / "rag_assembly_line_animation.html"
)


class CDPClient:
    def __init__(self, r_fd: int, w_fd: int) -> None:
        self.r_fd = r_fd
        self.w_fd = w_fd
        self.buf = b""
        self.next_id = 1

    def send(self, method: str, params: dict | None = None, session_id: str | None = None) -> dict:
        msg_id = self.next_id
        self.next_id += 1
        payload: dict = {"id": msg_id, "method": method}
        if params:
            payload["params"] = params
        if session_id:
            payload["sessionId"] = session_id
        os.write(self.w_fd, json.dumps(payload).encode("utf-8") + b"\0")
        while True:
            while b"\0" not in self.buf:
                chunk = os.read(self.r_fd, 65536)
                if not chunk:
                    raise RuntimeError("Chrome CDP pipe closed unexpectedly")
                self.buf += chunk
            raw, self.buf = self.buf.split(b"\0", 1)
            resp = json.loads(raw.decode("utf-8"))
            if resp.get("id") == msg_id:
                if "error" in resp:
                    raise RuntimeError(f"CDP error on {method}: {resp['error']}")
                return resp.get("result", {})


def capture_frames(html_path: Path, scenarios: list[str], fps: int, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    r_in, w_in = os.pipe()
    r_out, w_out = os.pipe()

    with tempfile.TemporaryDirectory(prefix="chrome_rag_prof_") as prof:
        cmd = [
            CHROME_BIN,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-crash-reporter",
            f"--user-data-dir={prof}",
            "--remote-debugging-pipe",
            "--window-size=1280,620",
        ]

        def setup_fds() -> None:
            ti = os.dup(r_in)
            to = os.dup(w_out)
            os.dup2(ti, 3)
            os.dup2(to, 4)
            os.close(ti)
            os.close(to)

        proc = subprocess.Popen(
            cmd,
            preexec_fn=setup_fds,
            close_fds=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        os.close(r_in)
        os.close(w_out)

        try:
            cdp = CDPClient(r_out, w_in)
            url = html_path.resolve().as_uri()
            target = cdp.send("Target.createTarget", {"url": url})
            target_id = target["targetId"]
            attached = cdp.send(
                "Target.attachToTarget", {"targetId": target_id, "flatten": True}
            )
            sid = attached["sessionId"]

            cdp.send(
                "Emulation.setDeviceMetricsOverride",
                {
                    "width": 1280,
                    "height": 620,
                    "deviceScaleFactor": 1,
                    "mobile": False,
                },
                session_id=sid,
            )

            # Wait for page + __renderForVideo hook
            for _ in range(100):
                ev = cdp.send(
                    "Runtime.evaluate",
                    {"expression": "typeof window.__renderForVideo === 'function'", "returnByValue": True},
                    session_id=sid,
                )
                if ev.get("result", {}).get("value") is True:
                    break
                time.sleep(0.05)
            else:
                raise RuntimeError("Timed out waiting for window.__renderForVideo")

            frames_per_scenario = int(round(20.0 * fps))
            frame_idx = 0
            for sc_idx, sc in enumerate(scenarios):
                for f in range(frames_per_scenario):
                    t_sec = f / float(fps)
                    total_elapsed = (sc_idx * 20.0) + t_sec
                    cdp.send(
                        "Runtime.evaluate",
                        {
                            "expression": f"window.__renderForVideo({sc!r}, {t_sec:.4f}, {total_elapsed:.4f})"
                        },
                        session_id=sid,
                    )
                    shot = cdp.send(
                        "Page.captureScreenshot",
                        {
                            "format": "png",
                            "clip": {"x": 0, "y": 0, "width": 1280, "height": 620, "scale": 1},
                        },
                        session_id=sid,
                    )
                    png_bytes = base64.b64decode(shot["data"])
                    (out_dir / f"frame_{frame_idx:05d}.png").write_bytes(png_bytes)
                    frame_idx += 1
                    if frame_idx % 120 == 0:
                        print(f"Captured {frame_idx} frames (scenario={sc}, t={t_sec:.1f}s)...", flush=True)

            return frame_idx
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            os.close(w_in)
            os.close(r_out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture PNG frames of the Assembly-Line SVG animation.")
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--scenarios", type=str, default="build,theory,cfo")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    scenarios = [s.strip() for s in args.scenarios.split(",") if s.strip()]
    total = capture_frames(args.html, scenarios, args.fps, args.out_dir)
    print(f"DONE: Captured {total} PNG frames ({total / args.fps:.1f}s @ {args.fps}fps) -> {args.out_dir}")


if __name__ == "__main__":
    main()
