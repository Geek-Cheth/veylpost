# ADR 0001 · Isolate Phase 0 workloads

Accepted for the experiment on 2026-12-13.

The root Cargo workspace owns versions, features, a binary lockfile and first-party license metadata. Plain Cargo builds and tests target only `crates/mock`. Each child of `prototypes/` depends on the shared workload and one toolkit. This keeps backend work independent of any frontend decision. There is no production UI dependency or service yet.

## Spike contract

Each executable runs one window. The parent launches one trusted sibling over inherited pipes with no listener. A line contains `v1 list <accounts> <offset>` or `v1 preview <accounts> <offset>`. Requests are sequential. The reply is ten lines or three lines respectively. Malformed requests fail closed. The generator derives account and message IDs from the global row number. IDs intentionally repeat across accounts. The inbox retains only the ten visible rows. Quick reply loads the same UTF-8 fixture preview, and simulation reports draft length locally. Closing the pipe ends the child. The parent normally waits for it. No real provider, token, network, notification or disk cache participates.

This measures startup including provider spawn and synchronous round trips for paging. The fixed viewport and trusted blocking pipe are experiment controls. Neither is suitable for arbitrary input or a production service. In particular, no daemon resident cost can be inferred from this helper.

## Proposed production boundaries

Create each crate when its first consumer exists. Keep these edges directed.

| Area | Responsibilities and dependencies |
|---|---|
| core | Account-scoped message keys, operations and errors. No toolkit, platform or Gmail imports. |
| daemon | Single owner of account state and writes. Depends on core, storage, platform, IPC and the chosen provider. |
| storage, platform | SQLite worker and migrations, or OS lifecycle, keyring and notification adapters. |
| gmail | Provider-specific OAuth, change cursors, MIME and REST. Keep HTTP and credentials out of UI processes. |
| ipc | Bounded typed messages using core IDs. Private Unix socket, peer check and protocol handshake on Linux. |
| quick, client | Separate on-demand binaries using IPC. Extract shared UI only once duplication is real. |
| html-helper | Future isolated renderer with no credentials or general IPC. Launch only for explicit full HTML. |

The proposed provider contract lists summaries by account and cursor, fetches a body by account and provider ID, reconciles changes and accepts account-scoped actions. Keep ambiguous sends distinct from confirmed success. The future IPC envelope carries version, request ID, operation and typed result. Validate frame length, identity and message ownership before work. Bound queues and deadlines, support cancellation and reconnect, and keep credentials daemon-side. Verify the daemon dependency graph in CI once the daemon exists.

This layout avoids three production frontends, a placeholder daemon and a plugin system. Retire unselected spikes from routine builds after approval, retaining runnable benchmark history.
