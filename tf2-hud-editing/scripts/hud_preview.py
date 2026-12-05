#!/usr/bin/env python3
"""Reload a TF2 HUD in the running game and capture a cropped screenshot.

Optional live-preview helper for the tf2-hud-editing skill. Talks to the game
over RCON (the game must be started with -usercon, see references/live-preview.md),
sends a reload, takes a screenshot, crops and scales it, and saves a PNG that an
agent can open. Needs Python 3.8+ and Pillow.

    python hud_preview.py --check
    python hud_preview.py --rect c-150 60 300 200
    python hud_preview.py --full-reload --diff
    python hud_preview.py --full-reload --run "mh_open_menu; hud_reloadscheme"
    python hud_preview.py --no-reload --no-capture --query "cl_hud_minmode"

Settings come from flags or environment variables:
    TF2_RCON_PASSWORD  (required)  the +rcon_password from the launch options
    TF2_RCON_PORT      (27025)     the +hostport from the launch options
    TF2_DIR            (auto)      the game's tf/ folder, found from the running
                                   process on Windows when unset
"""

import argparse
import os
import socket
import struct
import sys
import tempfile
import time
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:  # pragma: no cover
    sys.exit("hud_preview: Pillow is required (pip install pillow)")

SERVERDATA_AUTH = 3
SERVERDATA_AUTH_RESPONSE = 2
SERVERDATA_EXECCOMMAND = 2
SERVERDATA_RESPONSE_VALUE = 0

FULL_RELOAD = "hud_reloadscheme; toggle mat_aaquality"
DEFAULT_OUT = Path(tempfile.gettempdir()) / "tf2_hud_preview"


# ---------------------------------------------------------------- RCON

class Rcon:
    """Minimal Source RCON client."""

    def __init__(self, host, port, password, timeout=3.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.next_id = 1
        req = self._send(SERVERDATA_AUTH, password)
        # The game answers with an empty RESPONSE_VALUE, then AUTH_RESPONSE.
        while True:
            pid, ptype, _ = self._recv()
            if ptype == SERVERDATA_AUTH_RESPONSE:
                if pid == -1:
                    raise PermissionError("RCON password rejected")
                if pid == req:
                    return

    def _send(self, ptype, body):
        pid = self.next_id
        self.next_id += 1
        data = struct.pack("<ii", pid, ptype) + body.encode("utf-8") + b"\x00\x00"
        self.sock.sendall(struct.pack("<i", len(data)) + data)
        return pid

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("RCON connection closed")
            buf += chunk
        return buf

    def _recv(self):
        (size,) = struct.unpack("<i", self._recv_exact(4))
        data = self._recv_exact(size)
        pid, ptype = struct.unpack("<ii", data[:8])
        return pid, ptype, data[8:-2].decode("utf-8", "replace")

    def run(self, command, timeout=5.0):
        """Send a command and return its console output.

        The game answers a frame or more later, so an `echo` marker is sent
        after the command and everything up to the marker is its output.
        """
        self._send(SERVERDATA_EXECCOMMAND, command)
        marker = "hud_preview_end_%d" % self.next_id
        self._send(SERVERDATA_EXECCOMMAND, "echo " + marker)
        out = ""
        deadline = time.time() + timeout
        try:
            while marker not in out:
                self.sock.settimeout(max(0.05, deadline - time.time()))
                _, ptype, body = self._recv()
                if ptype == SERVERDATA_RESPONSE_VALUE:
                    out += body
        except socket.timeout:
            pass
        return out.split(marker)[0]

    def close(self):
        self.sock.close()


# ---------------------------------------------------------------- game folder

def find_tf_dir(explicit):
    if explicit:
        return Path(explicit)
    if os.environ.get("TF2_DIR"):
        return Path(os.environ["TF2_DIR"])
    exe = _game_exe_windows()
    if exe:
        return exe.parent / "tf"
    raise SystemExit("hud_preview: can't find the tf/ folder; pass --tf-dir or set TF2_DIR")


def _game_window_windows():
    if sys.platform != "win32":
        return None
    import ctypes
    user32 = ctypes.windll.user32
    for cls in ("Valve001", None):
        hwnd = user32.FindWindowW(cls, "Team Fortress 2" if cls is None else None)
        if hwnd:
            return hwnd
    return None


def _game_exe_windows():
    hwnd = _game_window_windows()
    if not hwnd:
        return None
    import ctypes
    from ctypes import wintypes
    pid = wintypes.DWORD()
    ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    k32 = ctypes.windll.kernel32
    h = k32.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)):
            return Path(buf.value)
    finally:
        k32.CloseHandle(h)
    return None


# ---------------------------------------------------------------- capture

