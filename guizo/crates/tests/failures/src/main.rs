// Copyright 2026 Caio Figueirôa
// SPDX-License-Identifier: Apache-2.0
//! Errors that keep their own type inside an `io::Error`, a program that starts others in ways that only Unix has, and
//! three places where `from-cargo` has to say more than the project does: the name of a type parameter's type, a box
//! that a closure gives to a thread, and a change of the environment in an edition before 2024.

use std::error::Error;
use std::fmt::{self, Display};
use std::io::{self, Read};
use std::os::unix::process::CommandExt;
use std::process::Command;
use std::thread::{self, JoinHandle};

#[derive(Debug)]
struct Busy {
    after: u32,
}

impl Display for Busy {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "busy, try again after {} seconds", self.after)
    }
}

impl Error for Busy {}

fn wait_of(error: &io::Error) -> Option<u32> {
    error.get_ref()?.downcast_ref::<Busy>().map(|busy| busy.after)
}

/// The type of the error and its text, for a line of a log.
fn line<'a, E: Display, F: Fn(&'a E) -> String>(error: &'a E, shown: F) -> String {
    let whole = std::any::type_name::<E>();
    let name = whole.rsplit("::").next().unwrap_or(whole);
    format!("{name}: {}", shown(error))
}

fn size_and_name<T>(_: T) -> (usize, &'static str) {
    (std::mem::size_of::<T>(), std::any::type_name::<T>())
}

fn main() {
    let error = io::Error::other(Busy { after: 3 });
    println!("{} {:?}", line(&error, |it| it.to_string()), wait_of(&error));
    println!("{:?}", wait_of(&io::Error::from_raw_os_error(2)));
    println!("{:?}", size_and_name(7u16));
    match error.downcast::<Busy>() {
        Ok(busy) => println!("{}", busy.after),
        Err(other) => println!("{other}"),
    }

    let drained = |pipe: Option<Box<dyn Read + Send>>| -> JoinHandle<Vec<u8>> {
        thread::spawn(move || {
            let mut data = Vec::new();
            if let Some(mut pipe) = pipe {
                let _ = pipe.read_to_end(&mut data);
            }
            data
        })
    };
    let one = drained(Some(Box::new(&b"some bytes"[..])));
    println!("{} {}", one.join().unwrap().len(), drained(None).join().unwrap().len());

    // This edition has these two without `unsafe`.
    std::env::set_var("GREETING", format!("hello {}", ")"));
    std::env::set_var("PARTING", "bye");
    std::env::remove_var("PARTING");
    let done = Command::new("/bin/sh").arg0("greeter").args(["-c", "echo $GREETING ${PARTING-gone}"]).process_group(0).output().unwrap();
    print!("{}", String::from_utf8_lossy(&done.stdout));
    println!("{:?}", Command::new("/no/such/program").exec().kind());
}
