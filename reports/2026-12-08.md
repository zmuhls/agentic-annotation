# Daily maintenance — 2026-12-08

**Health: the watcher is up, and it is still holding on the dead Hypothesis token (since 11-03, now 35 days).** The launchd job is loaded (exit 0). `poll.py` exits 0, and the heartbeat is fresh: `status: token`, with `held_since` intact. Tests, ruff (check and format) and py_compile are clean, and the last CI run before today's push was green. `doctor.py --offline` fails only the heartbeat, as it should during a hold. `cursor.json` is still at the 10-16 cursor. Nothing has been classified or billed.

**Logs:** one five-minute network blip on 12-07, logged once and recovered. No tracebacks, no sonnet fallbacks.

**Changed: type hints on `scripts/build_ia.py` and `scripts/fetch_annotations.py`.** Both went together because the fetch script has only one function. The hint check moved to `tests/test_type_hints.py`, which lists the hinted scripts, so adding the next one is one line. No type checker runs, so hints are checked for presence and resolving, not correctness. Annotations only: a dry run and a real poll afterwards ended in the same token hold.

**Dependencies:** none added.

**Next candidates:**
- **ACTION (human):** make a new token at hypothes.is/account/developer and put it in `config.json` as `api_token`. The next poll resumes from the held 10-16 cursor.
- **ACTION (human):** confirm the CLI login with `python3 scripts/doctor.py --live` (one billed call).
- **ACTION (human):** git's credential helper still names a `gh` path that does not exist, so a plain `git push` fails. `~/.local/bin/gh auth setup-git` fixes it.
- PRO-GRADE: type hints on the other scripts, one module a run (`bootstrap_ia.py`, then `poll.py`, then the rest).
- PRO-GRADE: a type checker (mypy, dev-only, in CI) to check the hints. Needs the owner's say: these runs do not install tools unasked.
- ROBUSTNESS: an opt-in `on_hold_cmd` in `config.json`, run once when a credential hold passes a day. Needs the owner's say, because it runs a command from config.
- ROBUSTNESS: once the token is back, rewind the cursor for one live `--dry-run` classification on an action-tagged annotation.
- PRO-GRADE: one configurable home for `data/` and `config.json`, then a `[project]` table with console entry points. Wait for a run where the watcher can be checked end to end.
