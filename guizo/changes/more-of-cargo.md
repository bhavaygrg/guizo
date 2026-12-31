### Added

- `from-cargo` takes calls of `open`, `fcntl`, `ioctl`, `syscall` and the other functions of `libc` that make a system call and have a variable number of arguments. It writes the words that a call leaves out.
- `caps[1]` and `caps["name"]` work for the `Captures` of `regex`.

### Fixed

- `cargo-guizo` gives the compiler more steps for a constant in a package with `.rs` files, since a crate can ask `rustc` for any number of them. A table that a `const fn` makes stopped the build.
- `std::io::Error::last_os_error()` gave no error of a function of `libc` in a package that `from-cargo` made.
