### Fixed

- `from-cargo` brings the files outside the folder of a crate that `#[path]`, `include!`, `include_str!` and `include_bytes!` name, with the modules under them.
- `from-cargo` keeps the older rule about `impl Trait` for a crate of an edition before 2024: what a function returns holds only the lifetimes that its bounds name.
- `from-cargo` takes `size_of_val(value)` and `align_of_val(value)` where `value` has the type of a parameter that is `?Sized`.
