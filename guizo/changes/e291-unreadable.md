### Fixed

- AnTT refuses a library that is mounted over a name in a module whose body does not parse. The mounted library stood for a block of that name, so an allowed axiom could read otherwise (a part of fault E291). By Rishi Jindal.
