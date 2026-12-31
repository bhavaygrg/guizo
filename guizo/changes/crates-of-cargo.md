### Added

- `from-cargo` makes a package of Guizo from a project of Cargo and the crates that it depends on. Derives and other procedural macros run before the compiler, in a program that Guizo builds, so `#[derive(Serialize, Deserialize)]` works. It comes with patches for 26 versions of crates, `serde`, `serde_json`, `thiserror`, `anyhow`, `regex` and `indexmap` among them. Four projects print the same with Cargo and with Guizo. Most crates do not build yet: [the page](https://github.com/guizo-project/guizo/blob/main/guizo/crates/README.md) says what does not work.
- A crate in `Rattle.json` can have `features`, `edition` and `env` for its `.rs` files, and `"tests": false` when its tests are not for this package to run.
