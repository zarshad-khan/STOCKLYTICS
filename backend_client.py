"""Bridge between the Python GUI and the C++ linked-list backend."""
import os
import shutil
import subprocess
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"
DATA_DIR = ROOT / "data"
EXE = BACKEND_DIR / ("stockbackend.exe" if os.name == "nt" else "stockbackend")
SOURCES = [BACKEND_DIR / "main.cpp"]


def _needs_build():
    if not EXE.exists():
        return True
    exe_time = EXE.stat().st_mtime
    return any(s.exists() and s.stat().st_mtime > exe_time for s in SOURCES)


def ensure_backend():
    """Compile the C++ backend if needed. Returns (ok, message)."""
    if not _needs_build():
        return True, "Backend ready."
    src = str(BACKEND_DIR / "main.cpp")
    errors = []
    for cc in ("g++", "clang++"):
        if shutil.which(cc):
            r = subprocess.run([cc, "-std=c++17", "-O2", src, "-o", str(EXE)],
                               capture_output=True, text=True)
            if r.returncode == 0:
                return True, f"Compiled with {cc}."
            errors.append(r.stderr)
    if shutil.which("cl"):
        r = subprocess.run(["cl", "/nologo", "/EHsc", "/std:c++17", "/O2", src,
                            f"/Fe:{EXE}", f"/Fo:{BACKEND_DIR}\\"], capture_output=True, text=True)
        if r.returncode == 0:
            return True, "Compiled with MSVC."
        errors.append(r.stdout + r.stderr)
    if errors:
        return False, "C++ compile failed:\n" + "\n".join(errors)[:1500]
    return False, ("No C++ compiler found (g++, clang++ or cl).\n\n"
                   "Install MinGW-w64 / MSYS2 (Windows) or build-essential (Linux) "
                   "and restart. See README.md.")


class Result:
    def __init__(self, ok, msg, rows):
        self.ok, self.msg, self.rows = ok, msg, rows


class Backend:
    def __init__(self):
        DATA_DIR.mkdir(exist_ok=True)
        self.lock = threading.Lock()
        self.proc = subprocess.Popen(
            [str(EXE), str(DATA_DIR)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, cmd, *args):
        parts = [cmd] + [str(a).replace("\t", " ").replace("\n", " ").replace("\r", " ") for a in args]
        with self.lock:
            try:
                self.proc.stdin.write("\t".join(parts) + "\n")
                self.proc.stdin.flush()
                lines = []
                while True:
                    line = self.proc.stdout.readline()
                    if line == "":
                        return Result(False, "Backend process stopped unexpectedly.", [])
                    line = line.rstrip("\r\n")
                    if line == "END":
                        break
                    lines.append(line)
            except (BrokenPipeError, OSError):
                return Result(False, "Lost connection to the C++ backend.", [])
        head = lines[0].split("\t", 1) if lines else ["ERR", "Empty response"]
        msg = head[1] if len(head) > 1 else ""
        return Result(head[0] == "OK", msg, [r.split("\t") for r in lines[1:]])

    def close(self):
        try:
            self.proc.stdin.write("QUIT\n")
            self.proc.stdin.flush()
            self.proc.wait(timeout=2)
        except Exception:
            self.proc.kill()
