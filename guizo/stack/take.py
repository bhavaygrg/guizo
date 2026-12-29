# Copyright 2026 Caio Figueirôa
# SPDX-License-Identifier: Apache-2.0

"""Takes the libraries of crates.txt from a checkout of Open Rattle, or compares them with it.

Each source gets a note that says where it came from. Any other file is data of a test, and
stays as it is. Nothing else is changed here, so `--check` can take the note away and compare every file
with the origin, byte for byte. A change to a file is in EDITS, which this script makes, and the note of the
file says it.

A pull request may go ahead of the origin. ahead.txt names the files that one changed or brought, and `--ahead` writes
such lines, and what the notes of the files say of it. Those files are left out of what is written and compared.

Usage: python3 guizo/stack/take.py CHECKOUT_OF_OPEN_RATTLE [--commit COMMIT] [--check]
       python3 guizo/stack/take.py --commits
       python3 guizo/stack/take.py --ahead NUMBER LOGIN FILE...
"""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The files that get a note. The proved text of http's reader is an .rt file.
SOURCES = (".rs", ".rt")
COMMIT = "a0582d826dd6f805ca2345c12ac156852eceab3c"
# The libraries that the origin wrote later than that, each with the commit that it was taken from.
LATER = {"image": "f144776868b4908d77edc4db565615448bd2c98c", "lsp": "96275ebad9e52ca070c1cddf1e181b188da997a1",
         "orm": "36cabc6416eb132fd070071e7f00646da05bde2b"}
# Files that stay in the origin. Two are for PostgreSQL, whose client signs in with cryptography and is not here.
# Those of `image` are for JPEG: they follow the code of libjpeg and name no licence of it, so a person has to look first.
LEFT_OUT = frozenset({"orm/src/backend/postgres.rs", "orm/src/tests/server.rs", "image/src/jpeg.rs",
                      *(f"image/src/jpeg/{it}.rs" for it in ("color", "dct", "decode", "encode", "entropy", "meta", "tests")),
                      # Of `client`: WebSocket, the pool of connections, cookies, and what tests TLS.
                      *(f"client/src/{it}.rs" for it in ("cookie", "pool", "websocket", "tests/client_auth", "tests/cookie",
                                                         "tests/pool", "tests/pooled_tls", "tests/secure", "tests/tls",
                                                         "tests/websocket")),
                      # Of `redis`: what tests TLS.
                      "redis/src/tests/secure.rs"})
