# Daily maintenance — 2026-11-29

**Health: the watcher is up and still holding on the dead Hypothesis token (since 11-03, now 26 days).** The launchd job is loaded (exit 0). The heartbeat is fresh and reads `status: token`, with `held_since` intact. `poll.py` and `--dry-run` exit 0. All 371 tests pass, and ruff and py_compile are clean. `doctor.py --offline` fails only the heartbeat, as intended. The only new log line is today's own dry run, marked `(dry run)`. `cursor.json` holds at the 10-16 cursor, and nothing has been classified or billed. `claude auth status` reports a stored login, but only `doctor.py --live` (billed) can confirm the API accepts it, so that was not run.

**Changed: a worked example for custom action tags.** Yesterday's change let adopters add tags by adding `ia.md` rows. The new `docs/examples/custom-action-tag.md` shows one end to end: the `translate` row, a tagged annotation on a fictional page, and the action file the next poll writes. The file came from the watcher's own `write_action_file`. Its instructions paragraph was written by hand in place of Sonnet's answer, so nothing was billed. The page also shows that a status tag riding along (`outstanding`) writes nothing. A new test checks that the example's table parses as exactly `translate` on top of the 17 shipped tags, so the docs cannot drift from the parser. The README links the page. No code on the poll path changed.

**Dependencies:** none added.

**Next candidates:**
- **ACTION (human):** make a new token at hypothes.is/account/developer and put it in `config.json` as `api_token`. The next poll resumes from the held 10-16 cursor.
- **ACTION (human):** confirm the CLI login with `python3 scripts/doctor.py --live` (one billed call). Re-sign with `claude setup-token` or `claude` if it fails.
- **ACTION (human):** run `~/.local/bin/gh auth setup-git`. The github.com credential helper still names a `/usr/local/bin/gh` that does not exist, so pushes need a one-off `-c` override.
- ROBUSTNESS: once the token is back, rewind the cursor for one live `--dry-run` classification, ideally on an annotation with an action tag, to check the full path after six weeks idle.
- PRO-GRADE: one configurable home for `data/` and `config.json` in `appconfig.py`, then a `[project]` table with `requires-python` and console entry points. Leave this for a run where the watcher can be checked end to end.
- DOCS: an architecture diagram for the README (poll → token check → classify → map/actions → heartbeat) to help adopters read `poll.py`.
