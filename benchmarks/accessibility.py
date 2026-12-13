"""Ubuntu accessibility smoke test. No real session or mailbox is required."""
from collections import Counter
import os
from pathlib import Path
import signal
import subprocess as sp
import tempfile
import time

import dbus

from run import BIN, SIZES, display, focus, key, until, window


def roles(bus, name="org.a11y.atspi.Registry", path="/org/a11y/atspi/accessible/root", depth=0):
    proxy = bus.get_object(name, path, introspect=False)
    api = dbus.Interface(proxy, "org.a11y.atspi.Accessible")
    yield int(api.GetRole())
    if depth < 8:
        for child, child_path in api.GetChildren()[:32]:
            yield from roles(bus, child, child_path, depth + 1)


def probe(d, bus, toolkit, mode):
    proc = sp.Popen([BIN / ("veylpost-" + toolkit), mode], start_new_session=True)
    try:
        focus(d, until(lambda: window(d, SIZES[mode]), "application window"))
        time.sleep(1.2)
        counts = Counter(roles(bus))
        print(toolkit, mode, dict(counts), flush=True)
        key(d, "Escape")
        if proc.wait(timeout=3):
            raise RuntimeError("Unclean exit")
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=2)
    time.sleep(.25)


def main():
    libexec = Path(os.getenv("ATSPI_LIBEXEC", "/usr/libexec"))
    os.environ["AT_SPI_BUS_ADDRESS"] = os.environ["DBUS_SESSION_BUS_ADDRESS"]
    d = display.Display()
    bus = dbus.SessionBus()
    services = []
    try:
        services.append(sp.Popen([libexec / "at-spi-bus-launcher", "--a11y=1", "--screen-reader=1"]))
        services.append(sp.Popen([libexec / "at-spi2-registryd"]))
        until(lambda: bus.name_has_owner("org.a11y.Bus") and
              bus.name_has_owner("org.a11y.atspi.Registry"), "accessibility bus")
        status = bus.get_object("org.a11y.Bus", "/org/a11y/bus")
        if not dbus.Interface(status, "org.freedesktop.DBus.Properties").Get("org.a11y.Status", "IsEnabled"):
            raise RuntimeError("Accessibility disabled")
        for toolkit in ["slint", "iced", "fltk"]:
            for mode in SIZES:
                probe(d, bus, toolkit, mode)
    finally:
        d.close()
        for service in services:
            service.terminate()
            service.wait(timeout=3)


if __name__ == "__main__":
    if not os.getenv("VEYLPOST_ISOLATED"):
        raise SystemExit("Use benchmarks/accessibility.sh")
    with tempfile.TemporaryDirectory() as runtime:
        os.environ["XDG_RUNTIME_DIR"] = runtime
        main()
