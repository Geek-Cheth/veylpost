# Comparing the three UI spikes

Build the [release workspace](../README.md) first. The Linux harness uses the Python standard library, python3-xlib, XTest, Xvfb and nested Weston. Use the distribution Python on Ubuntu 24.04. Install the additional test packages with your package manager.

```sh
apt install python3-xlib xauth xvfb weston dbus-daemon
benchmarks/run.sh --rounds 3 --idle 2 --probes 6 --accounts 5 > run.jsonl
python3 benchmarks/summary.py run.jsonl
```

The wrapper creates a private X server with no TCP listener. It redirects stdin from `/dev/null` so that xvfb-run cannot block while querying a terminal. It clears inherited display and input method addresses and starts a temporary session bus with automatic service activation disabled. It keeps progress on stderr even when an older xvfb-run merges output or a newer one closes file descriptor 3. Never inject events into your own desktop. The Wayland pass starts a temporary Weston kiosk compositor with the X11 backend, Pixman and the exact viewport size. DISPLAY is removed from the client environment during Wayland runs. X11 runs remove the Wayland variables. The tests require readable process smaps, normal font configuration and a 24-bit X display. Use `--backends x11` for an X-only host. Use `--accounts 1 5 10 20` to exercise routing variations. The synthetic workload always has 1,000 rows. The fake accounts do not open network connections.

## Method

1. Build once with Cargo’s default release optimizations. Stop build jobs and competing tests. Use the same host, fonts, session configuration and display sizes for all candidates. The order rotates by launch round. Each trial starts a new UI and a fresh mock provider, without flushing the OS page cache.
2. Start a monotonic clock before process creation. Wait for a visible 560×360 quick window or 840×600 inbox. Check for light background and antialiased text in the common header using XGetImage. For Wayland the observed surface is Weston’s X11 output. This approximates first visible content, including compositor delay. It does not measure cold disk startup, physical display or end-to-end notification delay.
3. A monitor walks every thread’s children recursively, deduplicating PIDs and summing PSS and RSS from Linux smaps_rollup. It records samples throughout startup, idle and interaction, sleeping 25 ms between scans. After 350 ms settling, take the median of idle samples. Peak is the highest observed simultaneous sum. Short-lived allocations and processes between samples can be missed. The X server, compositor, input driver and external OS services are outside the measured tree.
4. Compute percentages of one logical CPU from summed user and system ticks including reaped children over measured monotonic intervals. Idle includes cursor activity. The active interval includes deliberate spacing, key input, IPC, focus and rendering. With a 100 Hz clock and two-second idle window one tick is about 0.5 percentage points. A zero means no measured ticks. Do not infer a daemon CPU budget from this.
5. Use XTest to alternate F6 and observe the header color. Then type repeated x characters in the editor or issue Page Down, including the mock round trip. Time until a changed editor or first-row crop is observable, with 80 ms between probes. Timings include driver, polling, pixel transfer and scheduling costs. Cursor blinking and unrelated repaints can affect the first changed pixel. Treat small differences cautiously. Escape must return success and the application process group must disappear within a second of parent exit. Failed runs terminate with an error. Discard incomplete files.
6. Each output line records a launch. Preserve the raw JSON lines. The summary reports medians across launches for PSS, RSS, CPU and startup, the maximum sampled PSS, and pooled median and nearest-rank p95 key timings. Memory is in MiB in the table and KiB in the raw data. CPU is percent and times are milliseconds.

## Limits

A virtual display omits real input devices, panel refresh, the user’s window manager and a full desktop session. Do not pool protocols or compare unlike counters across operating systems. Recheck the shortlist on an actual supported desktop with input methods, a screen reader, DPI changes, clipboard, keyboard navigation and both themes. Long soaks, wakeups, live synchronization, real notification actions, disk and network costs, HTML and cache limits require later components.

## Interaction checks

Run `benchmarks/run.sh --clipboard` with xclip installed. This resizes each quick window to 640×420, pastes a synthetic multiline string containing Latin, Greek and Arabic text, replaces the clipboard with a sentinel and checks that copying the selection restores the expected UTF-8 bytes. The test uses the initial keyboard focus. No personal clipboard is accessed.

On Ubuntu with at-spi2-core, python3-dbus and dbus-daemon, run `benchmarks/accessibility.sh`. This starts a disposable session bus, accessibility registry and display, then counts accessible roles in each window. Set ATSPI_LIBEXEC if your distribution relocates the registry executables. A desktop frame alone means that no application tree was found in this test. A populated tree does not establish correct labels, tab order, announcement quality or assistive technology compatibility.

### Orca and IBus on the shortlisted prototypes

Run the following from an Ubuntu 24.04 test account with no running Orca instance. Use the locked release workspace and the Xvfb, Weston and AT-SPI packages listed above. The test never replaces an existing screen reader. Ubuntu Orca checks for other instances owned by the same user, even on other displays.

