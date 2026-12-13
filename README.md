# Veylpost

A notification-first desktop email client in early development. The goal is to monitor multiple accounts locally while keeping both the inbox and quick reply closed until needed. Linux comes first.

**Phase 0 only.** These are independent frontend experiments with a synthetic mailbox. They cannot connect to Gmail, send mail, store credentials or deliver notifications. The production toolkit is undecided. There is no release binary.

On a [physical Ubuntu laptop](benchmarks/results/ubuntu-laptop.md), Iced used about 9 MiB less idle proportional memory than Slint. Only Slint exposed its editor and buttons with accessibility enabled. The [Orca 50.3 keyboard checks](benchmarks/results/ubuntu-laptop.md#verified-keyboard-announcements) confirmed Slint’s control names and status announcements on private displays. We recommend Slint software, pending [interactive desktop testing](benchmarks/README.md#physical-desktop-acceptance) and maintainer approval. See the [frontend evaluation](docs/adr/0002-frontend.md) for the tradeoffs and [measurement archive](benchmarks/results/README.md) for the earlier experiments.

## Try the experiments

Use stable Rust with rustfmt and Clippy. The reference build uses Rust 1.100.1 and Ubuntu 24.04 x86-64. Install these packages with your distribution’s package manager.

```sh
apt install build-essential cmake pkg-config libx11-dev libxext-dev libxft-dev \
  libxinerama-dev libxcursor-dev libxrender-dev libxfixes-dev libxrandr-dev \
  libpango1.0-dev libcairo2-dev libfontconfig-dev libwayland-dev wayland-protocols \
  libxkbcommon-dev libxkbcommon-x11-0 libdbus-1-dev fonts-dejavu-core
```

Build from the repository root. The default workspace build includes only the mock. A full release build compiles three UI toolkits and can take several minutes.

```sh
cargo test --locked
cargo build --workspace --release --locked
target/release/veylpost-slint quick 5
target/release/veylpost-iced inbox 5
target/release/veylpost-fltk quick 5
```

Each executable accepts `quick` or `inbox` followed by an optional synthetic account count from 1 to 20. The limit applies to this generator only. Keep `veylpost-mock` beside the executables. Run from a trusted build directory and use synthetic text only.

- **Quick reply** edits a multiline draft. Ctrl+Enter displays the size locally. Nothing is sent.
- **Inbox** shows ten of 1,000 messages at a time. Use ↑ and ↓ for single rows or Page Up and Page Down for ten.
- **Both** use F6 for light/dark mode and Escape to close. Closing also ends the mock process. No autostart or persistent cache is installed. Remove build artifacts with `cargo clean`.

## Project guide

Read the [master plan](LOCAL_MAIL_MASTER_PLAN_V2.md), [workspace design](docs/adr/0001-workspace.md), [dependency review](docs/dependencies.md), [benchmark instructions](benchmarks/README.md) and [frontend evaluation](docs/adr/0002-frontend.md). Contributions and measurements on other machines are welcome. See [contributing](CONTRIBUTING.md) and [security reporting](SECURITY.md).

## License

Veylpost’s own work is licensed under the [GNU General Public License version 3 only](LICENSE) (`GPL-3.0-only`). You may use it commercially, modify it, fork it and redistribute it in compliance with the license. If you distribute a covered derivative, preserve the applicable notices and GPL freedoms, including corresponding source obligations for binaries. See [third-party notices](THIRD_PARTY_NOTICES.md) and the separate [branding policy](BRANDING.md).
