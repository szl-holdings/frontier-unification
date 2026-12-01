# A finite Rust-to-Lean check of cubic image multiplicities

An octant sum visits each nonnegative grid index once. A positive coordinate admits two signs and zero admits one. The number of vectors represented by an index is the product of the three coordinate counts. The electrostatic sum excludes the zero vector before applying its weight.

Run `python python/check_octants.py` with Cargo and the project's pinned Lean available. The Rust unit target calls the same private weighting function used in the Ewald shell sum on all eight Boolean input triples and exports the observed outputs. The Python program requires one output per distinct input, generates a Lean definition containing those observations, and asks the Lean kernel to check equality to the product rule for every triple. The accepted truth table is 1, 2, 2, 4, 2, 4, 4, 8 in lexicographic Boolean order.

The checker then changes the weight for three nonzero axes from eight to seven and requires Lean to reject the theorem. The proof of the positive table uses no axioms. The all-zero triple exercises the weighting function's input domain even though the upstream shell loop omits the origin.

The evidence links the compiled Rust behavior to a finite mathematical specification on this target. A separate [Charon and Aeneas source-level proof](aeneas-octants.md) checks the translated signed 32-bit helper. Floating-point rounding, exponential and error-function approximations, and the full lattice sum remain separate obligations.
