# Libraries of the community

People write good libraries in this language, each in a repository of its own. This folder has some of them, so that
they are tested with every compiler of Guizo, and so that your program can use them from one place.

**They are the work of their authors, and not of Guizo.** Each one below says who wrote it, under which licence, and at
which commit it was taken. Its licence is in its folder. Thank its authors, and tell them of a fault in their code too.

- **What was looked at.** Each library was read in part before it came in, for its licence, for what it does with bad
  input, and for what its proofs say. AI agents did most of that reading. It was no audit.
- **What was tested.** Its own tests ran with the compiler of Guizo, in a box with no network. The numbers below are
  from that run.
- **What is proved.** The compiler takes these libraries without their proofs here. What the authors say that they
  prove is given in their name.

## Use one

The folder of a project is the root of its own labels: `//lib/json` in `rattle-libs` means `rattle-libs/lib/json`. Copy
the packages that you need, with their licence, and keep their paths.

To run the tests of all of them, or of some, with a toolchain that you unpacked:

```sh
python3 guizo/ci/projects.py TOOLCHAIN rattle /tmp/scratch guizo/community/coilson guizo/community/lz4
```

## Add one

Name it in [community.toml](community.toml), clone it, and run [take.py](take.py). A file keeps the bytes of its origin. A
change goes to `fixes/FOLDER.patch`, and this page says that there is one. `take.py --check` finds any other change.

<!-- take.py writes what is below this line -->