```sh
apt install openbox orca ibus xdotool xclip
benchmarks/accessibility.sh --desktop > desktop.jsonl
```

The wrapper starts a private display and a [D-Bus session](session.conf) with no service directories. The harness starts the accessibility services itself. This prevents D-Bus from launching unrelated services such as GPaste and desktop portals during the test. The test creates a temporary home and runs Orca in English with the audio server disconnected. The temporary Orca profile enables line buffering for its debug file. This lets the probe read generated speech during each observation window even when the Python runtime would otherwise buffer it until shutdown. The probe removes the private debug log on normal exit and reports only case identifiers, counts, known control names and booleans. Do not share debug logs. Never point the automation at a personal desktop.

- On X11, Openbox must activate the test process. The harness waits for the US IBus engine and XIM selection, then replaces the draft via Ctrl+Shift+U, 20ac, Enter. Selecting and copying must return the exact UTF-8 bytes for € after overwriting the clipboard with a sentinel. This covers one commit sequence. It leaves conversion candidates, cancellation and complex preedit behavior open.
- On nested Weston, only the client uses Wayland. The host screen reader and input driver run on Xvfb. There is no Wayland input method test. Each launch uses a new compositor to avoid sampling the previous window.
- On both displays, the registry lookup matches each launched PID. Counts use the AT-SPI roles for push button, entry and label. Ctrl+Enter in quick reply or Page Down in inbox must change the footer pixels. The test looks for “bytes” or “accounts” in Orca speech generated within 1.5 seconds of the action. It then sends six Tabs and two reverse Tabs. The [speech parser](orca_speech.py) matches the known labels and roles in the speech recorded for each key press. It accepts “push button” or “button” and requires the Reply field to have the “entry” role. A label and role can appear together or in consecutive speech records within that key press. Voice metadata and earlier announcements do not count. Escape must close the window successfully.
- A successful command means keyboard and input method checks passed and at least one prototype in each view and display provided an Orca reference. Inspect each row separately. An empty control list or missing application registration is an accessibility failure for that prototype. A changed footer alone cannot confirm the operation or its announcement. This test measures generated text, not audible speech, complete reading order or usability.

Run the parser tests without starting a desktop or Orca. The fixtures include combined and split speech, unexpected roles and unrelated utterances.

```sh
python3 -m unittest discover -s benchmarks -p 'test_*.py'
```

### Passive probe on a logged-in Linux desktop

Use a terminal in the desktop session and the release workspace with Ubuntu’s python3-dbus package. The probe opens one synthetic window and samples its process tree two seconds after launch. If no tree is available, it retries twice at half-second intervals. It does not send keys, capture the screen or read the clipboard. It checks the desktop accessibility flags without enabling a screen reader. For a manual check, add `--interactive` and close the window with Escape when finished.

```sh
/usr/bin/python3 benchmarks/native.py slint quick
/usr/bin/python3 benchmarks/native.py slint inbox
/usr/bin/python3 benchmarks/native.py iced quick
/usr/bin/python3 benchmarks/native.py iced inbox
```

The launcher chooses Wayland when WAYLAND_DISPLAY is set and removes DISPLAY from the client environment. Use `--backend x11` to force X11, which can mean XWayland on a Wayland desktop. Record the session and compositor separately. A running process alone cannot prove that its window presented a frame.

The probe checks AT-SPI bus ownership against the UI PID before reading controls, and outputs only counts and known synthetic control names. The output is marked `static_tree_only`. A missing tree is reported as `unknown` if either accessibility flag was disabled or unavailable at launch, or if the query failed. Even `absent` only records what the registry exposed during the observation window. A present tree does not confirm a visible frame, keyboard focus, announcements or audible speech. PSS and RSS are one process-tree snapshot in KiB after startup, separate from the repeated idle samples in the timed trials. A forced close after sampling is not a test of graceful shutdown.

### Physical desktop acceptance

Use a supported Ubuntu desktop with synthetic fixtures. Record the session, scale factor, input engine, screen reader version and commit. Use the launch commands in the [setup guide](../README.md) and interact manually. Keep the automated driver on its private display.

1. With Orca enabled before launch, confirm that window titles, the sender, subject and reply field are understandable without sight. Repeat after enabling Orca while the window is open.
2. Check each control in both directions with Tab and Shift+Tab. Confirm a visible focus indicator, correct spoken names, no focus traps and one activation per keypress. Check the accessible status after simulation, empty draft rejection and inbox paging.
3. Compose, select a candidate, cancel and commit with the desktop input method. Verify that Enter used to choose a candidate does not simulate a reply. Check multiline editing, mixed scripts, zoom and focus return after changing windows.
4. Read the first and last visible messages after paging in both directions. Check that no stale row or other account is announced. Close with Escape and confirm that the window and mock exit. Report failures with synthetic reproduction steps only.
