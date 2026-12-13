"""Linux process-tree samples shared by the isolated and native probes."""
import os
from pathlib import Path
from time import monotonic

HZ = os.sysconf("SC_CLK_TCK")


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
    return dict(time=monotonic(), pss=pss, rss=rss, ticks=ticks, processes=len(seen))


def cpu(first, last):
    delta = last["ticks"] - first["ticks"]
    if delta < 0:
        raise RuntimeError("CPU counter regressed")
    return round(100 * delta / HZ / (last["time"] - first["time"]), 3)
