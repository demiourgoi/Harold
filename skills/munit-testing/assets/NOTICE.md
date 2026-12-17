# Third-party provenance for the `munit-testing` skill assets

Every file in this directory that comes from another project is listed below, with its upstream
source and its modification status. The full license text travels with the files
([`GPLv3.txt`](GPLv3.txt)), and each adapted file has a sidecar stating what was reused and what
changed.

## Upstream snapshot

| Field | Value |
| --- | --- |
| Project | MUnit — a unit testing framework for Maude |
| Repository | <https://github.com/ariesco/MUnit> |
| Author | Adrián Riesco |
| Version | 2.0 (October 2025) |
| Pinned commit | `5fa2fd8` (`5fa2fd8c40d8bb3aaad919362578286d1b04dc49`) |
| License | GNU General Public License, version 3 (GPLv3) — see [`GPLv3.txt`](GPLv3.txt) |
| Re-vendoring | a deliberate change: refresh the files below, update this table, and re-run harold-mcp's MUnit integration tests |

## Per-file status

| File in this directory | Upstream source | Status |
| --- | --- | --- |
| `mUnit.maude` | `mUnit.maude` at commit `5fa2fd8` | **verbatim** — byte-identical to upstream (SHA-256 `72482a9feaf342dafe380f871084f7900aa589a6de4703cfb1208af3f380fd53`); never hand-edit it |
| `munit-driver.maude` | derived from `io.maude` at commit `5fa2fd8` | **derivative** — GPLv3; modifications listed in [`LICENSE-munit-driver.maude`](LICENSE-munit-driver.maude) |
| `GPLv3.txt` | `LICENSE` at commit `5fa2fd8` | **verbatim** — the full GPLv3 text |
| `NOTICE.md` | this file | original demiourgoi content |

Not shipped from upstream, on purpose: `io.maude` (its interactive `MUnit>` loop, `FILE` and
`STD-STREAM` objects are exactly what the non-interactive recipe replaces) and the upstream
`examples/` (their lessons are paraphrased in the skill's `references/`, not copied).

## Why the driver is a separate work

`mUnit.maude` and `munit-driver.maude` are Maude source files: they are data read by the Maude
interpreter, not code linked into harold-mcp. They are distributed together with harold-mcp as
separate standalone works (mere aggregation), which is why harold-mcp's own license is unaffected
and the attribution lives here, next to the files, travelling with every copy — into the monorepo,
the harold-mcp wheel and sdist, and any user project the skill's script populates.

## License obligations in practice

- Keep this notice, `GPLv3.txt` and the `LICENSE-*` sidecars next to the Maude files when copying
  them elsewhere; `scripts/munit_setup.py` does it for you (it copies the whole directory).
- If you modify a shipped file, state what you changed: add a sidecar like
  `LICENSE-munit-driver.maude` does, and do not present the result as the upstream file.
