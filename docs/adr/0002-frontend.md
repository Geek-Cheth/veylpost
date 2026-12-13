# ADR 0002 · Frontend evaluation

**Updated on 2026-12-13.** The maintainer approved a further Iced experiment. The [desktop accessibility results](#desktop-accessibility-on-2026-12-13) and [GNOME follow-up](#physical-ubuntu-desktop) block production selection of the current Iced build. No toolkit is locked.

## Initial recommendation from resource measurements

Advance **Iced with Tiny Skia** to desktop validation. It had the smallest idle process-tree PSS on nested Wayland in both windows and the lowest RSS across all four comparisons. On X11 it used 1.42 MiB more PSS for quick reply and 2.57 MiB more for inbox than FLTK, while reaching visible text sooner in both views. This is a useful compromise for a Linux-first, multi-platform project with no GPU requirement. Its unresolved accessibility gap is material. Validate keyboard access, IME and assistive technology before committing to it.

Keep **Slint software** as the alternative if accessible controls cannot be delivered with Iced at reasonable cost. It exposed a Linux accessibility tree in the probe. Its measured quick window cost about seven additional MiB of PSS relative to Iced on both protocols, and the tested graph has more maintenance warnings. GPL-3.0-only fits the chosen project license.

**FLTK** merits consideration on X11. It had the smallest X11 PSS, very low observed idle CPU, and the lowest active CPU in three of four cells. On Wayland its advantage in PSS reversed. It also brings a native C++ build, different rendering stacks across display systems and an unresolved accessibility gap. No candidate wins every workload.

## Measurements

The [method](../../benchmarks/README.md), [host and binaries](../../benchmarks/results/README.md) and [raw trials](../../benchmarks/results/linux.jsonl) are part of this decision. Each row includes three fresh process launches with warm OS caches, a five-account mock and one on-demand window. PSS and RSS are idle medians in MiB. Peak is the largest sampled sum of PSS. CPU is percent of a logical core. Startup, theme and input times are milliseconds. Input measures typing in quick reply and Page Down in the inbox. Each p95 has only 18 observations, so nearest rank selects the maximum.

| Display | Mode | Accounts | UI | Runs | PSS | RSS | Peak PSS | Startup | Idle CPU | Active CPU | Theme | Input | Input p95 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wayland | inbox | 5 | fltk | 3 | 13.95 | 24.83 | 14.03 | 122.1 | 0.00 | 5.63 | 18.1 | 18.4 | 23.8 |
| wayland | inbox | 5 | iced | 3 | 11.20 | 17.96 | 12.16 | 116.2 | 0.00 | 8.09 | 21.9 | 23.6 | 113.9 |
| wayland | inbox | 5 | slint | 3 | 17.77 | 25.10 | 18.73 | 126.6 | 0.00 | 8.97 | 23.9 | 19.9 | 36.6 |
| wayland | quick | 5 | fltk | 3 | 10.80 | 21.11 | 11.10 | 120.0 | 0.00 | 2.87 | 17.0 | 17.6 | 31.5 |
| wayland | quick | 5 | iced | 3 | 9.49 | 15.07 | 9.89 | 115.6 | 0.50 | 3.87 | 17.2 | 16.2 | 23.7 |
| wayland | quick | 5 | slint | 3 | 16.67 | 22.88 | 17.05 | 106.1 | 0.50 | 6.06 | 20.2 | 16.1 | 21.5 |
| x11 | inbox | 5 | fltk | 3 | 8.14 | 17.96 | 8.20 | 115.3 | 0.00 | 3.79 | 5.2 | 6.0 | 15.6 |
| x11 | inbox | 5 | iced | 3 | 10.71 | 16.86 | 11.68 | 94.1 | 0.00 | 7.23 | 8.6 | 8.3 | 13.4 |
| x11 | inbox | 5 | slint | 3 | 17.06 | 23.75 | 18.20 | 109.2 | 0.00 | 8.88 | 16.4 | 7.8 | 23.7 |
| x11 | quick | 5 | fltk | 3 | 8.12 | 17.94 | 8.19 | 109.5 | 0.00 | 4.22 | 6.1 | 6.8 | 86.0 |
| x11 | quick | 5 | iced | 3 | 9.54 | 15.07 | 9.68 | 85.6 | 1.00 | 3.46 | 7.5 | 6.1 | 8.3 |
| x11 | quick | 5 | slint | 3 | 16.59 | 22.73 | 16.75 | 102.1 | 0.50 | 8.96 | 16.1 | 4.0 | 26.8 |

All 18 quick windows showed the header within 207.1 ms and the 18 inbox windows within 161.8 ms. These satisfy the numerical thresholds for this narrow test. The specification’s cold-start and combined daemon budgets remain unverified. Even the apparent reversal between window sizes can reflect noise on a shared VM. Do not extrapolate two-second tick counts to day-long CPU use.

The harness sampled two or three processes per launch, including the mock child and any extra descendants found during a scan. It checked for process-group exit after Escape. The [additional X11 launches](../../benchmarks/results/accounts.jsonl) exercised one, ten and twenty accounts alongside the primary five-account sample. This checks UI routing and paging with fixed synthetic data. Real mailboxes would add storage, connections and synchronization.

## Interaction and validation

All three experiments use the same fixture, draft, DejaVu Sans request, Unicode icons, window sizes, ten-row viewport, F6 theme shortcut, navigation and local simulation. Native controls, text metrics and spacing differ. The 1,000 messages are virtualized with a fixed ten-row window moved by one row or a page. This limits the comparison to keyboard and button paging. It does not test continuous inertial scrolling.

Release builds, rustfmt, strict Clippy, the workspace test suite and the license inventory comparison passed locally. Three mock tests cover account/ID collisions for four account counts, bounded paging, UTF-8 output and malformed requests. Both modes were driven under Xvfb and Weston. Initial smoke runs exposed an unfocused Slint inbox and a Ctrl+Enter newline in FLTK. Both were corrected before the measured runs. On X11 all three initially focused the editor and passed byte-exact clipboard copy and paste after resizing. The test string contains Latin, Greek and Arabic text. Text round trips do not establish correct bidirectional shaping or IME composition.

In a separate Xvfb run at 192 DPI with Xft.dpi set to 192, every toolkit doubled the window dimensions to 1120×720 and 1680×1200. This verifies initial geometry only. The isolated AT-SPI registry saw a window, labels, three buttons and an entry in Slint quick reply, and labels and buttons in the inbox. Only the desktop frame appeared for Iced and FLTK. Confirm with a real screen reader and a real input method on a supported desktop. An absent tree in this configuration is a blocker for accessible use until resolved.

A separate, untimed process trace of Wayland inbox startup revealed brief dbus-send, gsettings and fc-match invocations in Slint and Iced. The FLTK trace showed the provider only. The monitor follows every discoverable descendant, but the 25 ms sampling interval cannot guarantee capture of each short helper’s maximum footprint. The reported peaks are lower bounds. Traced runs are excluded from timings.

## Outliers and next gate

In a separate 30-probe follow-up, FLTK X11 typing p95 was 16.6 ms and Iced Wayland paging p95 was 62.1 ms. Slint paging reached 86.7 ms p95 on that same display. The [longer sequences](../../benchmarks/results/README.md#follow-up-probes) show meaningful variation. The Iced Wayland inbox also took **1,186.7 ms** to show its header once, exceeding the experimental one-second target. The cause is unresolved.

Five additional Wayland inbox launches per toolkit produced startup ranges of 95.4–126.4 ms for Iced, 114.1–142.8 ms for Slint and 117.4–196.8 ms for FLTK. The slow Iced launch remains in the published data. Avoid inferring reliable tail latency from this sample.

Before locking a frontend, check cold starts, input methods, keyboard-only flows and screen reader output on a physical Ubuntu desktop. Evaluate combined memory again when the daemon exists. Record the maintainer’s explicit production selection here and in the master plan.

## Desktop accessibility on 2026-12-13

The maintainer approved **evaluating Iced further, with Slint as the fallback**. The production choice remains open. The initial Orca run used a virtual desktop. We used the original Linux release binaries, a private desktop session, the Orca 46.1 screen reader and an AT-SPI 2.52 registry. Openbox managed the X11 windows. For Wayland we ran the clients in nested Weston. See the [protocol](../../benchmarks/README.md#orca-and-ibus-on-the-shortlisted-prototypes) and [results](../../benchmarks/results/README.md#desktop-accessibility).

**Iced fails the screen reader check in this build.** Neither window registered an application tree on either display. Orca produced no named controls. The locked Iced 0.14.0 and iced_winit 0.14.1 manifests expose no AccessKit feature, and their selected Linux dependency graph contains no AccessKit or AT-SPI bridge. A keyboard shortcut cannot supply missing controls, roles, text editing semantics and focus events. Do not commit to an application-specific accessibility bridge before comparing its implementation, maintenance and runtime cost with the fallback.

Slint registered both windows. The reply window exposed an entry, five labels and three buttons. The inbox exposed twelve labels and three buttons. Label counts alone do not establish whether a screen reader user can navigate individual messages or understand which account and row is selected.

Both editors committed the expected UTF-8 bytes for € through IBus on X11. All eight test cases changed the footer after Ctrl+Enter or Page Down and exited with Escape. In the original builds, Orca did not generate the expected status wording in the 1.5 seconds after the action. These checks observe Orca’s speech generation with audio disabled. They leave native Wayland input methods, physical desktop behavior and full keyboard navigation open.

### Revised recommendation

Advance **Slint software to physical desktop validation**. The change from the initial recommendation follows a concrete functional difference. Without a discoverable editor, a screen reader user cannot reliably navigate or edit an Iced reply. The measured memory savings do not justify accepting that limitation. Reconsider Iced if an accessible implementation can demonstrate the same functions within the resource targets. No framework is approved for production.

Adding a polite live region to Slint’s existing status label produced the expected Orca output in all four cases. The same test detected no status announcements in the four original Slint cases. The Iced binary stayed unchanged and again exposed no controls. The [before](../../benchmarks/results/desktop-baseline.jsonl) and [after](../../benchmarks/results/desktop-live.jsonl) files preserve every case. A positive result identifies the expected status keyword. It does not verify pronunciation, word order or interruption behavior.

Use the [manual checklist](../../benchmarks/README.md#physical-desktop-acceptance) for the remaining desktop checks. Prioritize message navigation, fast shortcuts immediately after composition, real speech, native Wayland input methods and focus return. Test cold startup separately. Keep Phase 0 open until the maintainer reviews this evidence and approves a production toolkit.

### Performance after adding status announcements

The first [twelve revised launches](../../benchmarks/results/slint-live.jsonl) had higher CPU and startup measurements than the earlier three-way trial. To check that observation, we ran the original and revised binaries in [alternating order](../../benchmarks/results/README.md#checking-the-resource-change). The original and revised UI processes used the same mock executable. All measurements below include the mock. Orca was stopped during these trials.

On X11, quick reply startup was slower with the revised executable in each of the four pairs. The median within-pair increase was 60.5 ms. On nested Wayland the median within-pair change was a decrease of 35.0 ms. This is a reason to investigate X11 startup on dedicated hardware. These small samples do not establish that the new accessibility property caused the difference. The column medians below are computed separately for each binary and can differ from the median of the paired differences.

| Display | Mode | Accounts | UI | Runs | PSS | RSS | Peak PSS | Startup | Idle CPU | Active CPU | Theme | Input | Input p95 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wayland | inbox | 5 | slint | 4 | 17.69 | 25.03 | 18.81 | 176.8 | 0.00 | 11.39 | 28.9 | 22.2 | 47.8 |
| wayland | inbox | 5 | slint-baseline | 4 | 17.62 | 24.95 | 18.65 | 167.0 | 0.00 | 10.16 | 31.1 | 23.5 | 55.4 |
| wayland | quick | 5 | slint | 4 | 16.51 | 22.68 | 17.04 | 140.1 | 1.00 | 9.97 | 28.9 | 17.8 | 33.3 |
| wayland | quick | 5 | slint-baseline | 4 | 16.60 | 22.79 | 17.09 | 161.9 | 0.25 | 10.48 | 30.3 | 17.1 | 32.9 |
| x11 | inbox | 5 | slint | 4 | 17.00 | 23.70 | 17.89 | 93.3 | 0.00 | 12.65 | 17.3 | 12.2 | 45.6 |
| x11 | inbox | 5 | slint-baseline | 4 | 17.09 | 23.78 | 18.01 | 98.1 | 0.00 | 10.62 | 17.5 | 7.2 | 22.0 |
| x11 | quick | 5 | slint | 4 | 16.49 | 22.64 | 16.65 | 146.7 | 0.50 | 9.11 | 16.7 | 5.4 | 8.6 |
| x11 | quick | 5 | slint-baseline | 4 | 16.46 | 22.59 | 16.58 | 87.0 | 0.00 | 9.42 | 17.2 | 5.4 | 11.4 |

Median idle PSS differed by less than 0.1 MiB between the two builds in each case. Active CPU was higher for the revised inbox on both displays and slightly lower for quick reply. On X11 the revised inbox also had a higher paging p95 (45.6 ms versus 22.0 ms). Recheck those costs alongside the quick reply startup on dedicated hardware before drawing a conclusion about responsiveness.

## Physical Ubuntu desktop

The [physical desktop measurements](../../benchmarks/results/ubuntu-laptop.md) strengthen the recommendation to test Slint interactively. On Wayland, Iced used 11.25 MiB for quick reply and 13.35 MiB for the inbox. Slint used 20.36 and 22.11 MiB respectively. The measurements include the synthetic provider. They cannot establish the eventual daemon budget.

The GNOME session had accessibility disabled. In a separate accessibility session on the native displays, Slint exposed the expected controls on both Wayland and XWayland. Iced exposed no application tree. These findings reproduce the earlier static control difference on hardware. The application revision predates Slint’s live region fix. The test provides no evidence of audible announcements on that desktop.

A [separate laptop run](../../benchmarks/results/ubuntu-laptop.md#private-displays-on-the-same-laptop) used the revised build on private software displays. Slint showed content 5.1–22.7 ms sooner and used 8.18–10.05 MiB more proportional memory than Iced. Iced changed themes faster. Input medians were similar, but the slowest Xvfb inbox page took 18.9 ms for Slint and 5.8 ms for Iced. Three launches per combination are too few to predict real-world tail latency. The private desktop clipboard checks passed for all three toolkits.

The [Orca 50.3 recheck](../../benchmarks/results/ubuntu-laptop.md#verified-keyboard-announcements) confirmed the earlier Orca 46.1 observations. On both private displays the revised Slint build supplied all expected button names, the reply entry and the action status keyword. Iced repainted the footer but supplied none of those speech results. Both editors accepted the X11 Unicode commit. This evidence favors Slint despite its higher idle memory cost.

**Recommendation awaiting maintainer approval.** Prefer Slint software. Verify the revised client’s navigation and announcements with a screen reader, native composition, focus return and startup on hardware. Reconsider Iced if it can provide an accessible editor and controls with a measured resource advantage. No framework is locked.
