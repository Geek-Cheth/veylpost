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

## Private displays on the same laptop

The follow-up used [f0d2506](https://github.com/Geek-Cheth/veylpost/commit/f0d25060b8386dd6cfcecbb56f3960cc68067d98) including the Slint live region fix. It ran on Xvfb and nested Weston 14.0.2 with Pixman. These are software display timings on the laptop. They cannot establish physical GNOME latency or cold startup. Do not pool them with the desktop results above.

The runner completed 24 launches with five synthetic accounts, three repetitions per row, two idle seconds and six probes per action. The [measurement protocol](../README.md#method) reports median proportional and resident memory in MiB, maximum sampled peak PSS in MiB, CPU as a percentage of one core and times in milliseconds. Input means typing for quick reply and paging for the inbox. With 18 observations per row the nearest-rank input p95 is the slowest observed action.

| Display | Window | Toolkit | PSS | RSS | Peak PSS | Startup | Idle CPU % | Active CPU % | Theme | Input | Input p95 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Weston | Inbox | Iced | 12.28 | 20.28 | 13.34 | 82.2 | 0.00 | 4.38 | 14.0 | 14.2 | 16.1 |
| Weston | Inbox | Slint | 20.46 | 30.64 | 21.45 | 72.7 | 0.00 | 4.30 | 20.2 | 12.9 | 19.0 |
| Weston | Quick reply | Iced | 10.53 | 17.30 | 11.08 | 75.9 | 0.50 | 2.44 | 13.1 | 12.2 | 14.9 |
| Weston | Quick reply | Slint | 20.18 | 29.18 | 20.99 | 70.8 | 0.50 | 3.23 | 20.1 | 11.1 | 12.3 |
| Xvfb | Inbox | Iced | 11.81 | 19.13 | 12.56 | 57.0 | 0.00 | 3.94 | 3.7 | 4.1 | 5.8 |
| Xvfb | Inbox | Slint | 20.37 | 29.91 | 21.03 | 42.9 | 0.00 | 3.68 | 16.8 | 3.2 | 18.9 |
| Xvfb | Quick reply | Iced | 10.59 | 17.31 | 10.75 | 61.5 | 0.50 | 1.82 | 3.0 | 1.9 | 3.3 |
| Xvfb | Quick reply | Slint | 20.64 | 29.64 | 20.81 | 38.8 | 0.00 | 3.46 | 16.3 | 1.9 | 3.4 |

Slint displayed initial content 5.1–22.7 ms sooner across these four comparisons. Iced used 8.18–10.05 MiB less proportional memory and switched themes faster in each case. Median input latency alone hides the 18.9 ms slowest Slint inbox action on Xvfb. These small samples support follow-up testing, especially for paging.

All three prototypes passed the multilingual clipboard round trip on Xvfb. The static accessibility check found Slint’s reply entry and three buttons, plus three inbox buttons. Neither Iced nor FLTK registered controls. The initial Orca 50.3 run stopped before testing any prototype when the disposable session activated GPaste and its empty clipboard history caused an error.

Ubuntu 26.04’s xvfb-run closed file descriptor 3, which the original shell wrappers used for diagnostics. The runner invoked the Python programs directly inside private displays for this batch. To repeat the workload with the revised wrappers, use the following commands after a locked release build.

```sh
benchmarks/run.sh --tools slint iced --rounds 3 --idle 2 --probes 6 --accounts 5 > run.jsonl
python3 benchmarks/summary.py run.jsonl
benchmarks/run.sh --clipboard
benchmarks/accessibility.sh
```

The follow-up also checked the earlier files on the laptop. Both 24-row summaries matched their per-launch data across all eight combinations. The eight isolated accessibility observations matched the results above. Raw measurements remain in the laptop’s ignored build directory.

The revised Slint executable had SHA-256 `927c998ea9a707ae67b0b9c4793a892c965410328040bd967770de8602a513f2`. The Iced and mock digests were unchanged. The FLTK clipboard and accessibility checks used `b2b6b4dea0c4f5907fff2f80d06b5e65b6049385b5c514506f2bcf5bc65d0633`.

## Launcher verification on Ubuntu 26.04

With [a906141](https://github.com/Geek-Cheth/veylpost/commit/a9061417f53f707ac287cda662918a0a5378c700), a single Slint quick reply on private Xvfb produced one parseable JSON line on stdout and progress on stderr. This short launcher check is excluded from the 24 timing trials.

The private bus prevented GPaste activation. Orca 50.3 started, but the desktop probe timed out before launching a client. In a separate diagnostic, the debug file was empty for six seconds. When Orca stopped, it wrote 67,681 bytes including its startup announcement timestamped about 2.6 seconds after launch. A ten-second timeout could therefore miss speech that Orca had already generated.

The [desktop probe](../desktop.py) now sets line buffering in a disposable Orca profile. It leaves the installed reader and the user's profile untouched. The ten-second startup limit and 1.5-second action observation window are unchanged. A timeout before application launch provides no evidence about either toolkit.

## Orca 50.3 speech records

The [first complete run](ubuntu-orca50-initial.jsonl) with line buffering on [ef08576](https://github.com/Geek-Cheth/veylpost/commit/ef08576a5b8dee970da114c0d6fd44e3e9764531) reached all eight cases and exited with status 1. Both X11 editors committed the expected Unicode character. All eight actions repainted the footer. Slint registered its controls and generated the expected status keywords in all four cases. Iced registered no controls and generated no matching status speech.

The command failed its control reference check. The original parser expected a label and “push button” or “Reply entry” on a single line. In the laptop diagnostic, Orca 50.3 spoke labels and roles using different voices and logged them separately. AT-SPI 2.60.4 supplied the shorter role name “button”. The empty control lists therefore cannot establish that Orca omitted those announcements. The original rows remain unmodified.

The [revised check](../README.md#orca-and-ibus-on-the-shortlisted-prototypes) accepts both role names and adjacent records from a single Tab or Shift+Tab observation. The saved summaries omit speech text, so we ran the check again.

## Verified keyboard announcements

The [eight new observations](ubuntu-orca50.jsonl) used the [eb1e7e8 harness](https://github.com/Geek-Cheth/veylpost/commit/eb1e7e804cf8ac2659440f55377e9ceef46cd44b) and the same release executables built from `f0d2506`. Orca 50.3 and AT-SPI 2.60.4 ran on private Xvfb and nested Weston. The command completed in 95 seconds with exit status 0 and empty stderr. The harness requires at least one complete control reference per window and display. Slint supplied all four references.

| Observation | Slint software | Iced Tiny Skia |
|---|---|---|
| Registered application tree | 4 of 4 | 0 of 4 |
| All three expected buttons identified during Tab navigation | 4 of 4 | 0 of 4 |
| Reply entry identified in quick reply | 2 of 2 | 0 of 2 |
| Expected status keyword generated after the action | 4 of 4 | 0 of 4 |
| Visible footer changed | 4 of 4 | 4 of 4 |
| X11 input method committed € | 1 of 1 | 1 of 1 |

Only the control and reply speech fields changed from the [original laptop rows](ubuntu-orca50-initial.jsonl). The new rows match the [Orca 46.1 reference](desktop-live.jsonl) byte for byte. The two runs used different environments and versions. This agreement covers only the recorded observations. Audio was disabled. Native GNOME speech, complete focus order, reading individual messages and native Wayland composition remain unverified.

The first launcher attempt stalled in `stty size` before Xvfb or the probe started. The completed command was `benchmarks/accessibility.sh --desktop </dev/null`. The shared wrapper now redirects stdin itself. A temporary in-memory observer checked for missed synthetic labels. The runner reported no missed labels, saved no raw speech logs and removed its test processes and temporary profile.
