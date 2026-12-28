### Fixed

- A block of `Global` that shrinks to no bytes is given back to the allocator. With some allocators it was lost. By Rishi Jindal.
