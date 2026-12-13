"""Run from the repository root with /usr/bin/python3 benchmarks/native.py slint quick."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess as sp
import time

import dbus

from procfs import sample


ACCESSIBLE = "org.a11y.atspi.Accessible"
CONTROLS = {"Reply": "reply", "Cancel": "cancel", "Simulate →": "simulate",
            "← Prev": "previous", "Next →": "next", "◐ Theme F6": "theme"}


def accessibility_status():
    """Distinguish a disabled desktop bridge from a missing application tree."""
    status = {"enabled": None, "screen_reader_enabled": None}
    try:
        launcher = dbus.SessionBus().get_object("org.a11y.Bus", "/org/a11y/bus",
                                               introspect=False)
        for name, prop in (("enabled", "IsEnabled"), ("screen_reader_enabled", "ScreenReaderEnabled")):
            status[name] = bool(launcher.Get("org.a11y.Status", prop,
                                             dbus_interface="org.freedesktop.DBus.Properties",
                                             timeout=2))
    except dbus.DBusException:
        pass
    return status


def inspect_tree(pid):
    result = dict(bus="unavailable", tree="unknown", nodes=0, controls=[])
    try:
        address = os.getenv("AT_SPI_BUS_ADDRESS")
        if not address:
            launcher = dbus.SessionBus().get_object("org.a11y.Bus", "/org/a11y/bus",
                                                    introspect=False)
            address = launcher.GetAddress(dbus_interface="org.a11y.Bus", timeout=2)
        if not address:
            return result
        bus = dbus.bus.BusConnection(str(address))
        result["bus"] = "available"
        daemon = bus.get_object("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                introspect=False)
        registry = bus.get_object("org.a11y.atspi.Registry",
                                  "/org/a11y/atspi/accessible/root", introspect=False)
        roots = registry.GetChildren(dbus_interface=ACCESSIBLE, timeout=2)
        result["tree"] = "absent"
        for owner, root in roots:
            if not owner.startswith(":"):
                continue
            try:
                actual = daemon.GetConnectionUnixProcessID(
                    owner, dbus_interface="org.freedesktop.DBus", timeout=2)
            except dbus.DBusException:
                result["tree"] = "unknown"
                continue
            if actual != pid:
                continue
            result["tree"] = "unknown"
            pending, seen, matches = [root], set(), set()
            buttons = entries = labels = 0
            while pending:
                path = pending.pop()
                if path in seen:
                    continue
                seen.add(path)
                node = bus.get_object(owner, path, introspect=False)
                role = node.GetRole(dbus_interface=ACCESSIBLE, timeout=1)
                buttons += role == 43
                entries += role == 79
                labels += role == 29
                label = node.Get(ACCESSIBLE, "Name",
                                 dbus_interface="org.freedesktop.DBus.Properties", timeout=1)
                match = CONTROLS.get(" ".join(label.split()))
                if match and role == (79 if match == "reply" else 43):
                    matches.add(match)
                pending.extend(p for name, p in node.GetChildren(
                    dbus_interface=ACCESSIBLE, timeout=1) if name in ("", owner))
            result.update(tree="present", nodes=len(seen), controls=sorted(matches),
                          buttons=buttons, entries=entries, labels=labels)
            break
    except dbus.DBusException:
        pass
    return result


def observe(proc, status):
    """Allow late registration without changing the desktop's accessibility settings."""
    for attempt in range(1, 4):
        if proc.poll() is not None:
            raise SystemExit("Prototype exited before measurement")
        result = inspect_tree(proc.pid)
        if result["tree"] == "present" or attempt == 3:
            break
        time.sleep(.5)
    if result["tree"] == "absent" and not (status["enabled"] and status["screen_reader_enabled"]):
        result["tree"] = "unknown"
    result.update(status, attempts=attempt, scope="static_tree_only")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("toolkit", choices=("slint", "iced"))
    parser.add_argument("mode", choices=("quick", "inbox"))
    parser.add_argument("--backend", choices=("wayland", "x11"),
                        default="wayland" if os.getenv("WAYLAND_DISPLAY") else "x11")
    parser.add_argument("--interactive", action="store_true", help="Wait for manual window close")
    args = parser.parse_args()
    env = dict(os.environ, SLINT_BACKEND="winit-software")
    env.pop("WAYLAND_SOCKET", None)
    if args.backend == "wayland":
        env.pop("DISPLAY", None)
        if not env.get("WAYLAND_DISPLAY"):
            parser.error("No Wayland display in this session")
    else:
        env.pop("WAYLAND_DISPLAY", None)
        if not env.get("DISPLAY"):
            parser.error("No X11 display in this session")
    status = accessibility_status()
    binary = Path("target/release") / ("veylpost-" + args.toolkit)
    proc = sp.Popen([binary, args.mode, "5"], env=env, start_new_session=True,
                    stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    try:
        time.sleep(2)
        mem = sample(proc.pid)
        if proc.poll() is not None or mem["processes"] < 2:
            raise SystemExit("No live prototype and provider pair")
        result = observe(proc, status)
        result.update(toolkit=args.toolkit, mode=args.mode, backend=args.backend,
                      processes=mem["processes"], pss_kib=mem["pss"], rss_kib=mem["rss"])
        print(json.dumps(result), flush=True)
        if args.interactive and proc.wait() != 0:
            raise SystemExit("Prototype closed with an error")
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except sp.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()


if __name__ == "__main__":
    main()
