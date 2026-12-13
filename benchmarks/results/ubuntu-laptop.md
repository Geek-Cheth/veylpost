# Ubuntu laptop · GNOME Wayland and XWayland

**13 December 2026 · Phase 0 · Five mock accounts.** The restarted run completed 56 launches on a physical desktop. The previous interrupted run contributed no samples. One window ran at a time. The runner reported no test processes left after cleanup.

Iced used 8.46–9.14 MiB less idle proportional memory than Slint across the four matched comparisons. Slint was the only candidate that exposed the expected controls when accessibility was enabled on an isolated bus. Both results matter for a reply window that needs to open quickly and be usable with assistive technology.

## What ran

- The UI and mock came from [8fa581d](https://github.com/Geek-Cheth/veylpost/commit/8fa581d2a6f3ced77371509832f592ac4089a823). The [native probe](../native.py) and process sampler came from [f0d2506](https://github.com/Geek-Cheth/veylpost/commit/f0d25060b8386dd6cfcecbb56f3960cc68067d98). The later [Slint live region](https://github.com/Geek-Cheth/veylpost/commit/eb8458e098521bf6eb041bea97c1c17b25fbcf83) was absent from the tested application. Iced, the mock, manifests and dependency lockfile were unchanged between those revisions.
- Ubuntu 26.04.1 LTS, Linux 7.0.0-48-generic x86_64, GNOME Shell 50.1, AMD Ryzen 7 250 with 16 logical CPUs, 14 GiB reported RAM and about 3 GiB available. The X11 client ran under XWayland in the same Wayland login. These results do not describe a standalone Xorg session.
- Rust and Cargo 1.100.1, `cargo build --locked --release --workspace -j 2`, Slint software and Iced Tiny Skia. The mock was a separate child process. Each memory value includes the application and its observed descendants. The desktop, compositor, probe and external accessibility services are outside the tree.

## Native memory and idle CPU

The first pass used three launches per row for a single snapshot two seconds after launch. The second used another three launches per row for repeated samples at approximately 25 ms intervals during a two-second idle window after 350 ms of settling. The two passes are separate. All 24 sampled runs retained at least two processes and passed teardown checks.

Snapshot and idle memory are medians in MiB. The peak column reproduces the runner’s reported peak PSS in MiB. CPU is percent of one logical core. Short-lived helpers can disappear between scans. A median of zero over these short windows cannot establish sustained zero CPU use.

| Display | Window | Toolkit | Snapshot PSS / RSS | Idle PSS | Peak PSS | Idle RSS | Idle CPU % |
|---|---|---|---:|---:|---:|---:|---:|
| Wayland | Quick reply | Slint | 20.04 / 29.86 | 20.36 | 20.45 | 30.24 | 0.00 |
| Wayland | Inbox | Slint | 21.71 / 32.73 | 22.11 | 22.20 | 33.14 | 0.00 |
| Wayland | Quick reply | Iced | 11.20 / 18.17 | 11.25 | 11.32 | 18.26 | 0.44 |
| Wayland | Inbox | Iced | 13.30 / 21.48 | 13.35 | 14.31 | 21.57 | 0.00 |
| XWayland | Quick reply | Slint | 19.16 / 28.80 | 19.42 | 19.80 | 29.02 | 0.00 |
| XWayland | Inbox | Slint | 19.56 / 29.75 | 19.95 | 20.91 | 30.12 | 0.00 |
| XWayland | Quick reply | Iced | 10.24 / 16.96 | 10.28 | 10.66 | 17.05 | 0.00 |
| XWayland | Inbox | Iced | 11.47 / 18.76 | 11.49 | 11.55 | 18.84 | 0.45 |

## Accessibility

On the personal GNOME session, AT-SPI 2.60.4 was reachable, but both accessibility flags were off and Orca was inactive. The 24 snapshot checks therefore returned **unknown**. The runner left these settings unchanged.

For the last eight launches, a temporary D-Bus session enabled accessibility and the screen reader flag on the same physical displays. The probe matched the application PID before reading the control tree. Results were the same on both displays.

| Toolkit | Window | Tree | Nodes | Buttons / entries / labels | Matched control names |
|---|---|---|---:|---|---|
| Slint | Quick reply | present | 11 | 3 / 1 / 5 | cancel, reply, simulate, theme |
| Slint | Inbox | present | 17 | 3 / 0 / 12 | next, previous, theme |
| Iced | Quick reply | absent | 0 | 0 / 0 / 0 | none |
| Iced | Inbox | absent | 0 | 0 / 0 / 0 | none |

Slint registered on the first observation in each case. Iced had no tree after three observations in each case. The isolated bus established static registration only. It did not enable audible speech or establish focus order, status announcements, message navigation or input method behavior.

## Evidence and limits

These are summary values from the laptop runner. The per-launch files remain on the laptop in its ignored build directory. They are separate from the raw VM runs in this repository. The original timed idle pass used a local runner. The [passive probe](../README.md#passive-probe-on-a-logged-in-linux-desktop) reproduces the snapshot procedure.

The trial did not time first paint or interactive latency. No production daemon, live mail, notification delivery or cache was involved. Keep the [physical desktop checklist](../README.md#physical-desktop-acceptance) open for audible speech, keyboard focus and navigation, native input methods, clipboard and scaling. Retest the live region on the updated build before claiming it works on this desktop.

### SHA-256 of the tested executables

```text
61250902ec893832452e80c1846115251dfeae84466961b1192ab1fb9536b67a  veylpost-slint
475ecef047795284a1e5b97f754a050aeb871c6226005eb7d1c31b13af94f5d3  veylpost-iced
305c788552e82041db52b01a767b5a8f17e23fe1f7f06cd8869f3f3267ce4d74  veylpost-mock
```
