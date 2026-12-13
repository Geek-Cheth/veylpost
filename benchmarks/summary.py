"""Turn raw per-launch JSON lines into a Markdown table."""
from collections import defaultdict
import fileinput
import json
from math import ceil
from statistics import median

groups = defaultdict(list)
for line in fileinput.input():
    row = json.loads(line)
    groups[row["backend"], row["mode"], row["accounts"], row["toolkit"]].append(row)

print("| Display | Mode | Accounts | UI | Runs | PSS | RSS | Peak PSS | Startup | Idle CPU | Active CPU | Theme | Input | Input p95 |")
print("|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for (display, mode, accounts, tool), runs in sorted(groups.items()):
    def mid(key):
        return median(r[key] for r in runs)
    actions = sorted(v for r in runs for v in r["action_ms"])
    themes = [v for r in runs for v in r["theme_ms"]]
    peak = max(r["peak_pss_kib"] for r in runs) / 1024
    print(f"| {display} | {mode} | {accounts} | {tool} | {len(runs)} | "
          f"{mid('idle_pss_kib')/1024:.2f} | {mid('idle_rss_kib')/1024:.2f} | "
          f"{peak:.2f} | {mid('startup_ms'):.1f} | {mid('idle_cpu_pct'):.2f} | "
          f"{mid('active_cpu_pct'):.2f} | {median(themes):.1f} | {median(actions):.1f} | "
          f"{actions[ceil(.95*len(actions))-1]:.1f} |")
