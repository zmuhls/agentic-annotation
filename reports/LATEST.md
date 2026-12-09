# Daily maintenance — 2026-12-09

**Health: the watcher is up, and it is still holding on the dead Hypothesis token (since 11-03, now 36 days).** The launchd job is loaded (exit 0). `poll.py` exits 0 and holds at the 10-16 cursor, so nothing has been classified or billed. Tests, ruff (check and format) and py_compile are clean.

**Logs:** one more network blip on 12-08 (about five minutes), logged once and recovered. No tracebacks, no sonnet fallbacks.

**Changed: type hints on `scripts/bootstrap_ia.py`.** Every function now has typed parameters and a return. `tests/test_type_hints.py` lists it, so a missing hint fails the test. The hints resolve on the 3.9 floor (checked with the system `python3`). Annotations only, and behavior is the same: the bootstrap still ends at the token check.

**Dependencies:** none added.

**Next candidates:**
- **ACTION (human):** make a new token at hypothes.is/account/developer and put it in `config.json` as `api_token`. The next poll resumes from the held 10-16 cursor.
- **ACTION (human):** confirm the CLI login with `python3 scripts/doctor.py --live` (one billed call).
- **ACTION (human):** git's credential helper still names a `gh` path that does not exist, so a plain `git push` fails. `~/.local/bin/gh auth setup-git` fixes it.
- PRO-GRADE: type hints on the remaining scripts, one a run (`bootstrap_routing.py`, `bootstrap.py`, then `install_agent.py`, `doctor.py`, `poll.py`).
- PRO-GRADE: a type checker (mypy, dev-only, in CI). Needs the owner's say: these runs do not install tools unasked.
- ROBUSTNESS: an opt-in `on_hold_cmd` in `config.json`, run once when a credential hold passes a day. Needs the owner's say, because it runs a command from config.
- ROBUSTNESS: once the token is back, rewind the cursor for one live `--dry-run` classification on an action-tagged annotation.
- PRO-GRADE: one configurable home for `data/` and `config.json`, then a `[project]` table with console entry points.
