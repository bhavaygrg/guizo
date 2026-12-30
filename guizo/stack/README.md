# Libraries for programs

These libraries are tested, not proved. They read and write common formats, one of pictures among them, read and write HTTP, serve it and ask for it, encrypt, speak TLS 1.3, talk to PostgreSQL and Redis, show an editor what is wrong in a source and where a name comes from, keep a small database and ask it with typed queries, make web pages, put Unicode text in one form, match regular expressions, and tell when a file changes and what a terminal shows. All but `normalization`, `regex-lite`, `terminal` and `watch` come from [Open Rattle](https://github.com/openrattleorg/rattle), another fork of Rattle, and its contributors wrote them.

They are ordinary Rust, in the part of the language that the compiler of Guizo takes, and use only the standard library. A program that uses one is built and not proved: nothing here has a contract, and `guizo prove` takes one crate. Where a comment in a source says that something is proved, it speaks of the origin, and nobody checked that here. For JSON with a proof, see [coilson](../programs/coilson/README.md).

They are EXPERIMENTAL. No person of this project has audited them, and `http`, `http2`, `server`, `client`, `files`, `ws`, `tls`, `x509`, `https`, `http3`, `postgres` and `redis` read what strangers send.

**`crypto`, `tls` and `x509` are not for a secret that matters.** Nobody outside has reviewed them, here or in the origin. [What that means](#cryptography) is below: read it before you use them, or one of `https`, `http3`, `client`, `redis`, `postgres`, `orm` and `uuid`, which use them.

## What is here

Each crate is built from one source with two compilers, the published one of this project and `rustc`, and its tests run with both. An entry that says "no hosted run yet" has no result of [the workflow](../../.github/workflows/stack.yml), and says where it ran.

<!-- A list, because a table of these cells is wider than the page. Each item starts with: Library. -->

- **[`json`](json/src/lib.rs)**<br>**What it does:** JSON values, read and written. JSON Pointer, JSON Patch, and a part of JSON Schema<br>**Tests that pass with Guizo:** 111 · **With `rustc`:** 111<br>**Who wrote it:** noler-projects, PrivacyOnion, AlxcBTW, ABOY-lm, Simon.Driescher, Cassian433
- **[`csv`](csv/src/lib.rs)**<br>**What it does:** CSV, read in pieces of any size and written<br>**Tests that pass with Guizo:** 36 · **With `rustc`:** 36 · **Who wrote it:** PrivacyOnion
- **[`toml`](toml/src/lib.rs)**<br>**What it does:** A reader of TOML 1.0, for settings<br>**Tests that pass with Guizo:** 30 · **With `rustc`:** 30 · **Who wrote it:** PrivacyOnion
- **[`regex-lite`](regex-lite/src/lib.rs)**<br>**What it does:** Regular expressions with groups, with and without names, `(?:..)`, `\b`, shortest match, `(?i)`, counts, `^` and `$`, all matches, and replacing them with a text or a function. A search takes time in the length of the pattern times the length of the text, and all matches of a text may take that once for each match. `(?i)`, `\d`, `\w`, `\s` and `\b` are those of ASCII, and there is no `\p{..}`, no look-around and no `\1`. `Captures` can't be indexed: use `get` or `name`<br>**Tests that pass with Guizo:** 87 · **With `rustc`:** 87<br>**Who wrote it:** Andrew Gallant and the contributors of [regex](https://github.com/rust-lang/regex)
- **[`normalization`](normalization/src/lib.rs)**<br>**What it does:** The four normalization forms of Unicode 17.0.0 (NFC, NFD, NFKC and NFKD), and whether a text is in one. Its tests read [a file of the Unicode Consortium](normalization/data/NormalizationTest.txt), so they run from this folder<br>**Tests that pass with Guizo:** 11 · **With `rustc`:** 11<br>**Who wrote it:** contributors of [unicode-normalization](https://github.com/unicode-rs/unicode-normalization), among them kwantam and Manish Goregaokar
- **[`watch`](watch/src/lib.rs)**<br>**What it does:** Tells when the files of a folder change, with `inotify` of Linux: made, written and closed, moved in or out, deleted, and when events were lost. Folders, not trees.<br>**Tests that pass with Guizo:** 9 · **With `rustc`:** 9<br>**Who wrote it:** Caio Figueirôa
- **[`terminal`](terminal/src/lib.rs)**<br>**What it does:** What a terminal shows after a program wrote to it: rows, cursor, colours, the region that scrolls, the second screen, a limited history, a new size, and the screen as text with commands. It does not wrap lines again at a new size, and was not compared with xterm<br>**Tests that pass with Guizo:** 14 · **With `rustc`:** 14<br>**Who wrote it:** Jesse Luehrs ([vt100](https://github.com/doy/vt100-rust)), Joe Wilm, Christian Duerr and others ([vte](https://github.com/alacritty/vte))
- **[`datetime`](datetime/src/lib.rs)**<br>**What it does:** Dates, times, time zones and durations, and the date formats of the web<br>**Tests that pass with Guizo:** 28 · **With `rustc`:** 28<br>**Who wrote it:** PrivacyOnion, THEMAN, AlxcBTW, ABOY-lm, noler-projects
- **[`compress`](compress/src/lib.rs)**<br>**What it does:** DEFLATE, gzip and zlib, both ways, with a limit on the output<br>**Tests that pass with Guizo:** 57 · **With `rustc`:** 57<br>**Who wrote it:** Farouk Umar, PrivacyOnion, noler-projects, David Niessen, AlxcBTW
- **[`image`](image/src/lib.rs)**<br>**What it does:** Pictures in PNG, read and written, and made smaller in linear light. Turns the colours of an ICC profile into sRGB. A JPEG is refused as `Unsupported`<br>**Tests that pass with Guizo:** 31 · **With `rustc`:** 31<br>**Who wrote it:** David Niessen, Farouk Umar, Qsai Wolf, noler-projects
- **[`http`](http/src/lib.rs)**<br>**What it does:** HTTP/1.1: reads requests, writes responses, and finds the function for a path. It opens no socket<br>**Tests that pass with Guizo:** 66 · **With `rustc`:** 66<br>**Who wrote it:** AlxcBTW, noler-projects, Alec Fritsch, PrivacyOnion, David Niessen, ZeroTrustZein, ajvikram
- **[`http2`](http2/src/lib.rs)**<br>**What it does:** HTTP/2: header compression, frames, streams, and the server's side of a connection. It opens no socket<br>**Tests that pass with Guizo:** 36 · **With `rustc`:** 36<br>**Who wrote it:** noler-projects, virp-mta, AlxcBTW
- **[`server`](server/src/lib.rs)**<br>**What it does:** A web server for HTTP/1.1 and HTTP/2: limits on what a request may take, answers sent in pieces, a clean stop, and a mode for many connections on a few threads, which speaks HTTP/1.1 alone. `https` puts it behind TLS. **A function that panics ends the whole program**: see below<br>**Tests that pass with Guizo:** 137 · **With `rustc`:** 154<br>**Who wrote it:** noler-projects, AlxcBTW, Alec Fritsch, ABOY-lm, PrivacyOnion, Novatory, David Niessen, Simon.Driescher
- **[`client`](client/src/lib.rs)**<br>**What it does:** Asks an HTTP/1.1 server for something and reads the answer, with a time limit and limits on its size. `https://` with TLS 1.3, for the roots that you give it. The client of WebSocket, a pool of connections, and a jar of cookies: [see below](#a-client-for-the-web)<br>**Tests that pass with Guizo:** 172 · **With `rustc`:** 173, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** noler-projects, AlxcBTW, Farouk Umar, PrivacyOnion, Alec Fritsch, Schnuffel356, Simon.Driescher, ajvikram
- **[`files`](files/src/lib.rs)**<br>**What it does:** Serves a folder: the kind of each file, `ETag`, requests that ask for a file only if it changed, and parts of a file. A path or a link never leads out of the folder. `server` sends its answers<br>**Tests that pass with Guizo:** 50 · **With `rustc`:** 50<br>**Who wrote it:** noler-projects, AlxcBTW, ABOY-lm, Alec Fritsch, PrivacyOnion, David Niessen
- **[`ws`](ws/src/lib.rs)**<br>**What it does:** WebSocket (RFC 6455): the opening, frames, messages and compression, for both sides of a connection. It opens no socket<br>**Tests that pass with Guizo:** 156 · **With `rustc`:** 156<br>**Who wrote it:** PrivacyOnion, Farouk Umar, AlxcBTW, noler-projects, Alec Fritsch
- **[`db`](db/src/lib.rs)**<br>**What it does:** A small SQL database in one file<br>**Tests that pass with Guizo:** 82 · **With `rustc`:** 82<br>**Who wrote it:** ABOY-lm, tony-aikit, PrivacyOnion, noler-projects
- **[`no-panic`](no-panic/src/lib.rs)**<br>**What it does:** Finds the places in a source file that can panic<br>**Tests that pass with Guizo:** 15 · **With `rustc`:** 15 · **Who wrote it:** AlxcBTW
- **[`orm`](orm/src/lib.rs)**<br>**What it does:** Describes a table of `db` or of PostgreSQL as a struct, and reads and writes its rows with typed queries. A column of another table or a value of another type does not compile. No value enters the text of the SQL<br>**Tests that pass with Guizo:** 38 · **With `rustc`:** 41, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** Csaba Apagyi
- **[`ui`](ui/src/lib.rs)**<br>**What it does:** Web pages as a tree of elements: HTML, the difference between two trees, styles<br>**Tests that pass with Guizo:** 85 · **With `rustc`:** 96<br>**Who wrote it:** noler-projects, PrivacyOnion, THEMAN, AlxcBTW, David Niessen, virp-mta, ABOY-lm, Novatory, ethaenall
- **[`ui-primitives`](ui-primitives/src/lib.rs)**<br>**What it does:** The parts of a page, such as menus, dialogs and tables, with the keyboard and for screen readers<br>**Tests that pass with Guizo:** 141 · **With `rustc`:** 141<br>**Who wrote it:** noler-projects, THEMAN, ABOY-lm, Fabian, David Niessen
- **[`ui-charts`](ui-charts/src/lib.rs)**<br>**What it does:** Line, bar and pie charts as SVG, with a table for screen readers<br>**Tests that pass with Guizo:** 14 · **With `rustc`:** 14 · **Who wrote it:** noler-projects
- **[`docs`](docs/src/lib.rs)**<br>**What it does:** Writes a page for each module of a crate from its doc comments, as rustdoc does<br>**Tests that pass with Guizo:** 9 · **With `rustc`:** 9 · **Who wrote it:** noler-projects, Alec Fritsch
- **[`bindgen`](bindgen/src/lib.rs)**<br>**What it does:** Reads a C header and writes the declarations for a program that calls it<br>**Tests that pass with Guizo:** 17 · **With `rustc`:** 18 · **Who wrote it:** noler-projects, Simon Driescher
- **[`redis`](redis/src/lib.rs)**<br>**What it does:** A client of Redis: commands, pipelines, subscriptions, and the replies of RESP2 and RESP3. Over TLS 1.3, over a socket of the machine, or over plain TCP, where a password crosses the network readable. No test here spoke to a real Redis<br>**Tests that pass with Guizo:** 113 · **With `rustc`:** 113, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** Farouk Umar, noler-projects, PrivacyOnion, Qsai Wolf, Ivan Magda, ABOY-lm
- **[`postgres`](postgres/src/lib.rs)**<br>**What it does:** A client of PostgreSQL: statements with parameters, transactions, COPY, notifications, a pool, and migrations. It signs in with SCRAM-SHA-256, over TLS 1.3 or over plain TCP: [see below](#a-client-for-postgresql)<br>**Tests that pass with Guizo:** 227 · **With `rustc`:** 227, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** AlxcBTW, noler-projects, PrivacyOnion, Farouk Umar, Alec Fritsch, sizzlins, ABOY-lm
- **[`middleware`](middleware/src/lib.rs)**<br>**What it does:** Layers around the functions of `server`: CORS, gzip, a limit of requests for each client, and protection against requests forged by another site<br>**Tests that pass with Guizo:** 60 · **With `rustc`:** 61 · **Who wrote it:** noler-projects, AlxcBTW, ABOY-lm
- **[`lsp`](lsp/src/lib.rs)**<br>**What it does:** A language server for programs, and an extension for VS Code: [see below](#a-language-server-for-programs)<br>**Tests that pass with Guizo:** 35 · **With `rustc`:** 35, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** noler-projects, ggerasimenkov, Qsai Wolf
- **[`crypto`](crypto/src/lib.rs)**<br>**What it does:** SHA-2, HMAC, HKDF, PBKDF2, ChaCha20-Poly1305, AES-GCM, X25519, ECDSA and ECDH with P-256, RSA signatures, checks of P-384 signatures, random bytes of the system, and SHA-1 for one-time codes. **Read [this](#cryptography) first**<br>**Tests that pass with Guizo:** 142 · **With `rustc`:** 142, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** Simon GAY, AlxcBTW, noler-projects, Alec Fritsch
- **[`tls`](tls/src/lib.rs)**<br>**What it does:** TLS 1.3 and nothing older, for both sides of a connection, and the handshake of QUIC. `TlsStream` puts the side of the client over a socket. **Read [this](#cryptography) first**<br>**Tests that pass with Guizo:** 407 · **With `rustc`:** 408, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** noler-projects, Farouk Umar, AlxcBTW, Alec Fritsch, ABOY-lm
- **[`x509`](x509/src/lib.rs)**<br>**What it does:** Reads certificates, and says if a chain leads to a root that you trust, for the name that you asked for. It does not ask if a certificate was revoked. **Read [this](#cryptography) first**<br>**Tests that pass with Guizo:** 137 · **With `rustc`:** 137, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** Farouk Umar, AlxcBTW, noler-projects, ABOY-lm
- **[`https`](https/src/lib.rs)**<br>**What it does:** Puts `server` behind TLS 1.3, for HTTP/1.1, HTTP/2 and WebSocket, and serves HTTP/3 over UDP. One certificate, with a P-256 key. **A function that panics ends the whole program**, and **read [this](#cryptography) first**<br>**Tests that pass with Guizo:** 40 · **With `rustc`:** 40, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** noler-projects, AlxcBTW, Farouk Umar, Simon.Driescher, Jay the Eternal
- **[`http3`](http3/src/lib.rs)**<br>**What it does:** QUIC and HTTP/3 for the side of a server: packets, lost ones sent again, streams, limits, and compressed headers. It opens no socket: `https` does. **Read [this](#cryptography) first**<br>**Tests that pass with Guizo:** 300 · **With `rustc`:** 300, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** noler-projects, PrivacyOnion, Farouk Umar, ABOY-lm
- **[`uuid`](uuid/src/lib.rs)**<br>**What it does:** Makes and reads UUIDs of the versions 4, 5 and 7 (RFC 9562)<br>**Tests that pass with Guizo:** 29 · **With `rustc`:** 29, on 2026-12-29, on a machine of the project, with Guizo v0.1.0-alpha.7 and `rustc` 1.100.1 (MEASURED). No hosted run yet<br>**Who wrote it:** ABOY-lm, PrivacyOnion

The others are the results of [run 52365515965](https://github.com/guizo-lang/guizo/actions/runs/52365515965) on 2026-12-28, with Guizo v0.1.0-alpha.7 and `rustc` 1.99.0-nightly of 2026-08-14 (MEASURED). No test failed with either. The names are those of the commits that touched the `src` folder of each library, as the history of the origin has them, without its bots.

The 11 tests of `ui` that only `rustc` runs carry a condition of the origin, `#[cfg(panic = "unwind")]`, which leaves them out of a build with Rattle. Seven start another program, which the library of Guizo could not do before `v0.1.0-alpha.6`. Three make a link to a folder, and one tests a helper of the others. Of `client`, `tls` and `orm`, 1, 1 and 3 have the same condition, which this project added: four catch a panic, and one starts the test program again with words that only that of `rustc` knows. Of the 17 of `server`, one has that condition in the origin and 16 got it here: 13 need a panic to be caught, and 3 start the test program again. No other test ends in another way, or exists in one build only.

## A panic ends the server

With `rustc`, a function of `server` or `https` that panics costs one request: the client gets a 500, and the server goes on. In a program built with Guizo [nothing can catch a panic](missing/catch_unwind.rs), so one request that makes a function panic ends the program for everybody. Write each function to return an error, and give it to `server::fallible`, which answers 500 and keeps the server up. An index out of bounds, an `unwrap` and an overflow panic too. [`no-panic`](no-panic/src/lib.rs) finds such places in a source file. Have something start the program again if it ends.

## Cryptography

`crypto`, `tls` and `x509` are EXPERIMENTAL, and so is all that uses them. What stands behind them is tests, and no more:

- **No review.** No cryptographer has looked at them for the origin or for this project. Published designs were followed, and nothing in them is a new design.
- **No proof here.** The origin has proofs of nine parts of `crypto`, SHA-256 and ChaCha20-Poly1305 among them. They were not taken, so nobody checked them here.
- **Time can tell.** The code avoids branches and addresses that depend on a secret. Nobody measured it, and the compiler promises nothing about it.
- **Keys stay in memory.** Nothing wipes a key after its use.
- **TLS 1.3 only.** A server that has nothing newer than TLS 1.2 is refused.
- **Revoked certificates pass.** Nobody asks if a certificate was revoked.

So don't put them where somebody gains by breaking them, and don't guard with them what you can't lose. To learn, to try, and to talk to your own machines they serve.

What was tested: the vectors of the standards, of NIST and of [Wycheproof](https://github.com/C2SP/wycheproof), and a part of [x509-limbo](https://github.com/C2SP/x509-limbo). 15 of the tests of `tls` and 14 of `client` speak with a live OpenSSL 3, and with Guizo they do so for the first time here: in the origin only `rustc` builds them. Those of `https` ask it with `openssl` and with `curl`. HTTP/3 was asked by a client of the tests alone, and by no browser. Five mistakes were put in, one at a time, and a test failed for each: a tag compared but for its last byte, a tag of AES-GCM not compared, a `Finished` not checked, a name taken with an empty label, and a certificate taken after its last day.

## A client for the web

[This example](examples/get_page.rs) asks for a page and prints it:

```sh
guizo/stack/build.sh guizo/stack/examples/get_page.rs get_page client tls
./get_page https://example.com/
```

It takes the roots of the system from `/etc/ssl/certs/ca-certificates.crt`, or those of the file that you name after the address. A server whose certificate leads to none of them, or is for another name, gets no request. A test asks a server that it starts, with the right root, with another root, and by another name. On 2026-12-29 the example also got the pages of example.com and of guizo-lang.org (MEASURED).

Without `Options::tls`, an address with `https://` is refused, and nothing is sent. What goes to `http://` anybody on the way can read and change. A redirect is not followed: the caller gets the answer and decides.

`send` holds the whole answer, with one time limit for all of it and a limit for the size of the head and of the body. `open` is for an answer of any length: its time limit covers the exchange up to the head, then each read waits at most that long, and a body sent in chunks, or until the server closes, has no limit of size.

Its tests start a `server`, so a program built with `client` is built with `server` too.

## A client for PostgreSQL

With `Config::tls` the certificate of the server is always checked, against the roots that you give and the name of the host, before a password is sent. A server that has no TLS is then an error, and never a plain connection. Without it the connection is plain: keep that to one machine or to a private network.

The tests of `postgres` play the server themselves. On 2026-12-29 a program built with Guizo also spoke with PostgreSQL 18.7 over TLS 1.3, with the password bound to the certificate, and was refused with another root, by another name and with a wrong password (MEASURED). The suite of `orm` passed against that server too, without TLS. It asks a real one only when `ORM_POSTGRES` names it, and the hosted runs have none.

## A language server for programs

An editor starts the program `lsp` and speaks the Language Server Protocol with it. It shows errors as you type, goes to a definition, shows a declaration with its contract and its comment, finds references, completes names, lists what a file declares, and renames. Only the errors come from the compiler. All else goes by names and scopes, and never by types, so it can offer more than one answer, and it refuses a rename that is not sure.

Build it, and leave it where it can stay:

```sh
guizo/stack/build.sh guizo/stack/lsp/src/main.rs ~/.guizo/bin/guizo-lsp lsp
```

The words after `--` are the command that finds errors. With `guizo check .` these are the errors of the compiler and of the proofs. Open the folder of the crate, the one that has `src`, because `guizo check` takes the name of the crate from it.

For Neovim 0.11, in `init.lua`:

```lua
vim.filetype.add({ extension = { rt = "rattle" } })
vim.lsp.config("guizo", { cmd = { vim.fn.expand("~/.guizo/bin/guizo-lsp"), "--", "guizo", "check", "." }, filetypes = { "rattle" }, root_markers = { "src" } })
vim.lsp.enable("guizo")
```

For VS Code, start it with `code --extensionDevelopmentPath=$PWD/guizo/stack/lsp/editor FOLDER`, where `$PWD` is this repository, and put these in your own settings, with the whole path of the program. Those of a workspace can't change them, so a folder that you open never chooses what runs:

```json
"rattle-lsp.path": "/path/to/guizo-lsp",
"rattle-lsp.check": ["guizo", "check", "."]
```

The command runs when typing pauses, in a copy of the folder that has the unsaved text. The copy is made of links, so a command that writes to a file of it writes to yours. `guizo check` writes to none. The first check of a crate proves all of it, and the next ones what changed.

What was changed here: a shell opens the file for what the command prints, because the library of v0.1.0-alpha.7 can't give a `File` to a `Command`. The copy has the name of your folder, and a path that comes again, so that `guizo check` finds what it kept. And a check that is stopped takes with it all that it started.

## Using them

You need [the toolchain](../toolchain/README.md) and a checkout of this repository. [`build.sh`](build.sh) builds a program with the libraries that you name, and checks no proof:

```sh
guizo/stack/build.sh guizo/stack/examples/csv_to_json.rs csv_to_json csv json
printf 'name,city\nAna,Recife\n' | ./csv_to_json
```

This prints `{"name":"Ana","city":"Recife"}`. [The example](examples/csv_to_json.rs) is 65 lines. A test builds it with both compilers and compares what they say, for good input and for bad.

[The other example](examples/serve_folder.rs) serves a folder, and has a WebSocket at `/echo` that sends back what it hears:

```sh
guizo/stack/build.sh guizo/stack/examples/serve_folder.rs serve_folder files http https server ws
./serve_folder guizo/docs
```

With a certificate it speaks TLS 1.3. This makes one for `localhost`, and `curl` trusts it for this one request:

```sh
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 2 -subj /CN=localhost \
  -addext subjectAltName=DNS:localhost -keyout key.pem -out chain.pem
./serve_folder guizo/docs 127.0.0.1:8443 chain.pem key.pem &
curl --cacert chain.pem https://localhost:8443/FEATURES.md
```

Its files are at the address that it prints. A test asks it for files over HTTP/1.1 and HTTP/2, for a part of one, for one outside of the folder, and for an echo. Over TLS, `curl` and [`get_page`](examples/get_page.rs) ask it, with the right root and with another one.

The first lines of `src/lib.rs` of each library say what it promises and where it stops. The origin has a longer page for each: they are in [its folder `stack`](https://github.com/openrattleorg/rattle/tree/a0582d826dd6f805ca2345c12ac156852eceab3c/stack), at the commit that was taken.

## What was taken and what was not

Open Rattle had 65 crates there when the first of these were taken. 32 of them do cryptography or use a crate that does, and waited for a decision of this project. It came on 2026-12-29: they may come in, as experiments, with [what that means](#cryptography) said. `crypto`, `tls`, `x509`, `uuid`, `postgres`, `https` and `http3` are here, and `client`, `redis` and `orm` have the parts that had been left out. The rest of the 32 is still to come. The other 33 were built and tested in [run 51824366384](https://github.com/guizo-lang/guizo/actions/runs/51824366384), with Guizo v0.1.0-alpha.3. A crate comes in only if it builds, all of its tests pass, and the same holds for what it uses. `orm` is newer than those. `image` came later than those too, and without its part for JPEG: see the table.

Outside of `crypto` no crate has a cipher or random numbers of its own, and one has a cryptographic hash. `ws` has a SHA-1, in [`src/sha1.rs`](ws/src/sha1.rs), because RFC 6455 makes the first answer of a server with it. That answer shows that the server read the request, and protects nothing. SHA-1 is broken, so the module is private to the crate, and nothing outside it can call it. The random numbers that a client of `ws` needs come from its caller: `client` gives them. `compress` has the checksums of its formats, CRC-32 and Adler-32, and `db` and `ui` have FNV-1a. In `db` it finds a damaged file, and not one that somebody changed on purpose. In `ui` it makes names. Some tests make their input with a generator that starts from a fixed number.

The crates that waited for `std::process::Command`, or for the type of a function as `Any`, were tried again on 2026-12-26 in [run 52036479874](https://github.com/guizo-lang/guizo/actions/runs/52036479874), with Guizo v0.1.0-alpha.6 (MEASURED). `rustc` passes all the tests of each. The numbers of `ui-state`, `jobs` and of those that use them are from there.

| Crate | Why it is not here |
|---|---|
| JPEG, in `image` | All of its tests pass. It says that it follows the code of libjpeg step by step, and names no licence of libjpeg. A person has to look at that first. |
| `ui-state` | 226 of its tests pass and 1 fails. The name of a function has one id as `Any` in each function that uses it, and [another in the next](missing/function_type_id.rs). So this library takes a component that was drawn from one place, and then from another, for a new one, and draws all of it again. |
| `ui-web`, `ui-terminal` | All of their tests pass, 71 and 59. They use `ui-state`. |
| `ui-desktop` | 1 of its 60 tests fails, because [nothing can catch a panic](missing/catch_unwind.rs). It uses `ui-state` too. |
| `jobs` | 2 of its 21 tests fail. One has a job that panics, and nothing can catch that. The other starts itself again with the words that the test program of `rustc` knows. |
| `log`, `metrics` | 2 of the tests of each fail, because nothing can catch a panic. They use `server`. |
| `gpu` | It waited for `extern "system"`, which the compiler to download has since v0.1.0-alpha.7, by zimkk. Nobody has tried it again yet. |
| `foreign` | It is empty on Linux. |
| `cbindgen`, `deploy`, `gpu-core` | They pass. They are for exporting to C, for cloud hosts and for `gpu`, and nothing here needs them yet. |

[`runtime`](runtime/README.md), for asynchronous programs, came in by itself, with a page of its own, and `server` uses it. One of its tests fails here, because nothing can catch a panic, and that page says what follows from it.

## What the compiler lacks

Each program in [`missing/`](missing) is the smallest one that shows something that `rustc` takes and Guizo doesn't. A test asks for the same answer each time, so the day that the compiler to download learns one, the test says so.

<!-- A list, because a table of these cells is wider than a phone. Each item starts with: Program. -->

- **[function_type_id.rs](missing/function_type_id.rs)**<br>**What Guizo says:** It builds, and two functions that name the same function get two ids<br>**What Open Rattle did:** [Commit e675a650](https://github.com/openrattleorg/rattle/commit/e675a6501864145c9c67866738bf25a109310b82) made these types `Any`, and says that two bodies do not share one yet
- **[catch_unwind.rs](missing/catch_unwind.rs)**<br>**What Guizo says:** It builds, and the panic ends the program<br>**What Open Rattle did:** Nothing: a panic ends the program there too

## Following the origin

<!-- A list, because a table of these cells is wider than the page. -->

- **Origin**<br>[openrattleorg/rattle](https://github.com/openrattleorg/rattle), folder `stack`
- **Commit**<br>`a0582d826dd6f805ca2345c12ac156852eceab3c`, and a later one for the libraries that `LATER` names in [`take.py`](take.py)
- **Licence**<br>Apache-2.0, with the origin's [LICENSE](LICENSE). Copyright 2026 Open Rattle contributors. `watch` was written here, and its licence is that of this project. `normalization` is from another origin, under MIT or Apache-2.0, and its data under the Unicode License v3: the three texts are in [its folder](normalization). `regex-lite` is from [rust-lang/regex](https://github.com/rust-lang/regex), version 0.1.9 at commit `0c07fae444adf0802d84455e689f1143d2dd7790`, under MIT or Apache-2.0: the two texts are in [its folder](regex-lite). Copyright (c) 2014 The Rust Project Developers. `terminal` is from vt100, under MIT, and vte, under Apache-2.0 or MIT, with widths from Open Rattle and screens of fleetmates, under MIT, in which `/home/` became `/work/`: the texts are in [its folder](terminal).
- **What was changed**<br>Each source starts with a note of where it came from. In `toml/src/tests.rs`, a comment stands after three example addresses, because a check of this project asks for it, and one stands in `server/src/tests/h2.rs` too. In `server`, 16 tests are left to `rustc`. Two tests of `https` take what OpenSSL 3.0 prints too, and one asks for a panic with `rustc` only. In `orm` three tests are left to `rustc`, and in `client`, `tls` and `middleware` one each. Two files of `client` and two of `x509` have such comments after addresses. The tests of `tls` and `client` that start `openssl` are built with Guizo too, and `crypto/src/lib.rs` says that nothing is proved here. Its proof of the text of the SQL was not taken: `orm/src/sql.rt` is here because a test compares it with the code. `image` came without its files for JPEG, and one of its tests asks that such a file is refused. `lsp` came with its folder `editor`, and with the changes that [its part of this page](#a-language-server-for-programs) names, two tests for them, and one `*` in a test.

[`take.py`](take.py) writes the files from a checkout of the origin, with their notes. With `--check` it compares every file, and the workflow [`stack`](../../.github/workflows/stack.yml) does that on each run. A pull request may change a library here before the origin does, or in another way. [`ahead.txt`](ahead.txt) names those files with the pull request, `take.py --ahead` writes that, and such a file is not compared. To take a newer commit, change `COMMIT` there, or the commit of one library in `LATER`, run it, and run the tests.