# Libraries of crates.txt that are not from Open Rattle. guizo/stack/README.md says where each is from.
OWN = frozenset({"normalization", "regex-lite", "terminal", "watch"})
# Before a test that needs a panic to be caught, or the words that the test program of `rustc` knows.
ONLY_RUSTC = '#[cfg(panic = "unwind")]\n'
# FILE: what the note says of the change, and the pairs of the text of the origin, which stands there once, and ours.
# Two texts in the place of the first are where a part begins and what stands behind it.
EDITS: dict[str, tuple[str, list[tuple[str | tuple[str, str], str]]]] = {
    "toml/src/tests.rs": (
        "this note was added, and a comment after each address of the example, for leak-scan",
        [
            ('  ip = "10.0.0.1"\n', '  ip = "10.0.0.1" # leakscan:allow private-ipv4\n'),  # leakscan:allow private-ipv4
            ('  ip = "10.0.0.2"\n', '  ip = "10.0.0.2" # leakscan:allow private-ipv4\n'),  # leakscan:allow private-ipv4
            ('Some("10.0.0.1"));\n', 'Some("10.0.0.1")); // leakscan:allow private-ipv4\n'),  # leakscan:allow private-ipv4
        ],
    ),
    "server/src/lib.rs": (
        "this note was added, and what it says of the crate `https`, which is not here",
        [
            ("//! (`Plain` is the socket itself; the `https` crate has TLS). `Transport::accept` runs",
             "//! (`Plain` is the socket itself, and the only one here: there is no TLS). `Transport::accept` runs"),
            ("/// (the `https` crate has TLS).\n", "/// (none is here, so there is no TLS).\n"),
        ],
    ),
    "image/src/lib.rs": (
        "this note was added, and JPEG left out, so a file of that format is `Unsupported`",
        [
            ("//! `image`: PNG and JPEG read and written, and pictures made smaller, in\n", "//! `image`: PNG read and written, and pictures made smaller, in\n"),
            ("//! PNG (`png`) and JPEG (`jpeg`), resampling (`resize`), and turning colours\n", "//! PNG (`png`), resampling (`resize`), and turning colours\n"),
            ("other formats (AVIF, WebP, GIF)", "other formats (JPEG, AVIF, WebP, GIF)"),
            ("//! The properties it keeps, tested in `tests.rs`, `png/tests.rs`,\n//! `jpeg/tests.rs` and `icc/tests.rs`:\n"
             "//! - a picture reads as other decoders read it, exactly: a JPEG as\n//!   libjpeg-turbo, a PNG as Pillow and ImageMagick, checked against fixed\n"
             "//!   files written by other encoders and, in `test.py`, against Pillow on\n//!   random files;\n"
             "//! - what `png::encode` writes reads back as the same pixels, and what\n//!   `jpeg::encode` writes reads back close to them;\n",
             "//! The properties it keeps, tested in `tests.rs`, `png/tests.rs`\n//! and `icc/tests.rs`:\n"
             "//! - a picture reads as Pillow and ImageMagick read it, exactly, checked\n//!   against fixed files written by other encoders;\n"
             "//! - what `png::encode` writes reads back as the same pixels;\n"),
            ("one that uses a part of the format that is not read here (a CMYK JPEG,\n//!   a PNG with a gamma other than sRGB's) is `Unsupported`",
             "one that uses a part of the format that is not read here (a PNG with\n//!   a gamma other than sRGB's), or is a JPEG, is `Unsupported`"),
            ("pub mod jpeg;\n", ""),
            ("/// The formats read and written here.\n", "/// The formats that are known by their first bytes. Only PNG is read and written here.\n"),
            ("/// The picture in `bytes`, PNG or JPEG by its first bytes.\n", "/// The picture in `bytes`, if they are a PNG by the first of them.\n"),
            ("jpeg::decode(bytes).map(|image| (Format::Jpeg, image))", "Err(Error::Unsupported(\"a JPEG\"))"),
        ],
    ),
    "image/src/tests.rs": (
        "this note was added, and the test of what a file is by its first bytes asks that a JPEG is refused",
        [
            ("use crate::{Error, Format, Image, MAX_PIXELS, decode, jpeg, png, resize};\n", "use crate::{Error, Format, Image, MAX_PIXELS, decode, png, resize};\n"),
            ("    let as_jpeg = jpeg::encode(&image, 90).unwrap();\n", "    let as_jpeg = [0xFF, 0xD8, 0xFF, 0xE0];\n"),
            ("    assert!(matches!(decode(&as_jpeg), Ok((Format::Jpeg, read)) if read.width() == 3 && read.height() == 2));\n",
             "    assert!(matches!(decode(&as_jpeg), Err(Error::Unsupported(_))));\n"),
        ],
    ),
    "orm/src/lib.rs": (
        "this note was added, and what it says of `postgres`, which is not here",
        [
            ("queries instead of SQL strings. It works with `db` and `postgres`, and\n", "queries instead of SQL strings. It works with `db`, and\n"),
            ("has to do, with one adapter each for `db` and `postgres` (`backend`). Never\n", "has to do, with an adapter for `db` (`backend`). Never\n"),
        ],
    ),
    "orm/src/backend.rs": (
        "this note was added, and the adapter for `postgres` left out, which is not here",
        [
            ("mod postgres;\n", ""),
            ("/// The error of the database's own client, as it came. To act on one, ask for its type:\n"
             "    /// `error.downcast_ref::<postgres::Error>()`. `db` gives a text and no type.\n",
             "/// The error of the database's own client, as it came. `db` gives a text and no type.\n"),
        ],
    ),
    "orm/src/tests.rs": (
        "this note was added, the tests of the adapter for `postgres` left out, and the one that catches a panic left to `rustc`",
        [
            ("mod server;\n", ""),
            ("#[test]\nfn a_panic_in_a_transaction_rolls_it_back", ONLY_RUSTC + "#[test]\nfn a_panic_in_a_transaction_rolls_it_back"),
        ],
    ),
    "orm/src/tests/suite.rs": (
        "this note was added, what asks a server of PostgreSQL left out, and the two tests that catch a panic or start themselves again left to `rustc`",
        [
            ("impl Idle for postgres::Connection {\n    fn is_idle(&self) -> bool {\n"
             "        self.tx_status() == postgres::TxStatus::Idle\n    }\n}\n\n", ""),
            ("#[test]\nfn a_panic_in_a_transaction_of_the_embedded", ONLY_RUSTC + "#[test]\nfn a_panic_in_a_transaction_of_the_embedded"),
            (("/// A connection to the scratch database that", "/// A panic ends a program built with Rattle"), ""),
            ("#[test]\nfn a_program_that_dies", ONLY_RUSTC + "#[test]\nfn a_program_that_dies"),
            ("            let Some(mut server) = server(\"orm_dies\") else { std::process::abort() };\n"
             "            transaction(&mut server, |server| -> Result<(), Error> {\n"
             "                delete_all(notes::table).execute(server)?;\n"
             "                std::process::abort()\n            })\n", "            std::process::abort()\n"),
            ("        let _ = transaction(&mut db, |db| {\n", "        let _ = transaction(&mut db, |db| -> Result<(), Error> {\n"),
            ("    let mut server = server(\"orm_dies\");\n    if let Some(server) = &mut server {\n"
             "        one_note(server);\n    }\n", ""),
            ("    if let Some(server) = &mut server {\n        is_as_before(server);\n"
             "        server.execute(\"DROP SCHEMA orm_dies CASCADE\", &[]).unwrap();\n    }\n", ""),
        ],
    ),
    "client/src/lib.rs": (
        "this note was added, and TLS, WebSocket, the pool of connections and the cookies left out",
        [
            (("//! `client`: an HTTP/1.1 client", "pub mod request;\n"),
             "//! `client`: an HTTP/1.1 client over a plain `TcpStream`.\n"
             "//!\n"
             "//! There is no TLS here. `Request::new` refuses an `https://` URL, so what was\n"
             "//! meant to be encrypted is never sent in the clear. `http://` is plain: anybody\n"
             "//! on the way can read and change what goes and what comes back. Use it for\n"
             "//! services on this machine or on a private network.\n"
             "//!\n"
             "//! Owns: `send`, which connects, writes one request and reads the answer,\n"
             "//! and `open`, which gives the head and leaves the body to be read as it\n"
             "//! arrives (a stream of events). Each uses one connection for one request,\n"
             "//! with `Connection: close`. Redirects are not followed: where a 3xx answer\n"
             "//! leads is for the caller to judge, and a client that follows blindly can be\n"
             "//! sent to a place the caller never named.\n"
             "//!\n"
             "//! `send` sends a request that opts into `Expect: 100-continue` (RFC 9110\n"
             "//! section 10.1.1, `Request::expect_continue`) in two parts: the head first,\n"
             "//! then a wait for `100 Continue` with a short deadline (`CONTINUE_WAIT`,\n"
             "//! never past the overall `Options.timeout`), then the body. A final status\n"
             "//! instead of `100` is returned without the body being sent.\n"
             "//!\n"
             "//! What it decides is in modules without IO: `url` reads a URL, `request`\n"
             "//! writes the request bytes, `response` reads the head and finds the end of\n"
             "//! the body; chunks are decoded by `http::chunked`.\n"
             "//!\n"
             "//! What it keeps, tested in `tests.rs`: the answer is the same whether bytes\n"
             "//! arrive all at once or one at a time; a body that ends early is an error,\n"
             "//! never a short answer; the head and the fields have a limit; the error tells\n"
             "//! a bad URL, a bad request, no connection, a timeout, a malformed answer and\n"
             "//! an answer that is too large apart. For `send`, the body has a limit too, and\n"
             "//! one deadline covers the whole exchange: looking up the host, connecting,\n"
             "//! writing and reading. `open` is for an answer of any length: the deadline\n"
             "//! covers it up to the head, then each read of the body waits at most that\n"
             "//! long, and `max_body` refuses only a `Content-Length` above it.\n"
             "\n"),
            ("pub mod websocket;\n", ""),
            ("use std::sync::Arc;\n", ""),
            ("use tls::client::{ClientConfig, ServerName};\nuse tls::stream::TlsStream;\nuse x509::trust::RootVerifier;\n\n"
             "pub use x509::trust::Roots;\n\n", "\n"),
            (("    /// The certificates to trust for `https://`", "}\n\nimpl Default for Options"), ""),
            ("max_body: 10 * 1024 * 1024, tls: None }", "max_body: 10 * 1024 * 1024 }"),
            (("    /// The TLS handshake or channel failed", "}\n\nconst BODY_ENDED"), ""),
            (" | Error::Tls(tls::stream::Error::Truncated))", ")"),
            ("    // (a secure connection says goodbye with a `close_notify` when it is dropped here)\n", ""),
            ("        Conn::set_deadline(self, deadline);\n", "        self.deadline = deadline;\n"),
            (("/// One connection of this client, plain or secured", "/// Connects to the host of `url` by `deadline`, trying each address."),
             "/// One connection of this client: what an exchange reads and writes.\n"
             "type Conn = Within;\n\n"
             "/// Connects to the host of `url` by `deadline`. `Request::new` lets no `https://` URL come this far.\n"
             "fn dial(url: &Url, _options: &Options, deadline: Instant) -> Result<Conn, Error> {\n"
             "    Ok(Within { stream: connect(url, deadline)?, deadline })\n"
             "}\n\n"),
            (("/// Says what an `io::Error` of a connection means.", "trait Explain {"),
             "/// Says what an `io::Error` of a connection means.\n"),
            (("impl Explain for TlsStream<TcpStream> {", "/// A reader that nothing is known about"), ""),
            (("fn connect_failure(", "/// Reads more from `stream` onto `buf`"), ""),
            ("pub(crate) struct Answered {", "#[allow(dead_code)] // The pool of the origin, which is not here, reads the last three.\npub(crate) struct Answered {"),
        ],
    ),
    "client/src/request.rs": (
        "this note was added, and `Request::new` refuses an `https://` URL",
        [
            ("        Ok(Request { method: method.to_string(), url: Url::parse(url)?, headers: Vec::new(), body: Vec::new(), expect_continue: false })\n",
             "        let url = Url::parse(url)?;\n"
             "        if url.secure {\n"
             "            return Err(Error::BadUrl(\"https:// is refused: this client has no TLS, and sends nothing in the clear in its place\"));\n"
             "        }\n"
             "        Ok(Request { method: method.to_string(), url, headers: Vec::new(), body: Vec::new(), expect_continue: false })\n"),
        ],
    ),
    "client/src/tests.rs": (
        "this note was added, the tests of what is not here left out, one changed for `https://`, three added and comments for leak-scan",
        [
            ("    // An https URL is read; whether it may be used depends on `Options.tls` (see `tests/tls.rs`).\n"
             "    assert!(Request::new(\"GET\", \"https://h/\").is_ok());\n",
             "    // `Url` reads an https URL, and no request is made for one.\n"
             "    assert!(matches!(Request::new(\"GET\", \"https://h/\"), Err(Error::BadUrl(_))));\n"),
            (("mod secure;\n", "mod expect100;\n"),
             "// The Guizo project added these three.\n\n"
             "#[test]\n"
             "fn a_request_for_an_https_url_cannot_be_made() {\n"
             "    for text in [\"https://127.0.0.1/\", \"HTTPS://localhost:80/x\", \"hTtPs://[::1]:8080/\"] {\n"
             "        let error = Request::new(\"GET\", text).unwrap_err();\n"
             "        assert!(matches!(error, Error::BadUrl(why) if why.contains(\"no TLS\")), \"{text}: {error:?}\");\n"
             "    }\n"
             "}\n\n"
             "#[test]\n"
             "fn a_redirect_to_https_is_given_to_the_caller_and_cannot_be_followed() {\n"
             "    let script = b\"HTTP/1.1 301 Moved\\r\\nLocation: https://h/\\r\\nContent-Length: 0\\r\\n\\r\\n\";\n"
             "    let (address, thread) = peer(script.to_vec(), usize::MAX);\n"
             "    let answer = send(&get(&format!(\"http://{address}/\")), &options()).unwrap();\n"
             "    thread.join().unwrap();\n"
             "    assert_eq!(answer.status, 301);\n"
             "    let to = answer.header(\"location\").unwrap();\n"
             "    assert!(matches!(Request::new(\"GET\", to), Err(Error::BadUrl(_))));\n"
             "}\n\n"
             "#[test]\n"
             "fn a_bare_line_break_in_a_field_of_an_answer_is_refused() {\n"
             "    for field in [\"X: a\\rSet-Cookie: b\", \"X: a\\nSet-Cookie: b\", \"X\\r: a\", \"X: a\\r\"] {\n"
             "        let wire = format!(\"HTTP/1.1 200 OK\\r\\n{field}\\r\\nContent-Length: 0\\r\\n\\r\\n\");\n"
             "        let answer = read(\"GET\", wire.as_bytes(), &options());\n"
             "        assert!(matches!(answer, Err(Error::Malformed(_))), \"{field:?}\");\n"
             "    }\n"
             "}\n\n"),
            ("mod cookie;\nmod websocket;\nmod pool;\nmod pooled_tls;\n", ""),
            ('"http://192.168.0.1/", "http://0.0.0.0/", "http://[::]/", "http://[::ffff:192.0.2.1]/"] {\n',  # leakscan:allow private-ipv4
             '"http://192.168.0.1/", "http://0.0.0.0/", "http://[::]/", "http://[::ffff:192.0.2.1]/"] { // leakscan:allow private-ipv4\n'),  # leakscan:allow private-ipv4
            ('        "http://example.com@evil.test/",\n',  # leakscan:allow email
             '        "http://example.com@evil.test/", // leakscan:allow email\n'),  # leakscan:allow email
            ('"http://example.com@evil.test/"] {\n',  # leakscan:allow email
             '"http://example.com@evil.test/"] { // leakscan:allow email\n'),  # leakscan:allow email
        ],
    ),
    "lsp/src/check.rs": (
        "this note was added, a shell gives the check its output file, which the library of Guizo cannot do yet, and what the check started is stopped with it",
        [
            ("//! Runs the check command beside the server, once the typing pauses.\n",
             "//! Runs the check command beside the server, once the typing pauses.\n"
             "//!\n"
             "//! What it prints goes into a file. A shell opens that one and then becomes the\n"
             "//! command, in a session of its own. `guizo check` is a script that starts the\n"
             "//! compiler, so to stop it is to stop all that it started.\n"),
            ("use std::fs::{self, File};\n", "use std::fs::File;\n"),
            ("/// How long nothing has to change", "/// Opens the file of the report, and becomes the command that stands behind it.\n"
             "const INTO_REPORT: &str = \"exec >\\\"$1\\\" 2>&1; shift; exec setsid \\\"$@\\\"\";\n\n"
             "/// How a shell ends that could not run the command, or did not find it.\nconst NOT_RUN: [i32; 2] = [126, 127];\n\n"
             "/// How long nothing has to change"),
            ("        // Neither does anything to one that has ended and was waited for.\n",
             "        // One that has ended was waited for, and its number may be that of another by now.\n"
             "        if let Ok(None) = self.0.try_wait() {\n"
             "            let _ = Command::new(\"/bin/sh\")\n"
             "                .args([\"-c\", \"kill -s KILL -- \\\"-$1\\\"\", \"stop\"])\n"
             "                .arg(self.0.id().to_string())\n"
             "                .stderr(Stdio::null())\n"
             "                .status();\n"
             "        }\n"
             "        // Neither does anything to one that has ended and was waited for.\n"),
            ("        let passed = status?.is_some_and(|s| s.success());\n"
             "        Ok(Some(Ended { report: String::from_utf8_lossy(&report).into_owned(), passed, shadow }))\n",
             "        let report = String::from_utf8_lossy(&report).into_owned();\n"
             "        let status = status?;\n"
             "        if status.and_then(|s| s.code()).is_some_and(|code| NOT_RUN.contains(&code)) {\n"
             "            return Err(io::Error::other(report));\n"
             "        }\n"
             "        Ok(Some(Ended { report, passed: status.is_some_and(|s| s.success()), shadow }))\n"),
            ("    let report = fs::File::create(shadow.file(\"report\"))?;\n    let child = Command::new(program)\n",
             "    let child = Command::new(\"/bin/sh\")\n        .args([\"-c\", INTO_REPORT, \"check\"])\n"
             "        .arg(shadow.file(\"report\"))\n        .arg(program)\n"),
            ("        .stdin(Stdio::null())\n        .stdout(report.try_clone()?)\n        .stderr(report)\n", "        .stdin(Stdio::null())\n"),
        ],
    ),
    "lsp/src/shadow.rs": (
        "this note was added, and the copy has the name of the workspace and a path that comes again, since `guizo check` takes the name of a crate from its folder and keeps what held by its path",
        [
            ("use std::collections::HashMap;\nuse std::io::{self, Write};\n", "use std::collections::HashMap;\nuse std::ffi::{OsStr, OsString};\nuse std::io::{self, Write};\n"),
            ("use std::sync::atomic::{AtomicU32, Ordering};\nuse std::time::{SystemTime, UNIX_EPOCH};\nuse std::{env, fs, process};\n", "use std::{env, fs};\n"),
            ("pub struct Shadow {\n    folder: PathBuf,\n}\n",
             "pub struct Shadow {\n    folder: PathBuf,\n    /// The name of the workspace's folder.\n    name: OsString,\n}\n\n"
             "/// How many copies there can be at once, with those that a killed server left.\nconst MOST: u32 = 1000;\n"),
            (("        let time = SystemTime::now()", "        // From here on, a failure drops it"),
             "        // The first name that is free, so that the next copy is where this one was.\n"
             "        // `create` refuses a folder that exists, so nobody else can have made it.\n"
             "        let mut number = 0;\n"
             "        let folder = loop {\n"
             "            let folder = env::temp_dir().join(format!(\"rattle-lsp-{number}\"));\n"
             "            match create(&folder) {\n"
             "                Ok(()) => break folder,\n"
             "                Err(e) if e.kind() == io::ErrorKind::AlreadyExists && number < MOST => number += 1,\n"
             "                Err(e) => return Err(e),\n"
             "            }\n"
             "        };\n"),
            ("        let shadow = Shadow { folder: folder.canonicalize()? };\n",
             "        let name = root.file_name().unwrap_or(OsStr::new(\"workspace\")).to_owned();\n"
             "        let shadow = Shadow { folder: folder.canonicalize()?, name };\n"
             "        create(&shadow.file(\"workspace\"))?;\n"),
            ("        self.folder.join(\"workspace\")\n", "        self.file(\"workspace\").join(&self.name)\n"),
        ],
    ),
    "lsp/src/tests.rs": (
        "this note was added, one text is given to `fs::write` as a `&str`, since ours takes no `&&str`, and two tests were added, of the copy and of a check that is stopped",
        [("/// An editor that speaks to a server.\n",
          "// The Guizo project added these two.\n\n#[test]\nfn the_copy_has_the_name_of_the_workspace_and_a_path_that_comes_again() {\n"
          "    let folder = Folder::new(&[(\"my crate/src/lib.rt\", \"\")]);\n"
          "    let root = folder.0.join(\"my crate\");\n"
          "    let copy = || Shadow::new(&root, &HashMap::new()).unwrap();\n"
          "    let (one, other) = (copy(), copy());\n"
          "    assert_ne!(one.root(), other.root());\n"
          "    for shadow in [&one, &other] {\n"
          "        assert_eq!(shadow.root().file_name(), Some(std::ffi::OsStr::new(\"my crate\")));\n"
          "        assert!(shadow.root().join(\"src/lib.rt\").exists());\n"
          "    }\n"
          "    // Other tests make copies too, so the same path is free again soon, and not always at once.\n"
          "    let first = one.root();\n"
          "    drop(one);\n"
          "    assert!((0..1000).any(|_| copy().root() == first));\n"
          "}\n\n"
          "#[test]\nfn what_a_check_started_is_stopped_with_it() {\n"
          "    let folder = Folder::new(&[]);\n"
          "    let file = folder.0.join(\"number\");\n"
          "    let script = format!(\"sleep 60 & echo $! > '{}'; wait\", file.display());\n"
          "    let mut editor = Editor::new(&[\"sh\", \"-c\", &script], &[(\"src/lib.rt\", \"\")]);\n"
          "    editor.open(\"src/lib.rt\", \"a\");\n"
          "    editor.start();\n"
          "    let comes = |what: &dyn Fn() -> bool| (0..1000).any(|_| what() || { std::thread::sleep(Duration::from_millis(10)); false });\n"
          "    assert!(comes(&|| fs::read_to_string(&file).is_ok_and(|text| text.ends_with('\\n'))));\n"
          "    let started = Path::new(\"/proc\").join(fs::read_to_string(&file).unwrap().trim());\n"
          "    assert!(started.exists());\n"
          "    editor.change(\"src/lib.rt\", \"b\");\n"
          "    assert!(comes(&|| !started.exists()));\n"
          "}\n\n/// An editor that speaks to a server.\n"),
         ("            fs::write(path, text).unwrap();\n        }\n        folder\n", "            fs::write(path, *text).unwrap();\n        }\n        folder\n")],
    ),
    "redis/src/lib.rs": (
        "this note was added, and TLS left out",
        [
            (("//! `redis`: a blocking", "pub mod error;\n"),
             "//! `redis`: a blocking Redis client over a plain `TcpStream`.\n"
             "//!\n"
             "//! There is no TLS here, so everything crosses the network readable, the\n"
             "//! password included, and anybody on the way can change it. Use it on this\n"
             "//! machine or on a private network only, never across the internet.\n"
             "//!\n"
             "//! Owns: `Connection`, which connects, optionally signs in with `AUTH` and\n"
             "//! picks a database with `SELECT`, sends commands as arrays of bulk strings,\n"
             "//! and reads the replies with an incremental parser for RESP2 and RESP3\n"
             "//! (after `HELLO 3`). Typed helpers cover `GET`, `SET` with expiry, `DEL`,\n"
             "//! `INCR` and `EXPIRE`; `pipe` sends several commands in one write and reads\n"
             "//! all the replies.\n"
             "//!\n"
             "//! What it decides is in the module without IO: `resp` parses what the server\n"
             "//! sends and writes what we send, with limits on the nesting depth, the\n"
             "//! element count, the bulk size, the line length and the total size of a\n"
             "//! reply. What stays here is the socket and the deadlines.\n"
             "//!\n"
             "//! What it keeps, tested in `tests.rs`: the same reply whether bytes arrive\n"
             "//! whole or one at a time; every length checked before it allocates; no panic\n"
             "//! on what a server sends; a server error reply is returned as an error that\n"
             "//! leaves the connection usable; a push message is read and dropped, never\n"
             "//! taken for a reply; a reply of a type a typed helper does not expect is a\n"
             "//! protocol error; a timeout or a protocol error makes the connection\n"
             "//! unusable and every later call says `Error::Unusable`; one deadline covers\n"
             "//! the whole reply, so a server that sends a byte now and then cannot hold the\n"
             "//! caller.\n"
             "\n"),
            ("pub use x509::trust::Roots;\n", ""),
            ("use std::sync::Arc;\n", ""),
            ("use tls::client::{ClientConfig, ServerName};\nuse tls::stream::{ConnectError, TlsStream};\nuse x509::trust::RootVerifier;\n", ""),
            (("    /// TLS, or none (plain text). See `Tls`.\n", "impl Config {\n    pub fn new("), "}\n\n"),
            ("resp3: false, tls: None }", "resp3: false }"),
            (("    /// Asks for TLS with the roots to trust", "}\n\nimpl std::fmt::Debug for Config"), ""),
            ('            .field("tls", &self.tls)\n', ""),
            ("    /// For connecting, the TLS handshake and the start-up commands (`HELLO`,\n    /// `AUTH`, `SELECT`) together.\n",
             "    /// For connecting and the start-up commands (`HELLO`, `AUTH`, `SELECT`)\n    /// together.\n"),
            (("/// The settings of the TLS client", "fn failure(e: io::Error)"), ""),
            (("/// The most that ending a connection waits", "/// The transport and the parser"),
             "/// The socket.\nenum Transport {\n    Plain(TcpStream),\n}\n\n"),
            (("    /// What an `io::Error` of the transport means.", "    /// Writes all of `bytes`."),
             "    /// What an `io::Error` of the socket means.\n    fn failed(&self, e: io::Error) -> Error {\n        failure(e)\n    }\n\n"),
            (" (A TLS stream does the same with the\n    /// deadline it is given.)", ""),
            (("        // Also for no bytes at all", "        while !bytes.is_empty() {"), ""),
            ("                Transport::Tls(stream) => stream.write(slice),\n", ""),
            (("        // A TLS stream may have taken bytes", "    /// Reads one whole reply value"), "        Ok(())\n    }\n\n"),
            ("                Transport::Tls(stream) => {\n                    stream.set_deadline(Some(deadline));\n"
             "                    stream.read(&mut chunk)\n                }\n", ""),
            (("    /// Tells the server that no more comes", "    /// Reads the reply to one command, stopping"),
             "    fn shut_down(&self) {\n        let Transport::Plain(socket) = &self.transport;\n"
             "        let _ = socket.shutdown(Shutdown::Both);\n    }\n\n"),
            ("    /// Connects, runs the TLS handshake (when `config.tls` is set), then sends\n", "    /// Connects, then sends\n"),
            ("        let secure = config.tls.as_ref().map(|tls| secure_config(config, tls)).transpose()?;\n", ""),
            (("        // TLS comes first and carries everything else", "        let mut conn = Connection {"),
             "        let transport = Transport::Plain(stream);\n"),
            ("            // Until it has signed in: a start-up that fails ends at once, with\n            // no wait past the deadline for a `close_notify`.\n",
             "            // Until it has signed in.\n"),
            ("        if !self.unusable {\n            self.wire.say_end();\n        }\n", ""),
        ],
    ),
    "redis/src/error.rs": (
        "this note was added, and the error of TLS left out",
        [
            (("    /// The secure channel failed", "    /// The server sent something"), ""),
            ("            Error::Tls(e) => e.fmt(f),\n", ""),
        ],
    ),
    "redis/src/tests.rs": (
        "this note was added, and the tests of TLS left out",
        [("mod secure;\n\n", "")],
    ),
    "middleware/src/tests.rs": (
        "this note was added, the test that catches a panic left to `rustc`, and three hosts given reserved names",
        [
            # Nobody has an address at a name that is reserved for examples.
            ('@evil.com"', '@evil.example"'),
            ('"https://evil.com@', '"https://evil.example@'),
            ('@a.com"', '@a.example"'),
            ("#[test]\nfn layers_see_a_404_and_a_405_and_a_panic_skips_them(", ONLY_RUSTC + "#[test]\nfn layers_see_a_404_and_a_405_and_a_panic_skips_them("),
        ],
    ),
}
# Tests of `server` that need a panic to be caught, or start their own program again with the words of `rustc`.
SERVER_ONLY_RUSTC = {
    "tests.rs": (
        "a_failure_in_the_first_piece_gives_a_clean_500_not_a_cut_200",
        "a_panicking_handler_closes_the_connection",
        "a_panicking_handler_gets_500",
        "a_streamed_body_that_fails_is_cut_with_no_end_and_the_connection_closes",
        "head_errors_send_no_body",
        "the_server_answers_over_a_real_socket_and_survives_a_panic",
    ),
    "tests/asynch.rs": (
        "a_101_hands_the_socket_over_and_a_switch_that_cannot_be_served_is_refused",
        "a_head_request_gets_no_body_after_a_panicking_handler",
        "a_panicking_handler_gets_500_and_the_server_keeps_serving",
        "a_stop_ends_every_waiting_connection_whatever_their_number",
        "a_streamed_response_gets_the_answer_of_the_thread_mode",
        "switched_connections_have_their_own_limit_and_do_not_count_in_the_connection_limit",
        "two_thousand_idle_connections_and_active_requests_are_served_by_a_fixed_number_of_threads",
    ),
    "tests/h2.rs": (
        "the_server_answers_errors_as_over_http_1",
    ),
    "tests/switch.rs": (
        "a_101_hands_the_socket_over_with_the_bytes_read_past_the_request",
    ),
    "tests/transport.rs": (
        "a_connection_that_fails_to_set_up_is_closed_unanswered_counted_and_leaves_its_place",
    ),
}
EDITS |= {
    f"server/src/{file}": (
        "this note was added, and the tests that catch a panic or start themselves again left to `rustc`",
        [(f"#[test]\nfn {test}(", f"{ONLY_RUSTC}#[test]\nfn {test}(") for test in tests],
    )
    for file, tests in SERVER_ONLY_RUSTC.items()
}
EDITS["server/src/tests/h2.rs"] = (
    "this note was added, a comment after an address for leak-scan, and the test that catches a panic left to `rustc`",
    [*EDITS["server/src/tests/h2.rs"][1], ('("10.0.0.1", "x"), ("a:", "\\u{e9}")] {\n',  # leakscan:allow private-ipv4
                                           '("10.0.0.1", "x"), ("a:", "\\u{e9}")] { // leakscan:allow private-ipv4\n')],
)
# A test formats the first of these and wants the second, so both have the same note, which names their folder.
ONE_NOTE = {f"ui/src/tests/golden/page.{it}.rs": "ui/src/tests/golden" for it in ("in", "out")}
# A test compares the code of this file with another one, and passes over comments that begin so.
INNER_NOTE = frozenset({"http/src/head.rt"})
# What a crate has beside src/ that its tests read.
BESIDE = {"lsp": ["editor"], "ui": ["editor"]}
NOTE = """\
// SPDX-License-Identifier: Apache-2.0
//
// From Open Rattle (https://github.com/openrattleorg/rattle), {path}, commit
// {commit}, under Apache-2.0.
// Modified by the Guizo project: {changes}.

"""
ONLY_THE_NOTE = "this note was added, and nothing else changed"
MODIFIED = "Modified by the Guizo project: "
AHEAD = "ahead.txt"


