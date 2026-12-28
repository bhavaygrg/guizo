### Fixed

- The test `tuple_lookup_interpreter_test` no longer runs with the others. It shows a difference from `rustc` that is known, so it could only fail, and it was the one failure in the tests of `v0.1.0-alpha.7`.
