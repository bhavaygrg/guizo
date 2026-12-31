// Copyright 2026 Caio Figueirôa
// SPDX-License-Identifier: Apache-2.0

//! Tasks of `tokio`: on one thread and on four, with `join!`, `select!`, timers, channels and files.

mod files;
mod one_thread;
mod select;
mod threads;

fn main() {
    println!("one_thread:");
    one_thread::main();
    println!("select:");
    select::main();
    println!("threads:");
    threads::main();
    println!("files:");
    files::main();
}