def crates() -> list[str]:
    """The folders that crates.txt names, without those that have a fourth part: a script of their own takes them,
    and without those that are not from Open Rattle."""
    lines = (HERE / "crates.txt").read_text(encoding="utf-8").splitlines()
    named = [line.split(":")[0] for line in lines if line and not line.startswith("#") and line.count(":") == 2]
    return [name for name in named if name not in OWN]


def ahead(here: Path = HERE) -> dict[str, str]:
    """The files that are ahead of the origin, each with its pull requests."""
    lines = (here / AHEAD).read_text(encoding="utf-8").splitlines()
    return dict(line.split(": ", 1) for line in lines if line and not line.startswith("#"))


def go_ahead(here: Path, number: int, login: str, names: list[str]) -> None:
    """Writes in ahead.txt, and in the note of each source, that this pull request changed the files or brought them."""
    said, listed = f"pull request {number}, by {login}", ahead(here)
    for name in names:
        if said in listed.get(name, "").split("; "):
            continue
        listed[name] = "; ".join([it for it in [listed.get(name)] if it] + [said])
        if not name.endswith(SOURCES):
            continue
        path = here / name
        text = path.read_bytes().decode("utf-8")
        line = next((it for it in text.split("\n\n")[0].split("\n") if MODIFIED in it), None)
        if line is None:
            text = f"// SPDX-License-Identifier: Apache-2.0\n//\n// Brought to the Guizo project by {said}.\n\n{text}"
        else:
            before = line.removesuffix(".").replace(ONLY_THE_NOTE, "this note was added")
            text = text.replace(line, f"{before}, and {said}, changed it.", 1)
        path.write_bytes(text.encode("utf-8"))
    comments = [line for line in (here / AHEAD).read_text(encoding="utf-8").splitlines() if line.startswith("#")]
    lines = [*comments, *(f"{name}: {listed[name]}" for name in sorted(listed))]
    (here / AHEAD).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def folders_of(name: str) -> list[str]:
    return ["src", *BESIDE.get(name, [])]


