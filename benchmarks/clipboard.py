"""Run via the isolated display wrapper. Requires xclip."""
import os
import signal
import subprocess as sp
import tempfile
import time

from run import BIN, SIZES, backend, display, focus, key, until, window


def check(d, toolkit, env):
    size = SIZES["quick"]
    proc = sp.Popen([BIN / ("veylpost-" + toolkit), "quick"], env=env, start_new_session=True)
    clip = ["xclip", "-selection", "clipboard"]
    payload = "Olá, Zoë\nΚαλημέρα · سلام".encode()
    try:
        w = until(lambda: window(d, size), "quick window")
        focus(d, w)
        time.sleep(.4)
        w.configure(width=640, height=420)
        d.sync()
        until(lambda: window(d, (640, 420)), "resize")
        time.sleep(.2)
        key(d, "a", True)
        time.sleep(.1)
        sp.run(clip, input=payload, check=True)
        key(d, "v", True)
        time.sleep(.3)
        # Overwrite the source selection so an ignored copy cannot pass.
        sp.run(clip, input=b"sentinel", check=True)
        key(d, "a", True)
        time.sleep(.1)
        key(d, "c", True)
        time.sleep(.2)
        result = sp.check_output(clip + ["-o"], timeout=2)
        key(d, "Escape")
        assert proc.wait(timeout=3) == 0
        return result == payload
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=2)


if __name__ == "__main__":
    if not os.getenv("VEYLPOST_ISOLATED"):
        raise SystemExit("Use benchmarks/run.sh --clipboard")
    d = display.Display()
    failed = []
    with tempfile.TemporaryDirectory() as runtime, backend(d, "x11", SIZES["quick"], runtime) as (env, _):
        for toolkit in ["slint", "iced", "fltk"]:
            ok = check(d, toolkit, env)
            print(toolkit, "round trip passed" if ok else "round trip failed")
            if not ok:
                failed.append(toolkit)
    d.close()
    if failed:
        raise SystemExit(1)
