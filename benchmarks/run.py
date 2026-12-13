"""Run one frontend at a time on an isolated X server. See README.md."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import signal
import sys
import statistics
import subprocess as sp
import tempfile
import threading
import time

from Xlib import X, XK, display, error
from Xlib.ext import xtest

NOW = time.monotonic
HZ = os.sysconf("SC_CLK_TCK")
SIZES = {"quick": (560, 360), "inbox": (840, 600)}
BIN = Path("target/release")


def sample(root):
    """Walk children of every thread. smaps_rollup values are in KiB."""
    pending = [root]
    seen = set()
    pss = rss = ticks = 0
    while pending:
        pid = pending.pop()
        if pid in seen:
            continue
        base = Path("/proc") / str(pid)
        try:
            for child_list in base.glob("task/*/children"):
                try:
                    pending.extend(map(int, child_list.read_text().split()))
                except (FileNotFoundError, ProcessLookupError):
                    pass
            fields = (base / "stat").read_text().rsplit(")", 1)[1].split()
            mem = dict(line.split(":", 1) for line in
                       (base / "smaps_rollup").read_text().splitlines()[1:] if ":" in line)
            pss += int(mem["Pss"].split()[0])
            rss += int(mem["Rss"].split()[0])
            ticks += sum(map(int, fields[11:15]))  # utime, stime, cutime, cstime
            seen.add(pid)
        except (FileNotFoundError, ProcessLookupError):
            continue
    return dict(time=NOW(), pss=pss, rss=rss, ticks=ticks, processes=len(seen))


def cpu(first, last):
    delta = last["ticks"] - first["ticks"]
    if delta < 0:
        raise RuntimeError("CPU counter regressed")
    return round(100 * delta / HZ / (last["time"] - first["time"]), 3)


def until(predicate, label, timeout=5):
    deadline = NOW() + timeout
    while NOW() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(.001)
    raise TimeoutError(label)


def window(d, size):
    for w in d.screen().root.query_tree().children:
        try:
            if w.get_attributes().map_state == X.IsViewable:
                geom = w.get_geometry()
                if (geom.width, geom.height) == size:
                    return w
        except error.BadWindow:
            continue


def focus(d, w):
    w.set_input_focus(X.RevertToParent, X.CurrentTime)
    w.warp_pointer(40, 100)
    d.sync()


def key(d, name, ctrl=False):
    def inject(event, symbol):
        code = d.keysym_to_keycode(XK.string_to_keysym(symbol))
        assert code, symbol
        xtest.fake_input(d, event, code)
    if ctrl:
        inject(X.KeyPress, "Control_L")
    inject(X.KeyPress, name)
    inject(X.KeyRelease, name)
    if ctrl:
        inject(X.KeyRelease, "Control_L")
    d.flush()


def crop(w, x, y, width, height):
    return w.get_image(x, y, width, height, X.ZPixmap, 0xffffffff).data


def header(w):
    return crop(w, 16, 16, 300, 42)


def light(pixels):
    return statistics.median(pixels[1::400]) > 170


@contextmanager
def backend(d, name, size, runtime):
    env = dict(os.environ, XDG_RUNTIME_DIR=runtime, SLINT_BACKEND="winit-software")
    env.pop("WAYLAND_DISPLAY", None)
    env.pop("WAYLAND_SOCKET", None)
    if name == "x11":
        yield env, None
        return
    cmd = ["weston", "--no-config", "--backend=x11-backend.so", "--use-pixman",
           "--shell=kiosk-shell.so", "--socket=wayland-test", "--idle-time=0",
           f"--width={size[0]}", f"--height={size[1]}"]
    server = sp.Popen(cmd, env=env, stderr=sp.DEVNULL)
    try:
        outer = until(lambda: window(d, size), "Weston X11 output")
        focus(d, outer)
        until(lambda: (Path(runtime) / "wayland-test").exists(), "Wayland socket")
        time.sleep(.2)
        env.pop("DISPLAY")
        env["WAYLAND_DISPLAY"] = "wayland-test"
        yield env, outer
    finally:
        server.terminate()
        server.wait(timeout=4)


def trial(d, env, outer, toolkit, mode, accounts, idle, probes):
    size = SIZES[mode]
    binary = BIN / ("veylpost-" + toolkit)
    start = NOW()
    p = sp.Popen([binary, mode, str(accounts)], env=env, start_new_session=True)
    samples = []
    done = threading.Event()

    def monitor():
        while not done.is_set():
            samples.append(sample(p.pid))
            done.wait(.025)

    thread = threading.Thread(target=monitor)
    thread.start()
    try:
        w = outer or until(lambda: window(d, size), "mapped window at requested size")
        def painted():
            if p.poll() is not None:
                raise RuntimeError(f"{toolkit} exited with {p.returncode}")
            pixels = header(w)
            return light(pixels) and len(set(pixels[1::4])) > 12
        until(painted, "first light header with text")
        startup = (NOW() - start) * 1000
        if outer is None:
            focus(d, w)
        time.sleep(.35)
        begin = sample(p.pid)
        time.sleep(idle)
        end = sample(p.pid)
        steady = [s for s in samples if begin["time"] <= s["time"] <= end["time"]]
        if not steady or min(s["processes"] for s in steady + [begin, end]) < 2:
            raise RuntimeError("Missing idle samples or mock provider")

        theme, action = [], []
        for i in range(probes):
            before = NOW()
            key(d, "F6")
            until(lambda: light(header(w)) == bool(i % 2), "theme repaint")
            theme.append(round(1000 * (NOW() - before), 3))
            time.sleep(.08)
        if mode == "quick":
            w.warp_pointer(160, 222)
            for event in (X.ButtonPress, X.ButtonRelease):
                xtest.fake_input(d, event, 1)
            d.sync()
            key(d, "End")
            time.sleep(.1)
        def body():
            return crop(w, 20, 145, 490, 130) if mode == "quick" else crop(w, 20, 75, 760, 48)
        for _ in range(probes):
            old = body()
            before = NOW()
            key(d, "x" if mode == "quick" else "Page_Down")
            until(lambda: body() != old, "editor or page repaint")
            action.append(round(1000 * (NOW() - before), 3))
            time.sleep(.08)
        active = sample(p.pid)
        done.set()
        thread.join()
        key(d, "Escape")
        if p.wait(timeout=4) != 0:
            raise RuntimeError("Unclean exit")
        def gone():
            try:
                os.killpg(p.pid, 0)
            except ProcessLookupError:
                return True
            return False
        until(gone, "process group survived close", timeout=1)
        return dict(toolkit=toolkit, mode=mode, accounts=accounts,
                    startup_ms=round(startup, 3), theme_ms=theme, action_ms=action,
                    idle_pss_kib=statistics.median(s["pss"] for s in steady),
                    idle_rss_kib=statistics.median(s["rss"] for s in steady),
                    peak_pss_kib=max(s["pss"] for s in samples),
                    peak_rss_kib=max(s["rss"] for s in samples),
                    max_processes=max(s["processes"] for s in samples),
                    samples=len(samples), idle_cpu_pct=cpu(begin, end),
                    active_cpu_pct=cpu(end, active),
                    idle_seconds=round(end["time"] - begin["time"], 3),
                    idle_ticks=end["ticks"] - begin["ticks"],
                    active_ticks=active["ticks"] - end["ticks"],
                    binary_bytes=binary.stat().st_size)
    finally:
        done.set()
        thread.join()
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--idle", type=float, default=2)
    parser.add_argument("--probes", type=int, default=6)
    parser.add_argument("--accounts", type=int, nargs="+", default=[5])
    parser.add_argument("--backends", nargs="+", choices=["x11", "wayland"], default=["x11", "wayland"])
    parser.add_argument("--tools", nargs="+", choices=["slint", "iced", "fltk", "slint-baseline"],
                        default=["slint", "iced", "fltk"])
    parser.add_argument("--modes", nargs="+", choices=SIZES, default=list(SIZES))
    args = parser.parse_args()
    if args.rounds < 1 or args.idle < .25 or not 1 <= args.probes <= 90:
        parser.error("Use positive rounds, at least 0.25s idle and 1 to 90 probes")
    if not all(1 <= n <= 20 for n in args.accounts):
        parser.error("Use 1 to 20 mock accounts")
    if not os.getenv("VEYLPOST_ISOLATED"):
        parser.error("Use benchmarks/run.sh to avoid sending keystrokes to your desktop")
    d = display.Display()
    for backend_name in args.backends:
        for mode in args.modes:
            with tempfile.TemporaryDirectory() as runtime, backend(d, backend_name, SIZES[mode], runtime) as (env, outer):
                for n in args.accounts:
                    for index in range(args.rounds):
                        for tool in args.tools[index % len(args.tools):] + args.tools[:index % len(args.tools)]:
                            print(backend_name, mode, tool, n, index+1, file=sys.stderr, flush=True)
                            row = trial(d, env, outer, tool, mode, n, args.idle, args.probes)
                            row.update(backend=backend_name, iteration=index+1, hz=HZ,
                                       kernel=platform.release(), utc=datetime.now(timezone.utc).isoformat())
                            print(json.dumps(row), flush=True)
                            time.sleep(.15)
    d.close()


if __name__ == "__main__":
    main()
