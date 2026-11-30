# Daily maintenance — 2026-11-30

**Health: the watcher is up and still holding on the dead Hypothesis token (since 11-03, now 27 days).** The launchd job is loaded (exit 0). `poll.py` exits 0, and the heartbeat is fresh: `status: token`, with `held_since` intact. All 375 tests pass, and ruff and py_compile are clean. `doctor.py --offline` fails only the heartbeat, as intended. The logs have no new lines since yesterday's dry run, because the token lapse is logged once. `cursor.json` holds at the 10-16 cursor, and nothing has been classified or billed. No code fault was found, so nothing was patched.

**Changed: the README walks through one poll in order.** The diagram under "How it works" showed where a poll's output goes and left out the token check, the spend checks, and the heartbeat. A new table under it gives each step of a poll, the `poll.py` functions that carry it out, and the heartbeat status a run that ends there records (`token`, `api-unreachable`, `budget`, `auth`, and so on). An adopter can now read a `doctor.py` failure back to the code that stamped it. `tests/test_readme.py` (4 tests) checks that every function the table names is in `poll.py`, and that the table's statuses are the ones the code stamps, none missing and none extra. I broke the table three ways to confirm each test catches its drift. No code on the poll path changed, so no dry run was needed.

**Dependencies:** none added.

**Next candidates:**
- **ACTION (human):** make a new token at hypothes.is/account/developer and put it in `config.json` as `api_token`. The next poll resumes from the held 10-16 cursor.
- **ACTION (human):** confirm the CLI login with `python3 scripts/doctor.py --live` (one billed call). Re-sign with `claude setup-token` or `claude` if it fails.
- **ACTION (human):** pushes from this checkout now fail two ways. The github.com credential helper still names a `/usr/local/bin/gh` that does not exist (`~/.local/bin/gh auth setup-git` fixes that). And the active `gh` account is no longer the repo owner's, so today's push was refused (403) until it was retried with a one-off `-c` helper that asks `gh auth token --user` for the owner account. Either switch the active account back with `gh auth switch`, or keep the override.
- ROBUSTNESS: an opt-in `on_hold_cmd` in `config.json`, run once when a credential hold passes a day (a desktop notification, a mail). The heartbeat and `doctor.py` only help someone who looks, and this hold has gone 27 days unseen. It needs the owner's say, since it runs a command from config.
- ROBUSTNESS: once the token is back, rewind the cursor for one live `--dry-run` classification, ideally on an annotation with an action tag, to check the full path after six weeks idle.
- PRO-GRADE: one configurable home for `data/` and `config.json` in `appconfig.py`, then a `[project]` table with `requires-python` and console entry points. Leave this for a run where the watcher can be checked end to end.
