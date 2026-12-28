### Added

- A library that tells when the files of a folder change, [`watch`](https://github.com/cfigueiroa/guizo/blob/main/guizo/stack/watch/src/lib.rs), with `inotify` of Linux. It has an event for lost events, and a reader of the records that does no IO and refuses a record that is cut short. It is tested, not proved ([issue 345](https://github.com/cfigueiroa/guizo/issues/345)).
