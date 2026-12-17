# Scripts

Repository utility scripts. They are not the kernel's verification path unless stated.

| Script | What it does |
|---|---|
| `writing_checks.py` | The mechanical writing gate for EC essays and threads. See `writers/sanity-checks.md`. Exit 0 = no automatic failure; review flags still need the critic and human editor. |
| `ec_verify.py` | Runs the Lean EC structural checker on a payload, hashes the payload and the Lean result, and writes `lean_result.json`. |
| `prepare_writer.py` | Copies exactly the four writer inputs (approved brief, source packet, writer guide, sanity-checks gate) into `writer-input/` after checking the brief and Lean result. |

Commands are run from the repository root. The Python EC package (`ec_kernel/`) deliberately
contains no network or subprocess imports; process execution lives in these scripts.
