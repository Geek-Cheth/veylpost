# Veylpost — Notification-first desktop email client

**Status:** Phase 0 accessibility validation. Production frontend approval pending. Implementation specification v2 · 13 December 2026
**Working name:** Veylpost (maintainer proposal)
**Target:** Ubuntu/Linux first; Windows and macOS later
**Distribution:** Free, open-source GitHub project; official builds with verified Google OAuth before broad public release

This document supersedes the earlier GTK/verification-first master plan. Product design, engineering and measured performance come first. Google production verification is a later release gate, not the first development task. Development can begin entirely offline with synthetic fixtures.

## Implementation record

**2026-12-13 · Phase 0.** The initial workspace contains a synthetic provider, three isolated UI experiments and a Linux benchmark harness. The production crates in section 10 remain a proposal. See [development notes](README.md), [architecture](docs/adr/0001-workspace.md), [dependency review](docs/dependencies.md) and the [frontend evaluation](docs/adr/0002-frontend.md). The release path to 0.1 follows the gates in section 11. Phase 0 ends only after the maintainer approves a measured choice. No Google Cloud setup, verification or release has started.

**2026-12-13 · Repository and licensing.** [Geek-Cheth/veylpost](https://github.com/Geek-Cheth/veylpost) is public. The maintainer permits use, modification, forks, contributions and commercial redistribution under [GPL version 3 only](LICENSE). Distributed GPL-covered derivative works must remain under those terms. Preserve [third-party notices](THIRD_PARTY_NOTICES.md). [Brand usage](BRANDING.md) is separate from copyright licensing.

**2026-12-13 · Benchmark evidence.** The [Linux runs](benchmarks/results/README.md) include 36 primary launches, 18 account variations and 21 follow-up launches. The [decision record](docs/adr/0002-frontend.md) proposes Iced Tiny Skia for further validation. It used the least proportional memory under nested Wayland. FLTK led on X11. Only Slint exposed an accessible control tree in the test session. One Iced follow-up exceeded the inbox startup target. Verify those findings, real desktop input methods, screen reader behavior and cold startup before locking the frontend. There is no production daemon or 0.1 release yet.

**2026-12-13 · Maintainer direction.** The maintainer approved advancing Iced Tiny Skia to desktop accessibility validation with Slint software retained as the fallback. This approval covers the comparison only. The [desktop protocol](benchmarks/README.md#orca-and-ibus-on-the-shortlisted-prototypes) checks screen reader output, keyboard actions and a synthetic input method sequence. Iced exposed no controls to Orca on X11 or nested Wayland. Slint exposed controls on both. The Iced build fails this accessibility check.

**2026-12-13 · Revised recommendation.** Slint’s status label now uses a polite live region. Orca generated the expected status text for quick reply and inbox on both displays after this change. [Results and limitations](docs/adr/0002-frontend.md#revised-recommendation) support testing Slint software next on physical Ubuntu hardware. The host only supported virtual displays. Native Wayland input methods, audible speech, message navigation and cold startup remain open. The production choice remains open and Phase 1 has not started. A [paired follow-up](docs/adr/0002-frontend.md#performance-after-adding-status-announcements) found similar idle memory and slower X11 quick reply startup with the revised Slint binary.

**2026-12-13 · Physical desktop validation.** The maintainer approved physical testing. A [passive desktop probe](benchmarks/README.md#passive-probe-on-a-logged-in-linux-desktop) distinguishes application registration from accessibility service availability. It limits inspection to the synthetic client and keeps desktop snapshots separate from controlled timing trials. Production selection remains open.

**2026-12-13 · Ubuntu laptop evidence.** The [GNOME run](benchmarks/results/ubuntu-laptop.md) completed 56 launches on Wayland and XWayland with five synthetic accounts. Iced used 8.46–9.14 MiB less idle PSS. Only Slint exposed controls on the isolated accessibility bus. Personal accessibility settings were off and unchanged. The application came from `8fa581d`, before Slint’s live region change. Keep Slint as the candidate for interactive testing. Native screen reader speech, keyboard navigation, input methods, scaling and cold startup remain unverified. No production toolkit has been selected.

**2026-12-13 · Laptop follow-up.** On [private displays](benchmarks/results/ubuntu-laptop.md#private-displays-on-the-same-laptop), the revised build completed 24 timing trials. Slint showed content sooner in all four comparisons. Iced used less memory and changed themes faster. All three prototypes passed clipboard checks. A clipboard service interrupted Orca before application testing. The Linux harness now uses a dedicated session bus without service activation and supports Ubuntu launchers that close file descriptor 3. These timings leave physical desktop latency open.

**2026-12-13 · Accessibility harness.** The [Ubuntu 26.04 launcher check](benchmarks/results/ubuntu-laptop.md#launcher-verification-on-ubuntu-2604) confirmed separate benchmark output and diagnostics. The private session prevented GPaste startup. Orca still buffered speech output until shutdown, so the harness now requests line buffering only in the temporary test profile. The timeout preceded client launch and does not count as a toolkit failure.

**2026-12-13 · Orca speech format.** The [first complete Orca 50.3 run](benchmarks/results/ubuntu-laptop.md#orca-503-speech-records) confirmed status speech in all four Slint cases. The control check failed because the parser expected a different button role and a single speech record. The failed rows are preserved alongside the recheck.

**2026-12-13 · Ubuntu accessibility recheck.** The [Orca 50.3 results](benchmarks/results/ubuntu-laptop.md#verified-keyboard-announcements) match the eight Orca 46.1 observations. On both private displays, Slint exposed the reply field and buttons and generated the expected status announcements. Iced repainted both windows but exposed no controls to Orca. Recommend Slint software for its demonstrated accessibility despite the memory cost. Audible speech, native input methods, message navigation, focus, scaling, cold startup and maintainer approval remain open. No toolkit is locked.

## 1. Product vision and locked decisions

A notification-first, privacy-first email client that monitors multiple Gmail accounts locally. Users can read a preview, reply, mark read or archive without opening the main client. The full inbox is available when needed, not a permanently running UI. Future providers and operating systems must be possible without replacing the core.

| Area | Decision |
|---|---|
| Product | Notification-first, with a complete essential email client |
| Core | Rust; local daemon independent of graphical processes |
| Components | Three user-facing runtime components: daemon, quick reply, full client |
| Frontend | Cross-platform native-rendered UI; benchmark Slint, Iced and FLTK before choosing |
| Rendering | User-selectable plain text, simplified HTML, full HTML on demand |
| Provider | Gmail API initially; optional other providers later |
| Storage | SQLite, disk-first bounded cache, secure OS credentials |
| Infrastructure | No VPS, hosted email processing, telemetry, ads or required subscription |
| Platforms | Ubuntu first; isolate platform integrations for Windows/macOS |
| Verification | After functional application and scope validation; before unrestricted official distribution |
| License | GPL-3.0-only for first-party work. Dependencies retain their own licenses. |

Each Gmail account authorizes explicitly in the system browser. Do not import browser cookies, request account passwords or impersonate another OAuth client. No arbitrary app-side account cap; actual provider limits and resource constraints apply. Google remains authoritative for mail. No notifications while the device is off; resume catches up. No AI features in initial release.

### Priorities, in order

1. Correct account routing, security and reliable delivery/synchronization.
2. Minimal idle RAM and CPU, no permanent graphical runtime.
3. Fast notification actions and quick reply.
4. Accessible, modern UI and sufficient email management features.
5. Cross-platform portability, maintainability and open-source distribution.

## 2. Three-component architecture

```text
                       Google Gmail API
                              |
                     HTTPS + OAuth / TLS
                              |
                  mail-daemon (always on)
                  |  SQLite + OS keyring
                  |  account/sync/send state
                  |  native notification adapter
                  |
             authenticated local IPC
               /                    \
       mail-quick                mail-client
       on demand                 on demand
       preview/reply             inbox/search/settings
                                      |
                            optional isolated HTML helper
                            (only for full rendering)
```

There are three primary components. An optional isolated HTML renderer is a transient implementation helper, not a fourth resident application. Share UI components and domain types, but keep build dependencies separated so the daemon never links a UI/webview library. Quick reply and main client may share a UI toolkit; they must remain independently launchable. No resident GUI just to maintain a tray icon.

### Daemon

Single per-user instance owns network, tokens, database writes, sync cursors, outgoing operations, notification deduplication and IPC. Starts on user login when enabled. Continues when all windows close. Explicit stop/background-disable control. No root or externally reachable listener; temporary loopback OAuth callback only. Per-account failures isolated. OS-native notifications emitted directly from daemon. No rendering engines or full bodies kept resident by default.

### Quick reply

Launch only on notification Reply/Expand action (or use native inline reply if platform permits). Small native window with account identity, sender, subject, snippet, plain multiline text, Send, Cancel and Open in client. Optional reply-all and attachments after basic path works. Draft survives accidental closure if user enables local draft persistence. Send progress and errors visible; never close as success before confirmed send, unless explicitly queued and labeled. Release resources on close. Reuse existing quick window for same message; separate drafts for distinct messages. No HTML engine loaded by default.

### Main client

On-demand native desktop UI: unified/per-account inbox, conversations, labels, unread/starred/sent/drafts/trash, account settings, search, compose/reply/forward, attachments and synchronization status. Paginate and virtualize lists; fetch bodies only when needed. Closing terminates GUI process unless user explicitly selects keep-open behavior (not default). Main UI can open a specific message from a notification. Full rendering is opt-in, isolated and unloaded when finished.

### IPC contract

Versioned typed request/response and bounded event stream. Unix domain socket on Linux/macOS, named pipe with current-user ACL on Windows; use platform peer checks and private runtime directory, reject mismatched versions. Alternative local IPC implementations require ADR and benchmark. No access/refresh tokens exposed. Operations include list accounts, start auth, remove account, list/query messages, get body/thread, fetch attachment, draft/save/send, mark read/star/archive/trash, sync now, settings and notification activation. Every message reference contains account ID and provider ID; validate against database. Use request IDs, bounded frame sizes, timeouts, cancellation and backpressure. Do not expose a generic command executor or arbitrary file reader. GUI reconnects gracefully if daemon restarts.

## 3. Technology stack and frontend selection

| Layer | Choice or candidate |
|---|---|
| Language | Stable Rust, Cargo workspace |
| Async | Tokio current-thread runtime initially; explicit bounded blocking workers |
| HTTPS | reqwest + rustls; shared client and bounded connection pool |
| Database | rusqlite, SQLite WAL, FTS5; single DB worker |
| Serialization | serde, serde_json |
| MIME | mail-parser, mail-builder or compatible maintained MIME builder |
| OAuth | oauth2 crate or small reviewed adapter; PKCE |
| Credentials | keyring/OS-native adapters |
| UI | Slint software renderer / Iced Tiny Skia / FLTK-rs (benchmark gate) |
| HTML | Safe parser + native simplified renderer; isolated system webview for full mode |
| Logging | tracing, redacted fields |
| Tests | synthetic EML fixtures, fake provider/clock/keyring, mock HTTP server |
| Packaging | .deb first; Windows/macOS packages later |

No Electron, Node runtime, mandatory webview or GPU pipeline. Use minimal crate features; check dependency maintenance, security, licensing and platform support before locking versions. Software rendering is the initial candidate, not a guarantee of lower total resource use. GPU rendering may be an optional choice if benchmarks demonstrate a benefit. Rust-based does not imply zero native dependencies.

### Frontend benchmark spike — mandatory before framework lock

Build identical release-mode quick-reply and inbox prototypes using Slint software, Iced Tiny Skia and FLTK. Each includes same font, icons, multiline Unicode input, keyboard shortcuts, dark/light theme, resize behavior, 1,000 synthetic list rows (virtualized), and mock IPC. Test Linux Wayland and X11 where available; compile smoke tests on Windows/macOS when infrastructure permits. Record versions and exact feature flags. Verify license compatibility (particularly Slint), accessibility, IME, clipboard, DPI, keyboard focus, startup, memory, CPU and UI responsiveness. Do not choose solely on binary size. Prefer Slint or Iced if close; FLTK is a fallback if design/accessibility requirements are achievable. Choose based on measured results; record ADR and obtain maintainer agreement before locking. Do not develop three production frontends.

## 4. Notification-first UX

Incoming native alert: account label/color, sender, subject, safe preview, Reply, Open, Mark read and Archive where platform supports actions. Clicking body opens exact email. Respect OS action limits; use a fallback compact menu or quick window. Notification activation must route correctly even with GUI closed. Native inline input is platform-dependent and not promised on GNOME. Do not implement a custom shell overlay as mandatory behavior. On Linux Wayland, arbitrary popup positioning/focus can be restricted; use a small normal window as fallback.

Settings: per-account enable/mute, primary inbox vs all inbox, sender/label filters, quiet hours, sound, privacy mode (hide body or sender), grouping/burst throttling, test notification, sync interval, cache retention and rendering preference. Default notify new Inbox messages only, suppress spam/trash and initial import flood. Do not mark read solely because an alert appeared. Persist notification ledger; handle stale activations gracefully. Respect OS Do Not Disturb and lock-screen policies as available. No sensitive content in activation arguments; use opaque IDs.

Main client layout: compact sidebar, virtualized inbox list, reading pane (responsive two/three panels), account-colored badges, keyboard navigation, compose button and visible sync state. Quick reply is intentionally plain text first. Essential functionality includes reply/reply-all, forward, compose, attachments, read/unread, star, archive, trash/restore, labels and search; advanced scheduling, calendar, AI, plugins and provider parity deferred. Explicitly show sending account; reply cannot silently switch accounts. Support accessibility and system theme, keyboard-only use, screen-reader testing and Unicode/RTL.

## 5. Selectable rendering modes and performance policy

| Mode | Behavior | Tradeoff |
|---|---|---|
| Plain text (default) | Prefer text/plain; extract readable text from HTML-only mail | Lowest overhead; formatting lost |
| Simplified HTML | Safe subset of headings, links, lists, emphasis, quotes, basic tables and local images rendered as native UI | Moderate overhead; layout fidelity limited |
| Full HTML | Sanitized original layout in isolated on-demand system webview | Highest memory; better fidelity, not unrestricted browser behavior |

Global default and optional per-account override; per-message View original / Return to lightweight mode. Persist settings, not renderer processes. A user may prefer full HTML in the main client while quick reply remains lightweight. On switching away or closing, stop helper when no views remain. Never silently launch full HTML on daemon, notification or background sync. If renderer unavailable, offer safe plain/simplified fallback. Full fidelity is best effort; no scripts, remote images, trackers, forms, active content or arbitrary navigation by default. Explicit remote-image opt-in warns that sender may learn IP/read timing. No privileged IPC bridge exposed to message HTML; isolate renderer, use restrictive resource policy and cap document/image sizes. External links require user action. Provide sanitized fixtures for malformed HTML, nested tables, Unicode, inline CID images and tracking pixels. Rich-text composing is a separate feature; plain text send works in every mode.

### Memory budgets (experimental targets, not guarantees)

| State | Total application target |
|---|---:|
| Daemon idle, 5–10 accounts | 5–15 MiB |
| Receiving mail / native notification | 5–20 MiB |
| Daemon + quick reply | 15–40 MiB |
| Daemon + main client, plain text | 30–65 MiB |
| Full HTML active | 70–200 MiB, potentially higher |

Aim for daemon average idle CPU below 0.5% of one logical core, cold main window under 1 second and quick reply under 500 ms on documented reference hardware. Targets are subject to evidence, not release claims. Correctness and safety override memory budgets. Measure Linux PSS summed over app process tree plus RSS, peak memory, CPU, wakeups, network requests, disk footprint, startup latency and notification delay. Account for external OS services separately. Test 1/5/10/20 mock accounts, live authorized accounts when available, 24-hour soak, resume/reconnect, burst arrivals and HTML workloads. Publish raw measurements and reproducible scripts, compare release builds on same host. Windows/macOS use native metrics; do not equate unlike counters.

Use bounded task/channel counts; one shared HTTP client, staggered polls, explicit timeouts, limited concurrent fetches, capped response sizes, streaming or bounded temporary files where API permits (Gmail attachments are base64url JSON, not always trivially streamable), no unbounded in-memory message cache. Set SQLite page cache and query limits, checkpoint WAL, avoid long transactions and blocking UI. Keep one DB worker; benchmark runtime/thread settings. Lazy font/image loads and bounded image decode sizes. Release GUI processes rather than rely on allocator returning memory. Track memory growth, not just a single idle screenshot. Never drop messages or silently truncate user data to meet targets; report limits and offer explicit alternatives.

## 6. Gmail provider and synchronization

Define typed provider operations for account profile, list/query messages, fetch message/thread, fetch attachment, fetch changes, list/manage labels, modify flags, Trash/restore, draft and send. Keep Gmail-specific history IDs and label semantics in the adapter rather than force a generic IMAP abstraction. Use Google API methods `users.messages.list/get/modify/trash/untrash/send`, `users.threads.get`, `users.history.list`, `users.labels.list` and drafts endpoints when implemented. Use `users.messages.attachments.get` lazily. Verify exact endpoints and scopes against official API reference.

### Initial sync

Fetch profile and a starting history ID, enumerate recent inbox messages in pages (default 100–200 messages, configurable). Fetch metadata/preview first; fetch bodies and attachments on demand. Record baseline and replay history since it to close races during initial sync. Suppress historical notification flood; notify genuine new arrivals after baseline. Cache labels and per-account unread counts. Do not download entire mailboxes automatically. Indicate partial offline cache clearly.

### Incremental sync

Per account maintain durable `historyId` cursor as opaque value/string. Poll `history.list` with pagination; collect affected messages, reconcile current authoritative state, deduplicate and commit changes + cursor atomically only after complete processing. Handle expired history / HTTP 404 by bounded full resync and new baseline. Do not assume cursor IDs are contiguous. Handle deletions, label changes and unread changes made on other devices. Prevent repeated notifications on restart or re-fetch using persisted notification ledger; exact-once delivery across daemon crashes is not guaranteed.

Proposed defaults: 15–30 seconds for active accounts, 30–60 seconds background, optional longer intervals on battery or metered links. Stagger requests across accounts, add jitter, obey Retry-After and Gmail API quotas, back off on failures. Example: 10 accounts polled every 30 seconds produce roughly 20 history requests/minute before additional fetches. Verify quota units and current API limits before release. Show last sync and explicit offline/error status. Trigger immediate sync when user refreshes, sends, opens UI or machine resumes. No promise of instant notifications; delivery normally follows the configured poll interval plus network time and may be delayed offline.

### Sending and mailbox actions

Build valid RFC 5322 MIME with UTF-8, multipart text/HTML and attachments as needed; Gmail API expects base64url raw MIME. Reply uses appropriate From account, Reply-To, In-Reply-To, References and Gmail thread ID with matching subject per Gmail requirements. Validate recipient parsing, account identity and attachment size. Never silently send from another account. Support user-confirmed send; if response is lost after sending, mark outcome uncertain and reconcile Sent before retry to avoid duplicates. Do not blindly retry ambiguous writes. Archive means remove INBOX, read/unread toggles UNREAD, star toggles STARRED, Trash is reversible. Do not implement permanent deletion. Provider-confirmed state and UI pending/error indicators must be consistent. Alias sending and full server-side draft sync are deferred until their scope requirements and semantics are verified.

## 7. Local data model and privacy

Suggested tables: accounts (local ID, provider ID/email, display name, color, status); messages (account ID + provider message ID primary key, thread ID, sender, subject, snippet, received date, body-cache reference); threads; labels; message_labels; sync_state (history cursor, last successful sync); attachments (metadata and cache path); drafts; notification_ledger; pending_operations; schema_migrations. Every mailbox row/index/query is account-scoped. Thread IDs are not globally unique across accounts. FTS5 indexes only chosen cached fields; label local results versus server search.

On Linux use XDG_CONFIG_HOME for settings, XDG_DATA_HOME for persistent DB, XDG_CACHE_HOME for disposable bodies/attachments where appropriate and XDG_RUNTIME_DIR for IPC. Directories mode 0700, sensitive files 0600; WAL/SHM/temporary files and backups need equivalent protection. Do not store credentials in SQLite. Default configurable cache retention (e.g. 30 days of message bodies) and size cap (e.g. 250 MiB/account, adjustable). Evict safely without deleting server mail. Account removal purges associated records, search index, drafts and cache after explicit confirmation; SQLite file remnants/SSD backups may persist, so do not promise forensic erasure. Document encrypted disk recommendation; optional application-level encryption requires its own design, including WAL/search/attachment protections. Standard SQLite is not encrypted at rest.

## 8. Cross-platform integration and lifecycle

| Feature | Linux first | Windows later | macOS later |
|---|---|---|---|
| Background startup | systemd user or XDG autostart | per-user login startup | LaunchAgent/login item |
| Native notifications | freedesktop D-Bus | Windows toast | UserNotifications |
| Credentials | Secret Service | Credential Manager | Keychain |
| IPC | private Unix socket | named pipe ACL | private Unix socket |
| Paths | XDG directories | LocalAppData | Application Support/Caches |
| HTML helper | WebKitGTK candidate | WebView2 candidate | WKWebView candidate |
| Tray | optional AppIndicator | native tray | menu bar |

Define platform interfaces for notification activation, credential storage, lifecycle, paths and opening links. Keep OS-specific modules outside core. Linux first: user service, desktop entry, app icon, autostart toggle, logout/keyring handling, sleep/resume/network change. No root daemon. Avoid double autostart. Optional top bar/tray integration must not require a resident graphical process or GNOME extension in MVP. No universal global shortcut guarantee on Wayland; use supported portal/desktop integration later. Windows/macOS notification permissions, packaging, signing/notarization and activation differ; validate when porting. Support local-only cache when offline and clearly indicate stale data.

## 9. Security and abuse prevention

Threat model: stolen OAuth tokens, malicious HTML/MIME, tracking pixels, attachment path traversal, decompression bombs, unsafe links, IPC misuse, cross-account data leakage, dependency compromise and local cache theft. Use TLS verification; no insecure fallback. Render plain text first; sanitize HTML, block scripts, remote resources, active content and arbitrary navigation by default; use isolated WebKit context and explicit external link opening in full rendering mode. Never automatically execute/open attachments; sanitize filenames, cap sizes, avoid path traversal/symlinks, require save/open action. Do not send message content to AI services, crash collectors or analytics. No sensitive data in debug logs, screenshots, issues, CI or metrics. Debug logging is opt-in and redacted. Implement secrets scanning, dependency audit, review release workflow and least-privilege CI. Publish security reporting instructions; do not ask reporters for actual tokens or emails.

Privacy policy must accurately describe data categories, access purposes, local storage, retention, deletion/revocation, network destinations, absence of developer collection, support contact and Google Limited Use compliance where applicable. Do not claim Gmail messages never leave the device: sends go to Google and recipients. No hidden remote analytics in website or app. If design changes to transmit mail through any third party, re-evaluate verification before implementing/shipping.

## 10. Repository and open-source engineering

```text
veylpost/
  Cargo.toml
  Cargo.lock
  crates/
    core/             # domain types, provider contract
    gmail/            # Gmail REST + OAuth adapter
    storage/          # SQLite, migrations, FTS
    ipc/              # typed protocol, bounded transport
    platform/         # OS integration adapters
    daemon/           # mail-daemon executable
    ui-common/        # shared native UI components after selection
    quick/            # mail-quick executable
    client/           # mail-client executable
    html-helper/      # optional isolated renderer
  prototypes/         # comparable UI spikes; exclude from normal builds
  benchmarks/         # memory, latency, soak scripts and results
  tests/fixtures/     # synthetic emails only
  packaging/          # Linux first
  assets/
  docs/adr/
  docs/               # architecture, threat model, development, privacy, OAuth
  .github/workflows/
  README.md
  CONTRIBUTING.md
  SECURITY.md
  CHANGELOG.md
  LICENSE
  .gitignore
```

Use workspace dependency management, explicit feature boundaries and Cargo.lock for binaries. Keep UI crates out of daemon dependency graph; verify with cargo tree. Avoid speculative plugin system. CI: fmt, clippy, test, advisory/license checks, secret scan, Linux release build, later Windows/macOS compile checks. Pin actions and review release permissions, checksums and supply chain. Publish mock mode so contributors require no Google credentials. The maintainer chose GPL-3.0-only on 2026-12-13. Keep the standard license unchanged, inherit it in each first-party Cargo manifest and review dependency licenses on every change. The app ID and domain remain open. Public source can be shared during development with clear experimental status; verified official easy-sign-in binaries wait for required approval. Document install/uninstall and explicit cache removal. No secrets, actual emails, tokens or private credentials in GitHub issues, logs or fixtures.

## 11. Implementation roadmap and gates

| Phase | Work | Exit criteria |
|---|---|---|
| 0 | Workspace, ADRs, mock provider, comparable UI prototypes and memory harness | Physical memory and automated keyboard and speech checks recorded. Interactive desktop checks and toolkit approval remain open. |
| 1 | Daemon, SQLite, IPC, account/sync model, fake clock/keyring, native notifications | Mock new mail triggers alert; UI closed; restart/resume tests |
| 2 | Quick reply executable and notification activation | Correct mock account/thread; send/error/draft paths; memory measured |
| 3 | Gmail provider and desktop OAuth development configuration | Real authorized test accounts connect, sync and send with permission; no token leakage |
| 4 | Main client, search, labels, compose, attachments, offline cache | Essential email workflows; no cross-account leakage |
| 5 | Plain/simplified/full rendering modes and isolation | User preference works; no webview when lightweight; malicious fixtures pass |
| 6 | Security, accessibility, packaging, soak and benchmark improvements | Release candidate with documented measured budgets and limitations |
| 7 | Production OAuth publishing/verification, policy pages, reviewer demo | Required approval confirmed by maintainer; production token tests |
| 8 | Official public release, contributor docs and release artifacts | CI, maintainer approval and policy compliance |
| Later | Windows/macOS ports, other providers, optional push, aliases, advanced features | Separate platform/provider review |

Verification preparation can be documented earlier, but do not make cloud console setup or review the first implementation milestone. A minimal working reviewer build must demonstrate every requested permission (connect, read, reply/send, archive/star/read/unread/labels/trash, remove account/cache). Use synthetic test mail. Development testing tokens may expire after seven days; handle reauthorization gracefully. Do not falsely mark submitted as approved.

Acceptance tests: account isolation and ID collisions; OAuth cancellation/wrong state/revocation/locked keyring; sync pagination/history expiry/dedup/restart/offline/resume; correct reply threading and ambiguous send; notification activation with GUI absent, stale message and burst grouping; quick reply error/draft and close lifecycle; renderer preference and isolation, malformed MIME, remote trackers, attachment path traversal; cache eviction/removal, IPC permission checks, no sensitive logging; keyboard accessibility, Unicode, packaging and performance tests above. No live send without maintainer consent to recipient and content. Report failures rather than suppressing them.

## 12. Google OAuth and production verification (release gate)

### Provider and scope rationale

Use Gmail REST API with `https://www.googleapis.com/auth/gmail.modify` as the initial proposed restricted scope, subject to actual implemented feature needs and Google review. It supports reading/sending and mailbox changes without permanent deletion. IMAP IDLE can give near-instant notifications but IMAP/SMTP OAuth requires full-mail scope; do not request it simply for convenience. Revisit other providers or IMAP as separate adapters. Gmail API polling avoids mandatory cloud push infrastructure; Cloud Pub/Sub pull is possible without VPS but adds permissions, quotas and operational complexity. Do not ship service-account keys or bypass OAuth verification. No claim of universal Gmail account access; managed accounts may block even verified apps.

### 12.1 Publishing versus verification

Use an External audience, Desktop OAuth client and In production publishing status. Publishing eliminates the seven-day testing refresh-token rule for newly issued tokens but does not itself remove the unverified warning or applicable user cap. Public distribution with restricted scopes requires verification unless a specific exception applies. Personal-use exceptions are not a basis for unrestricted distribution. Google's Personal mode is creator-account-only and unsuitable for the shared official client.

Verification cannot be completed for a nonexistent product: prepare the consent configuration and minimal working reviewer build first. Request only scopes used by implemented features. Public launch must wait for approval of required scopes. Workspace administrators can still block even a verified app. No universal-access or permanent-token guarantee.

### 12.2 Setup checklist (maintainer performs in Google Cloud Console)

1. Choose final product name, maintainer support address, public domain and stable app ID. Create separate development and production Google Cloud projects owned by a secured maintainer account; require MFA and least-privilege IAM. Record project IDs without credentials in repository docs.
2. Enable Gmail API in both projects. Open Google Auth Platform: https://console.cloud.google.com/auth/overview . Configure Branding (name, support contact, developer contacts, logo where applicable). Select External under Audience. Keep development in Testing and add named test users.
3. Establish a public HTTPS homepage describing the actual product, a privacy policy, support and terms links as required by the console. Verify domain ownership via Search Console if required; ensure branding links and authorized domains match. A static site on a suitable host is enough. No email data or authentication callbacks pass through that site.
4. Configure Data Access with `https://www.googleapis.com/auth/gmail.modify`. Use Gmail `users.getProfile` to identify the authorized mailbox; avoid separate identity scopes unless demonstrably needed. Do not request contacts, Drive, settings or full-mail access in MVP. Confirm consent requests match declared scopes.
5. Create OAuth client type Desktop app for each environment under Clients. Download client JSON to a local ignored directory. Never commit personal tokens, service credentials, test-account credentials or downloaded production configuration. Desktop OAuth clients are public clients; their distributed client secret is not a confidentiality boundary. Follow Google's installed-app distribution rules; configure official build identity separately from contributor-supplied credentials. Do not borrow Thunderbird or another client's identity.
6. Implement the reviewer-ready vertical slice described in section 11. Validate multiple accounts, data actions, token storage, disconnect and local data deletion. Prepare screenshots, exact installation instructions and reviewer access using synthetic mail/test accounts.
7. Switch production Audience to In production when ready for review; submit brand and restricted-scope verification through Google Auth Platform / Verification Center. Do not distribute general public builds relying on unapproved scopes. Reauthorize production test accounts if previously issued testing tokens retain their expiry.
8. Supply the review team with a demo video showing the app identity, full external-browser OAuth flow, consent scopes and every implemented scope-dependent feature, plus local storage and account removal. Provide an installable Linux build and reviewer instructions. Respond to questions and implement scope or security changes truthfully.
9. Confirm review outcome, approved scopes and branding; check OAuth from a fresh non-test consumer account. Test a Workspace account only where authorized. Track any ongoing review obligations and policy changes before expanding scopes.

### 12.3 Proposed scope justification (adapt to implemented build)

The application is an installed desktop email client. Users authorize their own Gmail accounts to read incoming messages and attachments, receive local notifications, compose and reply, and manage mailbox state including read/unread, stars, labels, archive and Trash. The modify scope is necessary for combined message access and mailbox-state changes. Send-only or metadata-only access cannot supply these features. The app does not perform permanent deletion bypassing Trash. All processing and caching occur on the user's computer; no developer-operated servers receive or access Gmail data.

Do not submit this justification until all claimed features exist. If Google recommends narrower scopes, evaluate them in development and adjust the product before resubmission.

### 12.4 Security assessment and cost risk

Google's restricted-scope guidance requires third-party security assessment for applications accessing restricted data through third-party servers. The local-only architecture is designed to avoid that condition, but Google decides applicability; obtain confirmation during review. Do not promise exemption, approval, a review deadline or zero verification cost. If an assessment is required, stop public launch and let the maintainer decide budget and architecture. Local operation should have no mandatory hosted runtime cost; domain, hosting beyond free tiers and review-related expenses may apply.

### 12.5 OAuth implementation contract

- Authorization code flow with PKCE S256, cryptographically random state, system browser, loopback redirect `http://127.0.0.1:<ephemeral-port>/...` supported for desktop clients. Bind only loopback, accept only expected path/state, enforce timeout and single use; close listener immediately. Never use embedded login webviews or deprecated OOB flows.
- Request offline access. Use consent/account selection appropriately during initial connection or explicit reconnect; do not repeatedly force consent. Verify granted scopes and identify the mailbox from authenticated profile, not user-supplied email alone.
- Store refresh tokens in OS credential store (Secret Service on Linux, Credential Manager on Windows, Keychain on macOS) with stable account-specific identifiers. Keep access tokens in memory where practical. Fail securely if keyring unavailable; do not silently write plaintext tokens. Redact authorization codes and headers.
- Serialize refresh per account; refresh ahead of expiry, preserve existing refresh token if response omits a replacement, atomically update a replacement if present. Retry transient failures with backoff. Handle `invalid_grant` by marking only the affected account as reconnect-required. Support limited-duration grants where returned.
- Logout/removal: explain Google revocation may affect related grants, offer revoke access, stop workers, remove cached data and local credential entries even if offline; make incomplete remote revocation visible. Never revoke silently as a side effect of closing UI.
- Refresh tokens can be revoked or expire due to inactivity, password changes, admin policy, grant limits and other Google conditions. Production removes the testing-specific limit, not every invalidation condition.

## 13. Instructions for the AI implementation agent

Read this entire specification before editing. Inspect repository and environment, preserve unrelated work. Start only with Phase 0: propose workspace, provider/IPC domain contracts, synthetic fixtures, reproducible benchmark harness and three equivalent UI spikes. Do not choose UI framework without measured evidence or implement full Gmail integration immediately. Validate current dependency APIs and licenses; record versions and tradeoffs in ADRs. Use reversible defaults where unspecified. Keep each change focused, tested and reviewable. Maintain this document and ADRs as architecture evolves. Do not overengineer generic abstractions, add cloud infrastructure, or add features outside the milestone. No privileged access, live mail changes or Google Console actions without explicit authorization. Never request personal refresh tokens/passwords in chat. Distinguish implemented/tested/submitted/approved. Document actual measurements and deviations from targets; never invent benchmark data. Ask maintainer for decisions that materially affect project (framework after benchmark, name, official OAuth ownership, release approval).

Open decisions: final frontend, final branding, reference hardware and supported Ubuntu versions, exact polling defaults and cache limits (provisional below), whether full HTML helper ships by default or as optional package. None blocks mock-first development. No further product clarification is required to begin Phase 0.

## 14. Official reference links (validate during implementation)

- Google OAuth minimum scopes: https://support.google.com/cloud/answer/13807380
- Gmail OAuth for IMAP/SMTP: https://developers.google.com/workspace/gmail/imap/xoauth2-protocol
- Gmail API scopes: https://developers.google.com/workspace/gmail/api/auth/scopes
- Desktop OAuth flow: https://developers.google.com/identity/protocols/oauth2/native-app
- OAuth token lifecycle: https://developers.google.com/identity/protocols/oauth2/
- OAuth policies: https://developers.google.com/identity/protocols/oauth2/policies
- Restricted-scope verification: https://developers.google.com/identity/protocols/oauth2/production-readiness/restricted-scope-verification
- Submission steps: https://support.google.com/cloud/answer/13461325
- Review requirements: https://support.google.com/cloud/answer/13464321
- Reviewer testing: https://support.google.com/cloud/answer/13807382
- Verification exceptions: https://support.google.com/cloud/answer/13464323
- Google API user data policy: https://developers.google.com/terms/api-services-user-data-policy
- Gmail API sync guide: https://developers.google.com/workspace/gmail/api/guides/sync
- Gmail API push guide: https://developers.google.com/workspace/gmail/api/guides/push
- Gmail API reference: https://developers.google.com/workspace/gmail/api/reference/rest

These references are carried forward from the earlier plan; endpoint details, dependency versions and platform integration must be checked during implementation. This is a specification, not an implemented or verified application.

### Frontend and platform references

- Slint: https://slint.dev/ and https://docs.slint.dev/
- Iced: https://iced.rs/ and https://github.com/iced-rs/iced
- FLTK-rs: https://fltk-rs.github.io/fltk-rs/
- Tokio: https://docs.rs/tokio/
- Freedesktop notifications: https://specifications.freedesktop.org/notification-spec/latest/
- SQLite: https://sqlite.org/

Validate current versions and platform capabilities during Phase 0.
