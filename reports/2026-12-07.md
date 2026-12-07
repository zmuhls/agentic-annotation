# Daily maintenance — 2026-12-07

**Health: the watcher is up, and it is still holding on the dead Hypothesis token (since 11-03, now 34 days).** The launchd job is loaded (exit 0). `poll.py` exits 0, and the heartbeat is fresh: `status: token`, with `held_since` intact. All 376 tests pass, ruff (check and format) and py_compile are clean, and the last CI run on `main` is green. `doctor.py --offline` fails only the heartbeat, which is what it should do during a hold. `cursor.json` is still at the 10-16 cursor. Nothing has been classified or billed.

**Logs:** no new lines since the last report. No outages, no tracebacks, no sonnet fallbacks.

**Changed: type hints on `scripts/appconfig.py`, with a test that keeps them.** Type hints are on the standing list and sat on this agenda until 10-08, then dropped off unwritten; no script had any. `appconfig.py` is the smallest module and every other script imports it, so it goes first. All seven functions are hinted for the Python 3.9 floor. A new test resolves the hints with `typing.get_type_hints` and fails when a function there lacks one. No type checker runs, so the hints are checked for presence and for resolving, not for correctness. The change is annotations only: a dry run and a real poll afterwards both ended in the same token hold as before.

**Dependencies:** none added.

**Next candidates:**
- **ACTION (human):** make a new token at hypothes.is/account/developer and put it in `config.json` as `api_token`. The next poll resumes from the held 10-16 cursor.
- **ACTION (human):** confirm the CLI login with `python3 scripts/doctor.py --live` (one billed call).
- **ACTION (human):** git's credential helper still names a `gh` path that does not exist, so a plain `git push` fails; today's push went through a one-off helper. `~/.local/bin/gh auth setup-git` fixes it.
- PRO-GRADE: type hints on the other scripts, one module a run (`fetch_annotations.py`, `build_ia.py`, `bootstrap_ia.py`, then `poll.py`), each added to the test.
- PRO-GRADE: a type checker (mypy, dev-only, beside ruff in CI) to check the hints for correctness. It needs the owner's say: none is installed here, and these runs do not install tools unasked.
- ROBUSTNESS: an opt-in `on_hold_cmd` in `config.json`, run once when a credential hold passes a day. This hold has now gone 34 days unseen. It needs the owner's say, because it runs a command from config.
- ROBUSTNESS: once the token is back, rewind the cursor for one live `--dry-run` classification on an action-tagged annotation.
- PRO-GRADE: one configurable home for `data/` and `config.json` in `appconfig.py`, then a `[project]` table with `requires-python` and console entry points. Wait for a run where the watcher can be checked end to end.