def capture_game(rcon, tf_dir, timeout=5.0):
    """Use the game's own `screenshot` command (works when the window is covered)."""
    shots = tf_dir / "screenshots"
    before = {p.name for p in shots.glob("*.tga")} if shots.is_dir() else set()
    start = time.time()
    rcon.run("screenshot")
    while time.time() - start < timeout:
        if shots.is_dir():
            new = [p for p in shots.glob("*.tga") if p.name not in before]
            if new:
                path = max(new, key=lambda p: p.stat().st_mtime)
                img = _load_when_written(path)
                if img is not None:
                    try:
                        path.unlink()
                    except OSError:
                        pass
                    return img
        time.sleep(0.1)
    raise SystemExit("hud_preview: no screenshot appeared in %s (try --method window)" % shots)


def _load_when_written(path, tries=20):
    last = -1
    for _ in range(tries):
        size = path.stat().st_size
        if size and size == last:
            try:
                with Image.open(path) as im:
                    return im.convert("RGB")
            except OSError:
                pass
        last = size
        time.sleep(0.1)
    return None


def capture_window():
    """Grab the game window from the desktop. It must be visible (not covered)."""
    hwnd = _game_window_windows()
    if not hwnd:
        raise SystemExit("hud_preview: game window not found")
    import ctypes
    from ctypes import wintypes
    from PIL import ImageGrab
    user32 = ctypes.windll.user32
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    box = (pt.x, pt.y, pt.x + rect.right, pt.y + rect.bottom)
    return ImageGrab.grab(bbox=box, all_screens=True).convert("RGB")


# ---------------------------------------------------------------- .res units

def res_scale(screen_h):
    return screen_h / 480.0


def res_x(value, screen_w, scale):
    """xpos semantics: N from left, cN from centre, rN from right."""
    v = str(value).strip().lower()
    if v.startswith("c"):
        return screen_w / 2 + float(v[1:] or 0) * scale
    if v.startswith("r"):
        return screen_w - float(v[1:] or 0) * scale
    return float(v) * scale


def res_y(value, screen_h, scale):
    v = str(value).strip().lower()
    if v.startswith("c"):
        return screen_h / 2 + float(v[1:] or 0) * scale
    if v.startswith("r"):
        return screen_h - float(v[1:] or 0) * scale
    return float(v) * scale


def res_size(value, full, scale):
    """wide/tall semantics: N, or fN for full size minus N."""
    v = str(value).strip().lower()
    if v.startswith("f"):
        return full - float(v[1:] or 0) * scale
    return float(v) * scale


def crop_box(img, rect=None, px=None, pad=0):
    w, h = img.size
    if px:
        x, y, cw, ch = (int(float(v)) for v in px)
        pad = 0  # --pad is in .res units and only applies to --rect
    elif rect:
        s = res_scale(h)
        x = res_x(rect[0], w, s)
        y = res_y(rect[1], h, s)
        cw = res_size(rect[2], w, s)
        ch = res_size(rect[3], h, s)
        pad = pad * s
    else:
        return None
    box = (int(x - pad), int(y - pad), int(x + cw + pad), int(y + ch + pad))
    return (max(0, box[0]), max(0, box[1]), min(w, box[2]), min(h, box[3]))


