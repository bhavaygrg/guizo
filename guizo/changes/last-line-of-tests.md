### Fixed

- The runner of the tests of a crate runs the last test of a list that ends in no line break. It left that test out and said nothing. By THEMANnt.
- The first compiler of `bootstrap.sh` can build the part that reads files again. It stopped at two statics in stage 1, as AlxcBTW found, who wrote the correction. No bootstrap from nothing was run here.