def commit_of(name: str, commit: str) -> str:
    return LATER.get(name, commit)


def origin(checkout: Path, commit: str, names: list[str]) -> dict[str, bytes]:
    """The files of those crates, each at the commit that it is from, by their path under stack/."""
    found: dict[str, bytes] = {}
    for at in sorted({commit_of(name, commit) for name in names}):
        folders = [f"stack/{name}/{folder}" for name in names if commit_of(name, commit) == at for folder in folders_of(name)]
        done = subprocess.run(["git", "-C", str(checkout), "archive", at, *folders], capture_output=True, check=True)
        with tarfile.open(fileobj=io.BytesIO(done.stdout)) as archive:
            found |= {it.name.removeprefix("stack/"): archive.extractfile(it).read() for it in archive if it.isfile()}
    return {name: data for name, data in found.items() if name not in LEFT_OUT}


def ours(name: str, data: bytes, commit: str) -> bytes:
    """A file of the origin as it is here."""
    changes, edits = EDITS.get(name, (ONLY_THE_NOTE, []))
    for old, new in edits:
        texts = [it.encode("utf-8") for it in ((old,) if isinstance(old, str) else old)]
        for text in texts:
            if data.count(text) != 1:
                raise SystemExit(f"{name} of the origin does not have {text.decode('utf-8')!r} once: look at EDITS")
        begins = data.index(texts[0])
        behind = begins + len(texts[0]) if len(texts) == 1 else data.index(texts[1])
        data = data[:begins] + new.encode("utf-8") + data[behind:]
    if not name.endswith(SOURCES):
        return data
    note = NOTE.format(path=f"stack/{ONE_NOTE.get(name, name)}", commit=commit, changes=changes)
    if name in INNER_NOTE:
        note = note.replace("//", "//!").replace("https://!", "https://")
    return note.encode("utf-8") + data


