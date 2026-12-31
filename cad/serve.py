# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach on your own computer, with STEP export.

Serves index.html at http://127.0.0.1:8017 and answers the page's
"Download STEP files" and assembly buttons by running fingers.py, clevis.py, parts.py
and assembly.py with CadQuery, using the settings of the design open in the page.

    python cad/serve.py              (cad/setup.sh or cad\\setup.bat installs CadQuery first)
    python cad/serve.py --port 8020 --no-browser

Only this computer can reach it: it listens on 127.0.0.1. Standard library only;
CadQuery is needed for the STEP button, not for the page.
"""
import argparse
import http.server
import importlib.metadata
import io
import json
import os
import subprocess
import sys
import tempfile
import webbrowser
import zipfile

CAD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CAD)
# fingers.py options the page may send, with the ranges the page allows
FLOATS = {"--length": (1, 60), "--pitch": (0.3, 4), "--thickness": (9, 19.05), "--clearance": (0, 1), "--overlap": (0.5, 10),
          "--angle": (15, 60), "--depth": (1, 4), "--fillet": (0, 1.5), "--rod": (0, 10)}
CHOICES = {"--rod-method": ("pause", "bore"), "--side": ("L", "R")}


def cadquery_version():
    try:
        return importlib.metadata.version("cadquery")
    except importlib.metadata.PackageNotFoundError:
        return None


def clean(args):
    """Accept only known fingers.py options with in-range values; returns the argument list."""
    if not isinstance(args, list) or len(args) % 2:
        raise ValueError("expected option/value pairs")
    out, seen = [], set()
    for k, v in zip(args[::2], args[1::2]):
        if k in seen:
            raise ValueError(f"{k} given twice")
        seen.add(k)
        if k in FLOATS:
            x = float(v)
            lo, hi = FLOATS[k]
            if not lo <= x <= hi:
                raise ValueError(f"{k} {x} is outside {lo} to {hi}")
            out += [k, repr(x)]
        elif k in CHOICES:
            if v not in CHOICES[k]:
                raise ValueError(f"{k} must be one of {', '.join(CHOICES[k])}")
            out += [k, v]
        else:
            raise ValueError(f"unknown option {k}")
    return out


def make_assembly(args, spec, which, hardware, chair):
    """Run assembly.py; return the one positioned STEP file."""
    if which not in ("full", "pivot"):
        raise ValueError("assembly must be full or pivot")
    if not spec:
        raise ValueError("an assembly needs the design's spec")
    with tempfile.TemporaryDirectory() as tmp:
        sp = os.path.join(tmp, "spec.json")
        with open(sp, "w", encoding="utf-8") as f:
            json.dump(spec, f)
        cmd = [sys.executable, os.path.join(CAD, "assembly.py"), tmp, sp, "--which", which, *args]
        cmd += ([] if hardware else ["--no-hardware"]) + ([] if chair else ["--no-chair"])
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if r.returncode:
            raise RuntimeError((r.stderr or r.stdout or "CadQuery failed").strip().splitlines()[-1])
        name = next(f for f in os.listdir(tmp) if f.endswith(".step"))
        with open(os.path.join(tmp, name), "rb") as f:
            return f.read(), name


def make_step(args, spec):
    """Run the CadQuery scripts into a temporary folder; return a ZIP of the STEP files and the log."""
    with tempfile.TemporaryDirectory() as tmp:
        log, cmds = [], [[sys.executable, os.path.join(CAD, "fingers.py"), tmp, *args],
                         [sys.executable, os.path.join(CAD, "clevis.py"), tmp]]
        if spec:  # printed parts, accessories and plywood, as the page sized them
            sp = os.path.join(tmp, "spec.json")
            with open(sp, "w", encoding="utf-8") as f:
                json.dump(spec, f)
            cmds.append([sys.executable, os.path.join(CAD, "parts.py"), tmp, sp])
        for cmd in cmds:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            log.append("$ python " + " ".join([os.path.basename(cmd[1]), "<out>"] + cmd[3:]))
            log.append(r.stdout.strip())
            if r.returncode:
                raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else "CadQuery failed")
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(os.listdir(tmp)):
                if f.endswith(".step"):
                    z.write(os.path.join(tmp, f), f)
            z.writestr("step-log.txt", "Arm's Reach STEP files, made with CadQuery " + str(cadquery_version()) +
                       "\nDesign theory, not built yet: print the fit test before the fingers.\n\n" + "\n".join(log) + "\n")
        return buf.getvalue()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def local(self):
        # the page must be this server's own: no other site can ask it for work
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        origin = self.headers.get("Origin")
        own = {f"http://{h}:{self.server.server_port}" for h in ("127.0.0.1", "localhost")}
        return host in ("127.0.0.1", "localhost") and (origin is None or origin in own)

    def reply(self, code, body, kind="application/json", name=None):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if name:
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/step":
            if not self.local():
                return self.reply(403, b'{"error":"not from this computer"}')
            return self.reply(200, json.dumps({"app": "arms-reach-step", "cadquery": cadquery_version()}).encode())
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/step":
            return self.reply(404, b'{"error":"not found"}')
        if not self.local():
            return self.reply(403, b'{"error":"not from this computer"}')
        if not cadquery_version():
            return self.reply(503, b'{"error":"CadQuery is not installed for this Python. Run cad/setup.sh (macOS, Linux) or cad\\\\setup.bat (Windows)."}')
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 200000:
                raise ValueError("request too large")
            body = json.loads(self.rfile.read(n) or b"{}")
            args = clean(body.get("args"))
            spec = body.get("spec")
            if spec is not None and not isinstance(spec, dict):
                raise ValueError("spec must be an object")
            which = body.get("assembly")
            if which is not None and (which not in ("full", "pivot") or not spec):
                raise ValueError("assembly must be full or pivot, with a spec")
        except (ValueError, TypeError, AttributeError) as e:
            return self.reply(400, json.dumps({"error": str(e)}).encode())
        print(f"Making the {which} assembly:" if which else "Making STEP files:", " ".join(args), flush=True)
        try:
            if which:
                data, name = make_assembly(args, spec, which, body.get("hardware") is not False, body.get("chair") is not False)
                return self.reply(200, data, "application/step", name)
            data = make_step(args, spec)
        except Exception as e:  # report CadQuery trouble to the page in plain words
            return self.reply(500, json.dumps({"error": str(e)}).encode())
        self.reply(200, data, "application/zip", "arms-reach-step.zip")


def main():
    ap = argparse.ArgumentParser(description="Serve Arm's Reach locally, with STEP export through CadQuery")
    ap.add_argument("--port", type=int, default=8017)
    ap.add_argument("--no-browser", action="store_true", help="don't open the page in your browser")
    a = ap.parse_args()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}/"
    v = cadquery_version()
    print(f"Arm's Reach is running at {url}")
    print(f"CadQuery {v} found: the STEP button on the Fusion tab is ready." if v else
          "CadQuery isn't installed for this Python, so the STEP button stays off. Run cad/setup.sh or cad\\setup.bat.")
    print("Press Ctrl+C to stop.", flush=True)
    if not a.no_browser:
        webbrowser.open(url + "#step")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
