# Daily maintenance — 2026-12-06

**Health: the watcher is up, and it is still holding on the dead Hypothesis token (since 11-03, now 33 days).** The launchd job is loaded (exit 0). `poll.py` exits 0, and the heartbeat is fresh: `status: token`, with `held_since` intact. All 375 tests pass, ruff (check and format) and py_compile are clean, and the last CI run on `main` is green. `doctor.py --offline` fails only the heartbeat, which is what it should do during a hold. `cursor.json` is still at the 10-16 cursor. Nothing has been classified or billed.

**Logs:** one longer outage since the last report (12-05 20:47 to 12-06 01:56, a DNS failure, most likely the machine offline or asleep). It logged one `unreachable` line and one `reachable again` line, as designed. There were no tracebacks and no sonnet fallbacks.

**Changed: nothing in code.** Every open candidate is still either blocked on the token or needs the owner's decision, so this run writes only the report.

**Dependencies:** none added.

**Next candidates:**
- **ACTION (human):** make a new token at hypothes.is/account/developer and put it in `config.json` as `api_token`. The next poll resumes from the held 10-16 cursor.
- **ACTION (human):** confirm the CLI login with `python3 scripts/doctor.py --live` (one billed call).
- **ACTION (human):** pushes still need the owner's `gh` account. Running `gh auth switch` plus `~/.local/bin/gh auth setup-git` fixes both the account and the stale credential-helper path.
- ROBUSTNESS: an opt-in `on_hold_cmd` in `config.json`, run once when a credential hold passes a day. This hold has now gone 33 days unseen. It needs the owner's say, because it runs a command from config.
- ROBUSTNESS: once the token is back, rewind the cursor for one live `--dry-run` classification on an action-tagged annotation.
- PRO-GRADE: one configurable home for `data/` and `config.json` in `appconfig.py`, then a `[project]` table with `requires-python` and console entry points. Wait for a run where the watcher can be checked end to end.
