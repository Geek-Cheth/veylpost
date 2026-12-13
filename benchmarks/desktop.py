"""Probe the two shortlisted release prototypes with Orca in a disposable desktop."""
from collections import Counter
from contextlib import contextmanager, nullcontext
import json
import os
from pathlib import Path
import signal
import subprocess as sp
import tempfile
import time

import dbus

from accessibility import roles
from run import BIN, SIZES, backend, crop, display, error, header, key, light, until


@contextmanager
def process(*cmd, env=None):
    child = sp.Popen(cmd, env=env, start_new_session=True, stdout=sp.DEVNULL)
    try:
        yield child
    finally:
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=3)
            except sp.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()


def application_roles(bus, pid):
    # Orca and desktop services also register. Count only the launched client.
    root = bus.get_object("org.a11y.atspi.Registry", "/org/a11y/atspi/accessible/root",
                          introspect=False)
    daemon = dbus.Interface(bus.get_object("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                           introspect=False), "org.freedesktop.DBus")
    for name, path in dbus.Interface(root, "org.a11y.atspi.Accessible").GetChildren():
        if daemon.GetConnectionUnixProcessID(name) == pid:
            return Counter(roles(bus, name, path))
    return Counter()


def speech(log, offset=0):
    with log.open("rb") as stream:
        stream.seek(offset)
        lines = stream.read().decode(errors="replace").splitlines()
    return [line.split("SPEECH OUTPUT: ", 1)[1] for line in lines if "SPEECH OUTPUT: " in line]


def press(*keys):
    sp.run(["xdotool", "key", "--delay", "85", *keys], check=True, timeout=5)


def unicode_commit():
    # Select the entire synthetic draft and enter U+20AC through the IBus XIM server.
    press("ctrl+a", "ctrl+shift+u", "2", "0", "a", "c", "Return")
    time.sleep(.3)
    clip = ["xclip", "-selection", "clipboard"]
    sp.run(clip, input=b"sentinel", check=True)
    press("ctrl+a", "ctrl+c")
    time.sleep(.25)
    return sp.check_output(clip + ["-o"], timeout=2) == "€".encode()


def active_window(d, pid):
    prop = d.screen().root.get_full_property(d.intern_atom("_NET_ACTIVE_WINDOW"), 0)
    if not prop or not prop.value[0]:
        return None
    active = prop.value[0]
    w = d.create_resource_object("window", active)
    try:
        value = w.get_full_property(d.intern_atom("_NET_WM_PID"), 0)
    except error.BadWindow:
        return None
    if value and value.value[0] == pid:
        return w


def probe(bus, log, d, protocol, env, outer, toolkit, mode):
    offset = log.stat().st_size
    with process(BIN / ("veylpost-" + toolkit), mode, env=env) as app:
        w = outer or until(lambda: active_window(d, app.pid), "foreground client")
        until(lambda: light(header(w)) and len(set(header(w)[1::4])) > 12, "visible header")
        time.sleep(1.4)
        counts = application_roles(bus, app.pid)
        result = dict(backend=protocol, toolkit=toolkit, mode=mode,
                      registered=bool(counts), buttons=counts[43], entries=counts[79],
                      labels=counts[29])
        if mode == "quick" and protocol == "x11":
            result["ibus_commit"] = unicode_commit()
            time.sleep(.6)
        x, y = SIZES[mode]

        def status():
            return crop(w, 20, y - 54, x // 2, 34)

        old = status()
        action_offset = log.stat().st_size
        if mode == "quick":
            press("ctrl+Return")
        else:
            press("Page_Down")
        time.sleep(1.5)
        result["status_repaint"] = old != status()
        result["action_speech"] = any(
            ("bytes" if mode == "quick" else "accounts") in line
            for line in speech(log, action_offset))
        for k in ["Tab"] * 6 + ["shift+Tab"] * 2:
            press(k)
            time.sleep(.7)
        names = ["Theme", "Cancel", "Simulate"] if mode == "quick" else ["Theme", "Prev", "Next"]
        output = speech(log, offset)
        result["orca_controls"] = [n for n in names if any(n in line and "push button" in line
                                                          for line in output)]
        if mode == "quick":
            result["orca_reply"] = any("Reply entry" in line for line in output)
        key(d, "Escape")
        if app.wait(timeout=5):
            raise RuntimeError("Unclean application exit")
        print(json.dumps(result), flush=True)
        return result


@contextmanager
def x11_desktop(libexec, d):
    with (process("openbox", "--sm-disable"),
          process("ibus-daemon", "--single", "--cache=none", "--emoji-extension=disable")):
        def engines_ready():
            engines = sp.run(["ibus", "list-engine"], stdout=sp.PIPE,
                             stderr=sp.DEVNULL, timeout=3)
            return engines.returncode == 0 and b"xkb:us::eng" in engines.stdout

        until(engines_ready, "IBus engine enumeration")
        with process(libexec / "ibus-x11"):
            selection = d.intern_atom("@server=ibus")
            until(lambda: d.get_selection_owner(selection), "IBus XIM server")
            sp.run(["ibus", "engine", "xkb:us::eng"], check=True, timeout=5)
            until(lambda: sp.check_output(["ibus", "engine"], timeout=3).strip() == b"xkb:us::eng",
                  "active IBus engine")
            yield


def main(runtime):
    libexec = Path(os.getenv("ATSPI_LIBEXEC", "/usr/libexec"))
    log = Path(runtime) / "orca.log"
    # We read speech while Orca is running. A block-buffered debug file can
    # hide startup and action messages until after their observation windows.
    profile = Path(runtime) / "orca"
    profile.mkdir()
    (profile / "orca-customizations.py").write_text(
        "from orca import debug\n"
        "if debug.debugFile is not None:\n"
        "    debug.debugFile.reconfigure(line_buffering=True)\n",
        encoding="utf-8",
    )
    os.environ.update(AT_SPI_BUS_ADDRESS=os.environ["DBUS_SESSION_BUS_ADDRESS"],
                      XDG_SESSION_TYPE="x11", XDG_RUNTIME_DIR=runtime, HOME=runtime,
                      XDG_CONFIG_HOME=runtime, XDG_CACHE_HOME=runtime, XDG_DATA_HOME=runtime,
                      SPEECHD_ADDRESS="unix_socket:" + runtime + "/no-audio",
                      SPEECHD_CMD=runtime + "/no-spawn", GSETTINGS_BACKEND="memory",
                      IBUS_ENABLE_CTRL_SHIFT_U="1", XMODIFIERS="@im=ibus", LC_ALL="C.UTF-8")
    for name in ("WAYLAND_DISPLAY", "WAYLAND_SOCKET", "IBUS_ADDRESS", "IBUS_ADDRESS_FILE"):
        os.environ.pop(name, None)
    bus = dbus.SessionBus()
    d = display.Display()
    results = []
    try:
        with (process(libexec / "at-spi-bus-launcher", "--a11y=1", "--screen-reader=1"),
              process(libexec / "at-spi2-registryd")):
            until(lambda: bus.name_has_owner("org.a11y.Bus") and
                  bus.name_has_owner("org.a11y.atspi.Registry"), "accessibility bus")
            with process("orca", "--debug-file", log) as reader:
                until(lambda: log.exists() and any("Screen reader on" in line for line in speech(log)),
                      "Orca speech generation", 10)
                for protocol in ["x11", "wayland"]:
                    with x11_desktop(libexec, d) if protocol == "x11" else nullcontext():
                        for mode, size in SIZES.items():
                            for toolkit in ["iced", "slint"]:
                                with backend(d, protocol, size, runtime) as (env, outer):
                                    row = probe(bus, log, d, protocol, env, outer, toolkit, mode)
                                    results.append(row)
                                time.sleep(.4)
                                if reader.poll() is not None:
                                    raise RuntimeError("Orca stopped during the test")
    finally:
        d.close()
    if not all(row["status_repaint"] and row.get("ibus_commit", True) for row in results):
        raise SystemExit("Keyboard or input method check failed")
    for protocol in ["x11", "wayland"]:
        for mode in SIZES:
            if not any(row["backend"] == protocol and row["mode"] == mode and
                       row["registered"] and len(row["orca_controls"]) == 3 and
                       row.get("orca_reply", True) for row in results):
                raise SystemExit(f"No complete Orca control reference for {protocol} {mode}")


if __name__ == "__main__":
    if not os.getenv("VEYLPOST_ISOLATED"):
        raise SystemExit("Use benchmarks/accessibility.sh --desktop")
    with tempfile.TemporaryDirectory() as directory:
        main(directory)
