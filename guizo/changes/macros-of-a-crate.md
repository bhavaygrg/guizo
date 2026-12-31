### Fixed

- `from-cargo` reads which macros a crate has when the crate writes its derives with a `macro_rules!`, as `zerocopy-derive` and `derive_more-impl` do, and when a comment shows one, as in `rustversion`. It stopped with an error of Python before.
