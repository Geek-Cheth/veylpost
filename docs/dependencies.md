# Phase 0 dependency review

Checked on 2026-12-13 against Cargo’s sparse registry, the downloaded manifests and the resolved x86_64 Linux graph. Versions below are an observation on this host. Only the prototype packages are pinned. The release profile uses Cargo defaults. The workspace uses edition 2024 and resolver 3. No async runtime, HTTP library, database or MIME parser is a direct dependency of the mock.

## Direct candidates

| Crate | Version | Declared minimum Rust | Features enabled with defaults off | License route |
|---|---|---|---|---|
| [slint](https://docs.rs/crate/slint/1.19.1/features) | 1.19.1 | 1.95 | std, compat-1-2, backend-winit, renderer-software, software-renderer-systemfonts, accessibility | GPL-3.0-only |
| [iced](https://docs.rs/crate/iced/0.14.0/features) | 0.14.0 | 1.88 | tiny-skia, thread-pool, advanced-shaping, x11, wayland | MIT |
| [fltk](https://docs.rs/crate/fltk/1.5.24/features) | 1.5.24 | 1.71 | no-images, use-wayland | MIT bindings, FLTK exceptions for native library |

Slint includes the AccessKit bridge and system fonts. The harness requests winit software. Iced uses iced_tiny_skia 0.14.1. FLTK builds cfltk and FLTK 1.4.5 from the crates’ source with CMake 3.28 or later, Pango and both Linux display backends. No precompiled FLTK download is used. The absence of a GPU dependency in the selected graph matters more than the presence of optional packages in Cargo.lock. The [Linux inventory](linux-licenses.txt) has 367 unique third-party package/version entries, including build dependencies. Neither wgpu nor the Slint Skia renderer is selected. Rerun `scripts/check-licenses.sh` after changes. See [license choices and attribution](../THIRD_PARTY_NOTICES.md).

## Maintenance and security

cargo-audit 0.23.0 checked the full lockfile against RustSec revision `9af89d8dc` (1,641 advisories). It reported seven unmaintained packages and no vulnerability errors. Recheck before selection and on every lockfile change. These warnings remain open.

| Selected in | Warning |
|---|---|
| Slint and Iced | [ttf-parser](https://rustsec.org/advisories/RUSTSEC-2026-0192) |
| Slint | [chrono](https://rustsec.org/advisories/RUSTSEC-2026-0543), [pin-utils](https://rustsec.org/advisories/RUSTSEC-2026-0441), [zbus_names](https://rustsec.org/advisories/RUSTSEC-2026-0371), [zvariant](https://rustsec.org/advisories/RUSTSEC-2026-0370), [zvariant_derive](https://rustsec.org/advisories/RUSTSEC-2026-0372) |
| Lockfile only on this target | [bincode](https://rustsec.org/advisories/RUSTSEC-2025-0141) |

The Rust scan excludes C/C++ internals and system packages. Review native FLTK, libdecor, font and display stacks separately before distribution. No security or legal certification is implied.

## Future stack, reviewed without linking

These versions and license alternatives come from the corresponding published Cargo manifests. Validate API interoperability and audit the eventual resolved graph when each phase starts. No production code was compiled against these packages.

| Purpose | Observed crate version and license | Decision to revisit |
|---|---|---|
| Scheduling | [tokio 1.54.2](https://docs.rs/tokio/1.54.2/tokio/) MIT | Start with rt, sync, time and net as needed, one current-thread runtime and bounded workers. |
| Transport | [reqwest 0.13.5](https://docs.rs/reqwest/0.13.5/reqwest/) MIT or Apache-2.0, [rustls 0.23.49](https://docs.rs/rustls/0.23.49/rustls/) Apache-2.0, ISC or MIT | The reqwest feature is rustls. Reuse one client. Check crypto provider, roots, JSON and stream features. |
| Local database | [rusqlite 0.44.0](https://docs.rs/rusqlite/0.44.0/rusqlite/) MIT | Host SQLite 3.45.1 reports ENABLE_FTS5. Check WAL and [FTS5](https://sqlite.org/fts5.html) on each distribution. Compare system and bundled SQLite before choosing. |
| Encoding | [serde 1.0.230](https://docs.rs/serde/1.0.230/serde/), [serde_json 1.0.157](https://docs.rs/serde_json/1.0.157/serde_json/) MIT or Apache-2.0 | Check size caps before deserialization. |
| MIME | [mail-parser 1.0.4](https://docs.rs/mail-parser/1.0.4/mail_parser/), [mail-builder 2.0.1](https://docs.rs/mail-builder/2.0.1/mail_builder/) Apache-2.0 or MIT | Parser declares Rust 1.98. Test malformed input, allocation limits and reply construction before adoption. |
| Authorization | [oauth2 5.0.0](https://docs.rs/oauth2/5.0.0/oauth2/) MIT or Apache-2.0 | Check adapter compatibility with reqwest 0.13 before enabling defaults. Keep PKCE S256. |
| Credentials | [keyring 4.2.0](https://docs.rs/keyring/4.2.0/keyring/) MIT or Apache-2.0 | Verify platform store initialization against v4, Secret Service availability and locked-store handling. |
| Diagnostics | [tracing 0.1.44](https://docs.rs/tracing/0.1.44/tracing/) MIT | No message content or secrets in fields. |

Linux supports the planned [freedesktop notification protocol](https://specifications.freedesktop.org/notification-spec/latest/), subject to the session’s advertised capabilities. Actual actions, focus, login, keyring and resume require a real desktop. Windows and macOS hosts were unavailable. No Google project, real account, remote HTML or verification flow was used.
