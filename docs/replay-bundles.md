# Verify an experiment bundle

Run `python python/verify_bundle.py DIRECTORY` against a quiescent, privately owned copy of the evidence directory. Run `python -m unittest discover -s python -v` to test the checker. It requires Python 3.10 or later and uses only the standard library.

Put a UTF-8 `manifest.json` at the directory root. Set `schema` to `szl.replay.bundle/v1`. For each payload file supply its relative `path`, nonnegative integer `bytes` and lowercase hexadecimal SHA-256 `sha256` under the `files` array. The manifest excludes itself. Path components start with an ASCII letter or digit and allow letters, digits, dots, underscores and hyphens. Windows device names, trailing dots and case ambiguities are rejected. Empty directories carry no evidence.

The command prints a JSON object. Exit 0 means all listed files matched and the directory contained exactly those payload files. Exit 1 indicates an unexpected, missing, unsupported or changed member. Exit 2 indicates an invalid manifest or inaccessible input. The report counts every listed member that completed hashing, including a member with a mismatch.

Obtain the manifest or its digest from a trusted, immutable source before relying on it. The checker establishes byte agreement with the supplied manifest. Authorship, truth of a scientific result and the validity of a proof need separate evidence. For a live or concurrently writable directory, first make a private static snapshot.
