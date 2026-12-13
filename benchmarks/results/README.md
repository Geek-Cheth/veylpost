# Linux reference runs · 2026-12-13

See the separate [physical Ubuntu desktop report](ubuntu-laptop.md) for GNOME Wayland and XWayland results.

The runs below used a shared, virtualized development host. Results indicate where to investigate. They cannot establish laptop battery life or production budgets.

- Ubuntu 24.04.5 LTS x86_64, Linux 6.8.0-147-generic, KVM, 4 AMD EPYC virtual CPUs and 7.76 GiB RAM. No CPU pinning or filesystem cache flush. Other host activity was possible.
- Rust 1.100.1 (20ddd0171), Cargo release profile, CMake 3.28.3, GCC 13.3.0, Pango 1.52.1, Python 3.12.3. The [workspace manifest](../../Cargo.toml) and lockfile fix the crate versions and features. System font DejaVu Sans Book. Build and display dependencies were staged in a user-local prefix from Ubuntu packages. No system installation is required at runtime beyond the linked libraries and fonts.
- Private 1280×900×24 Xvfb display at 96 DPI. Weston 13 kiosk shell in a nested X11 window using Pixman for Wayland runs. No desktop shell, screen reader or real accounts in the timed trials. CPU counters run at 100 ticks/second. Captured per-launch data includes peak RSS, timings and process counts.
- [Main runs](linux.jsonl) use five synthetic accounts and three launches per cell, each with six theme switches and six typing or paging probes. [Account variations](accounts.jsonl) use one shorter X11 launch per extra configuration to check routing and execution. Keep these out of the main statistics.

From the repository root after a locked release build, run the following commands on an otherwise idle host. See [method and limitations](../README.md). The binary digests identify the exact executables used in this run. Different toolchains, build paths or native libraries may change the digests.

```sh
benchmarks/run.sh --rounds 3 --idle 2 --probes 6 --accounts 5 > linux.jsonl
benchmarks/run.sh --backends x11 --rounds 1 --idle .5 --probes 2 --accounts 1 10 20 > accounts.jsonl
python3 benchmarks/summary.py linux.jsonl
```

```text
854d0eb6abdd0ceb005df38d71b652a0605edb7e7b901a2b8d2900ad280890fd  target/release/veylpost-slint
d2cb8d8165830c32384b63aaf14add77091cd71f75fc095069ad4233a4a2ff39  target/release/veylpost-iced
91ee3b14af69182fc0091089fdfb15d1e92c08c562bbf8e74f30c292c4e07d13  target/release/veylpost-fltk
9aebe26349fd398cef7c7071d97235531453341cf75475fb4845813785e91b60  target/release/veylpost-mock
```

## Follow-up probes

Two large input observations motivated longer sequences in every toolkit. The [X11 typing](typing.jsonl) and [Wayland paging](paging.jsonl) trials use 30 probes per launch. One startup in the paging trial exceeded a second, so the [additional startup trials](startup.jsonl) repeat the three Wayland inboxes five times with a shorter idle window. These are separate experiments. Their CPU windows and input distributions differ from the original run.

```sh
benchmarks/run.sh --backends x11 --modes quick --rounds 1 --idle 1 --probes 30 > typing.jsonl
benchmarks/run.sh --backends wayland --modes inbox --rounds 1 --idle 1 --probes 30 > paging.jsonl
benchmarks/run.sh --backends wayland --modes inbox --rounds 5 --probes 2 --idle .35 > startup.jsonl
```

## Desktop accessibility

The [desktop protocol](../README.md#orca-and-ibus-on-the-shortlisted-prototypes) runs separately from resource measurements. The same Ubuntu VM used Openbox 3.6.1, Orca 46.1, AT-SPI 2.52.0, IBus 1.5.29 and Weston 13. The desktop helpers came from Ubuntu packages. For this user-local installation the IBus simple engine component pointed to the extracted executable. The optional desktop portal failed to autostart and the XIM bridge warned about an unsupported event type. The active engine and committed text were checked directly.

Early harness trials had an IBus startup race and a missed Slint shortcut after input method composition. A separate X11 diagnostic reproduced a missing repaint with zero delay between modifier and Return. Spacing the key events produced a repaint. The published protocol waits for the XIM selection and active engine and uses an 85 ms xdotool delay for the shortcut. Rapid key combinations remain a limitation to test on hardware. The published files are complete protocol runs. Do not include their timings in the performance comparison.

The [baseline](desktop-baseline.jsonl) uses binaries from commit `8fa581d` with the hashes listed above. Both clients passed the X11 Unicode commit check. Both footers repainted in each session. Iced exposed no tree in any of its four cases. Slint exposed all three named buttons in each case and the Reply entry on both displays. Orca did not generate a recognizable status announcement for either client in the action window.

The [follow-up](desktop-live.jsonl) uses the same harness with a polite live region on the Slint footer. The Iced and mock digests stayed the same. The new Slint executable has SHA-256 `553f177349a2e732ab2c8b5ff3ed876d6dedfe562b2a0a8916eced84ec951cf8`. To reproduce the baseline, build commit `7b73e67`, which contains the harness and original Slint source. For the changed behavior, use the revised source and rebuild. Run the following after each build.

```sh
benchmarks/accessibility.sh --desktop > desktop.jsonl
```

After all accessibility services exit, use the following command for the [Slint performance follow-up](slint-live.jsonl). This is a separate measurement without a running screen reader. It cannot measure the incremental cost of an assistive technology session or isolate a causal effect of one source change on a shared host.

```sh
benchmarks/run.sh --tools slint --rounds 3 --idle 2 --probes 6 --accounts 5 > slint-live.jsonl
python3 benchmarks/summary.py slint-live.jsonl
```

### Checking the resource change

In the first twelve launches after the change, median idle PSS was 16.40–17.82 MiB across the four cases. Median startup was 173.3–207.8 ms and active CPU was 10.63–19.76% of one logical core. The latter two ranges were higher than in the earlier Slint trials. To control for changing host conditions we repeated both binaries in the same session.

For the [paired comparison](slint-paired.jsonl), keep a copy of the original Slint executable from the baseline build. Name it `target/release/veylpost-slint-baseline` next to the current release binaries. Verify both digests and use the same mock for both. The extra toolkit argument only changes which executable the harness launches. The default comparison remains unchanged.

```sh
sha256sum target/release/veylpost-slint-baseline target/release/veylpost-slint target/release/veylpost-mock
benchmarks/run.sh --tools slint-baseline slint --rounds 4 --idle 2 --probes 6 --accounts 5 > slint-paired.jsonl
python3 benchmarks/summary.py slint-paired.jsonl
```

The app pairs alternate launch order within each display and window to balance the first launch. Each cell includes four paired rounds. These are fresh processes with warm caches, no active screen reader and a dedicated mock child per launch. Keep these results separate from the original three-way comparison.
