# Reproduce a retrieval run

Use the Python dependencies and test environment in the repository CI workflow, from the repository root. Restore the original local HCCI micrographs under `data/raw/hcci` in manifest order and the original synthetic benchmark images and masks in their recorded locations. Make the configured DINOv2 weights available locally. Keep private inputs out of Git.

Run `python platform/scripts/verify_replay.py`. This runs the model consistency checks, synthetic quality benchmark tests and the platform lifecycle test. A missing input, skipped test or failed assertion produces a nonzero exit. The duration report measures tests including setup, not serving latency.

For the sampled embedding, record the model name, hardware and checkpoint hash alongside the test output. The existing numerical checks require cosine similarity of at least 0.99999 and maximum absolute error below 0.0001. Do not regenerate the frozen reference to resolve a mismatch.

The standard CI run can skip raw-data checks. A green CI run alone does not establish a full replay or real-world accuracy.
