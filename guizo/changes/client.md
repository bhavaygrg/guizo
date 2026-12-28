### Added

- A client for HTTP/1.1, `client`, taken from Open Rattle and written by its contributors. It speaks over a plain TCP connection and has no TLS: an `https://` address is refused, and nothing is sent. It has a time limit, and limits on the size of an answer. It is tested, not proved ([page](https://github.com/cfigueiroa/guizo/blob/main/guizo/stack/README.md), [issue 350](https://github.com/cfigueiroa/guizo/issues/350)).
