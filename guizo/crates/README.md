# Crates from crates.io

`from-cargo` takes a project of Cargo and makes a package that the compiler of Guizo builds: the project, and everything that it depends on. The derives work, `#[derive(Serialize, Deserialize)]` among them.

**Nothing here is proved, and most crates do not build yet.** The compiler reads a dialect that is smaller than Rust. The folder [`ported`](ported) has a patch for each crate that needed one, and a crate that nobody tried will probably need one too.

## Use it

You need Cargo, Python 3.11 or later, `patch`, and [the toolchain](../toolchain/README.md), v0.1.0-alpha.7 or later. In the folder of your project:

```sh
git clone --depth 1 https://github.com/guizo-project/guizo ~/guizo-checkout
~/guizo-checkout/guizo/crates/from-cargo
cd target/guizo
~/guizo-checkout/guizo/cargo/cargo-guizo run
```

`cargo-guizo test` runs the tests of your project there, and not those of its dependencies, as Cargo does.

If `from-cargo` says that a crate goes without a patch and there is one for another version, the `cargo update` that it prints takes that version.

## What was tried

[`tests/compare.py`](tests/compare.py) builds four small projects with Cargo and with Guizo and compares what the two programs print. In a run of [the workflow `crates`](../../.github/workflows/crates.yml) they have to print the same bytes.

<!-- A list, because a table of these cells is wider than the page. -->

- [**`text`**](tests/text/src/main.rs)<br>`serde_json`, `anyhow`, `regex` and `fastrand`, and two tests of its own
- [**`derives`**](tests/derives/src/main.rs)<br>`serde` and `thiserror` with their derives: renamed and left out fields, tagged enums, unknown fields refused
- [**`macros`**](tests/macros/src/main.rs)<br>`async-trait`, `strum` and `bytemuck` with their macros
- [**`collections`**](tests/collections/src/main.rs)<br>`smallvec`, `indexmap` and `flate2`

## How it works

1. Cargo resolves the versions and the features and runs the build scripts, as in any build. So **the code of your dependencies runs on your machine**, here as with Cargo.
2. The sources are copied to `target/guizo`, and each crate gets its patch.
3. A crate of macros is an ordinary library that turns tokens into tokens. `from-cargo` builds those of your project into one program, with [`expand`](expand/src/main.rs), and Guizo compiles that program.
4. The program reads the copies and writes in them what each macro gives. The compiler then sees plain code and runs nobody's code. You can read what it saw in `target/guizo/crates`.

[Decision 0016](../docs/DECISIONS/0016-macros-before-the-compiler.md) says why it is done so.

## What does not work

- A type parameter can't be `str`, a slice or a `dyn`. With a `HashMap` of the library that is no trouble. With `IndexMap<&str, _>`, `map.get("a")` has to be `map.get(&"a")`, which Rust takes too.
- A patch can leave out what the compiler has no way to say. That of `indexmap` has no slices of a map, for one. A program that uses such a part does not build.
- The processor's vector instructions have no name here, so `memchr` and the crates above it run their plain code, which is slower.
- `anyhow` keeps the memory of each error until the program ends.
- A crate of macros that defines them through a `macro_rules!` of its own, as `zerocopy-derive` does, is not recognized. It also has to use `proc-macro2`, as nearly all do.
- Only Linux on x86-64.

## Whose code this is

The patches are parts of the crates that they change, and each has the licence of its crate. The first line of a patch names the crate, its licence and where it comes from, and the folder [`ported/licenses`](ported/licenses) has the texts. For those under MIT or Apache-2.0 the text of Apache-2.0 is [the one of this repository](../../LICENSE). The projects themselves are not in this repository, and their authors have nothing to do with it. Please bring what fails here to us, and not to them.
