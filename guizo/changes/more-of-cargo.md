### Fixed

- `cargo-guizo` gives the compiler more steps for a constant in a package with `.rs` files, since a crate can ask `rustc` for any number of them. A table that a `const fn` makes stopped the build.