def differences(files: dict[str, bytes], names: list[str], root: Path = HERE) -> list[str]:
    """Where the folder and what this script would write do not agree. A file that is ahead has to be here, and to
    differ: one that the origin has caught up with leaves the list."""
    here = {path.relative_to(root).as_posix() for name in names for folder in folders_of(name)
            for path in (root / name / folder).rglob("*") if path.is_file()}
    front = ahead(root)
    found = [f"{name} is not in the origin" for name in sorted(here - set(files) - set(front))]
    found += [f"{name} is not here" for name in sorted((set(files) | set(front)) - here)]
    found += [f"{name} is not what the origin has" for name in sorted((here & set(files)) - set(front))
              if (root / name).read_bytes() != files[name]]
    return found + [f"{name} is what the origin has, so {AHEAD} may not name it"
                    for name in sorted(here & set(files) & set(front)) if (root / name).read_bytes() == files[name]]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("checkout", type=Path, nargs="?")
    parser.add_argument("--commit", default=COMMIT, help="a full commit id")
    parser.add_argument("--commits", action="store_true", help="say which commits of the origin this needs")
    parser.add_argument("--check", action="store_true", help="write nothing, and compare")
    parser.add_argument("--ahead", nargs="+", metavar="WORD", help="a number, a login and files: note a pull request in them")
    args = parser.parse_args()
    if args.ahead:
        number, login, *changed = args.ahead
        go_ahead(HERE, int(number), login, changed)
        return 0
    if args.commits:
        print(*sorted({args.commit, *LATER.values()}))
        return 0
    if args.checkout is None:
        parser.error("the checkout of Open Rattle is missing")
    names = crates()
    files = {name: ours(name, data, commit_of(name.split("/")[0], args.commit)) for name, data in origin(args.checkout, args.commit, names).items()}
    if args.check:
        found = differences(files, names)
        print("\n".join(found) or f"{len(files)} files of {len(names)} libraries are those of the origin, but for the "
              f"notes, the edits of {len(EDITS)} file(s) and the {len(ahead())} that are ahead")
        return 1 if found else 0
    front = ahead()
    for name, data in files.items():
        if name in front:
            print(f"{name} is ahead, by {front[name]}: compare it by hand")
            continue
        path = HERE / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"{len(files)} files of {len(names)} libraries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
