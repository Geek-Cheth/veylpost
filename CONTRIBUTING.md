# Contributing to Veylpost

Fork the repository, branch from main and open a focused pull request. Explain the problem, the change, how you verified it and which platforms you could not test. Contributions are accepted under GPL-3.0-only. Submit only work you have the right to contribute. Keep existing notices and identify third-party material, its origin, version and license.

Start with the [setup guide](README.md) and the [current milestone](LOCAL_MAIL_MASTER_PLAN_V2.md#11-implementation-roadmap-and-gates). The prototype comparison is still open. Keep mock workloads comparable. Discuss changes to the evaluation protocol or toolkit choice in an issue first.

```sh
cargo fmt --all --check
cargo clippy --workspace --release --all-targets --locked -- -D warnings
cargo test --workspace --release --locked
cargo build --workspace --release --locked
scripts/check-licenses.sh
```

For a dependency change, inspect the diff printed by the license check. Document the review, update the inventory and preserve applicable notices. Run `cargo audit` and report warnings. For performance changes include [raw runs](benchmarks/README.md), hardware class, display backend, toolchain and any failures. Keep default builds free of graphical dependencies.

Use only synthetic fixtures and reserved example domains. Do not post real email, account names, credentials, tokens, private file paths or unredacted logs. Report vulnerabilities [privately](SECURITY.md). Respect the [branding policy](BRANDING.md) when publishing forks.