def to_res_units(box, screen_h):
    s = res_scale(screen_h)
    return tuple(round(v / s, 1) for v in (box[0], box[1], box[2] - box[0], box[3] - box[1]))


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--password", default=os.environ.get("TF2_RCON_PASSWORD"))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=int(os.environ.get("TF2_RCON_PORT", "27025")))
    ap.add_argument("--tf-dir", help="the game's tf/ folder (default: TF2_DIR or auto)")
    ap.add_argument("--check", action="store_true", help="only test the connection")
    ap.add_argument("--run", action="append", default=[], metavar="CMDS",
                    help="console commands to run after the reload, as if typed in the console "
                         "(repeatable; their output goes to the game console, not here)")
    ap.add_argument("--query", action="append", default=[], metavar="CMDS",
                    help="commands whose console output is printed here (cvar values, exec "
                         "errors); don't use for aliases that write files with con_logfile")
    ap.add_argument("--defer-frames", type=int, default=60,
                    help="frames to wait before running --run commands, so they run outside the RCON redirect and "
                         "con_logfile writes their output (default 60; 1 wasn't enough at the main menu)")
    ap.add_argument("--no-reload", action="store_true", help="skip hud_reloadscheme")
    ap.add_argument("--full-reload", action="store_true",
                    help="hud_reloadscheme + toggle mat_aaquality (main menu, dialogs)")
    ap.add_argument("--reload-wait", type=float, default=2.0,
                    help="seconds after --full-reload before --run commands (default 2)")
    ap.add_argument("--wait", type=float, default=0.5,
                    help="seconds between the last command and the capture (default 0.5)")
    ap.add_argument("--no-capture", action="store_true", help="run commands only")
    ap.add_argument("--method", choices=("game", "window"), default="game",
                    help="game: the screenshot command (default); window: grab the visible window")
    ap.add_argument("--rect", nargs=4, metavar=("X", "Y", "W", "H"),
                    help="crop in .res units: X/Y take N, cN or rN; W/H take N or fN")
    ap.add_argument("--px", nargs=4, metavar=("X", "Y", "W", "H"), help="crop in screen pixels")
    ap.add_argument("--pad", type=float, default=4, help="padding around --rect, in .res units")
    ap.add_argument("--scale", type=float, default=1.0, help="resize factor after cropping")
    ap.add_argument("--max-side", type=int, default=1280, help="downscale so no side exceeds this")
    ap.add_argument("--diff", action="store_true", help="compare with the previous capture")
    ap.add_argument("--out", default=str(DEFAULT_OUT / "latest.png"), help="output PNG")
    ap.add_argument("--quiet-console", action="store_true", help="don't print console output")
    args = ap.parse_args()

    if not args.password:
        sys.exit("hud_preview: no RCON password; set TF2_RCON_PASSWORD or pass --password "
                 "(live preview isn't set up - see references/live-preview.md)")

    try:
        rcon = Rcon(args.host, args.port, args.password)
    except (ConnectionRefusedError, socket.timeout, OSError) as e:
        sys.exit("hud_preview: can't reach the game on %s:%d (%s). Is TF2 running with "
                 "-usercon +ip 127.0.0.1 +hostport %d +rcon_password ... +net_start? If it is, "
                 "another program may hold the port (check `netstat -ano | findstr :%d`)"
                 % (args.host, args.port, e, args.port, args.port))

    try:
        if args.check:
            ver = rcon.run("version").strip().splitlines()
            print("connected" + (": " + ver[0] if ver else ""))
            return

        console = []

        def send(cmd):
            out = rcon.run(cmd)
            if out.strip():
                console.append("] %s\n%s" % (cmd, out.rstrip()))

        if not args.no_reload:
            if args.full_reload:
                # The video reset recreates the viewport panels a few frames later.
                # Commands sent before that (opening a menu, say) get undone, so
                # wait for it before running --run.
                send(FULL_RELOAD)
                time.sleep(args.reload_wait)
            else:
                send("hud_reloadscheme")
        for cmd in args.query:
            send(cmd)
        for cmd in args.run:
            # While an RCON command runs, its console output goes back to RCON
            # instead of the console, so `echo` lines never reach con_logfile and
            # logged #base files come out empty. `wait` defers the commands to a
            # later frame, outside the redirect, so they behave as if typed in
            # the console.
            rcon.run("wait %d; %s" % (args.defer_frames, cmd))
        if console and not args.quiet_console:
            print("--- console ---")
            print("\n".join(console))
            print("---------------")

        if args.no_capture:
            return

        time.sleep(args.wait)

        if args.method == "window":
            img = capture_window()
        else:
            img = capture_game(rcon, find_tf_dir(args.tf_dir))
    finally:
        rcon.close()

    screen = img.size
    box = crop_box(img, args.rect, args.px, args.pad)
    if box:
        img = img.crop(box)
    factor = args.scale
    if args.max_side and max(img.size) * factor > args.max_side:
        factor = args.max_side / max(img.size)
    if factor != 1.0:
        img = img.resize((max(1, round(img.width * factor)), max(1, round(img.height * factor))),
                         Image.LANCZOS)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    prev = out.with_name(out.stem + ".prev" + out.suffix)
    if out.exists():
        out.replace(prev)
    img.save(out)

    info = "saved %s  (%dx%d; screen %dx%d, 1 res unit = %.3f px" % (
        out, img.width, img.height, screen[0], screen[1], res_scale(screen[1]))
    if box:
        info += "; crop px %s" % (box,)
    if factor != 1.0:
        info += "; scaled x%.2f" % factor
    print(info + ")")

    if args.diff:
        if not prev.exists():
            print("diff: no previous capture")
        else:
            with Image.open(prev) as p:
                p = p.convert("RGB")
            if p.size != img.size:
                print("diff: previous capture has a different size %s, can't compare" % (p.size,))
            else:
                changed = ImageChops.difference(p, img).convert("L").point(lambda v: 255 if v > 8 else 0)
                bbox = changed.getbbox()
                if not bbox:
                    print("diff: no visible change")
                else:
                    count = sum(changed.histogram()[255:])
                    pct = 100.0 * count / (img.width * img.height)
                    print("diff: %.2f%% of pixels changed, inside image px %s" % (pct, bbox))


if __name__ == "__main__":
    main()
