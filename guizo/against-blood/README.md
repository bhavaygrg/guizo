# Guizo beside Blood and Rust

The same programs, given to three compilers on one machine: [Guizo](../../README.md), [Blood](https://github.com/anomalyco/blood) and [Rust](https://www.rust-lang.org). [Guizo and Blood](../docs/GUIZO_AND_BLOOD.md) says what each language promises. This folder is what you can run.

<!-- results -->
The first public run has not been recorded yet. The [workflow `against-blood`](https://github.com/guizo-project/guizo/actions/workflows/against-blood.yml) shows its tables when it ends.
<!-- /results -->

## What is compared

- **[`safety`](safety)**<br>Nine faults, each written in the three languages, and beside each the program without the fault. Guizo gets them with `guizo prove`, Rust with `rustc -O`, and Blood with `blood check` and `blood build --release`. What a compiler accepts is run
- **[`speed`](speed)**<br>Eight programs. All must print the same bytes before one is timed, and they take turns. Blood has two maps, so the words are counted with both. The one source for Guizo and Rust is plain Rust
- **[`compile`](compile)**<br>How long a check and a build take, from nothing and after one line changed

## What it does not show

- A fault that is refused here says nothing of every other fault. Guizo has [open faults](../docs/KNOWN_LIMITATIONS.md) of its own.
- A proof is not free. It takes seconds where a check of types takes a fraction of one, and two of the nine programs needed a promise that somebody wrote.
- In a program written for proofs, `guizo build` leaves the checks out, because the proof takes their place. Build such a program without its proof, and it reads past the end of a list and goes on. Blood stops there, and is better at that. A program in Rust's dialect has the checks, and stops too.
- Blood runs on more systems, and its tests with a seed and its tools aren't compared here.
- A hosted machine is shared. A difference of less than a tenth counts as none here.

## Run it yourself

You need Docker, and a folder with the three compilers. [`run.sh`](run.sh) says which. The programs run without a network, and see only this folder, the compilers and what they build.

```sh
guizo/against-blood/run.sh TOOLS NEW_FOLDER
python3 guizo/against-blood/results.py NEW_FOLDER/results.json
```

If a program of Blood here could be written better, please send it: we want to compare with Blood at its best.
