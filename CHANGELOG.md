# Changelog

Notable changes to this project. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); the project is not
versioned or released yet, so entries are grouped by the date the work landed
on `main`.

## Unreleased

### Changed

- The action tags come from `architecture/ia.md`, not a list in code. Every
  row of a table headed `| Tag | Directive |` is one tag, so an adopter adds a
  tag (say `translate`) by adding a row and retires one by deleting it. Before,
  the 17 tags were fixed in `build_ia.py`, and a tag added only to `ia.md`
  wrote no file. Tags are lowercased, must be plain slugs (they name the
  `actions/` file), and cannot be the status tags `outstanding` or `resolved`.
  An `ia.md` with no Directive table falls back to the 17 built-in tags. The
  shipped `ia.example.md` lists exactly those 17, and a test holds the two
  together. `doctor.py` warns about the fallback and names any row it cannot
  use. The suite pins the built-in tags, so a maintainer's own `ia.md` cannot
  change what it asserts.

- A `--dry-run` no longer writes or clears `data/.netfail`. During an outage
  it wrote the marker that `note_once` keeps so each outage is logged once,
  which took that one line from the real watcher: its next run found the
  message already recorded and logged nothing. After an outage, a dry run
  unlinked the marker, so the watcher never logged `reachable again`. A dry run
  now logs the fault ending in `(dry run)` and leaves the marker alone, as it
  already did for the token and claude cli holds.

- `doctor.py` fails the heartbeat on a credential hold that has lasted over a
  day. A hold that only a person can clear (a token the API does not
  recognize, a claude cli that is signed out or gone) used to read `warn`
  however long it lasted. `--offline` skips the token check, so a token dead
  for three weeks exited 0 from a cron check. `poll.py` now records the hold's
  start in `data/health.json` as `held_since`, and doctor reads that field
  rather than the prose `detail`. A hold under a day, a network fault and the
  daily ceiling all stay warnings. An older heartbeat with no `held_since`
  also stays a warning, until the next poll writes the field.

- A `--dry-run` that meets a token or claude cli hold now ends its log line
  with `(dry run)`, as the `processing …` line already did. Unmarked, the
  daily review's own dry run read in `watcher.log` as the watcher re-logging a
  lapse that `note_once` had already logged once.

- The heartbeat says how long a credential hold has lasted. A lapse is logged
  once when it begins, so a token dead for three weeks left one log line long
  out of sight and a heartbeat that read just as it had five minutes in. Once a
  token or claude cli hold passes a day, `data/health.json`, and so
  `doctor.py`, reads e.g. `api token not recognized since 2026-11-03 (21 days)`.
  The start date is the mtime of the lapse marker that `note_once` already
  keeps, so there is no new state file and no extra log line.

- README corrections. The intro and diagram said only `revision`, `expansion`
  and `condense` produce action files, when all 17 action tags do. The tag
  section said to edit the vocabulary in `ia.md`, but the tags that produce
  files are fixed in `build_ia.py`, and `ia.md` only words each directive. The
  layout table described one person's backfill and marked some gitignored
  files but not others. It now has one note listing everything gitignored,
  plus rows for `config.example.json` and the logs. The file map in
  `ia.example.md` now lists every `map.jsonl` field.

- `architecture/ia.md` is no longer tracked. It is the taxonomy of whoever runs
  the watcher, so it is now gitignored like `config.json` and `routing.json`,
  and the repo ships `architecture/ia.example.md`, a sample for a fictional
  account whose node ids match `routing.example.json`. While `ia.md` is absent
  the classifier and the bootstrap scripts read the sample, and `doctor.py`
  warns that the taxonomy is still the sample. `bootstrap.py --write` and
  `bootstrap_ia.py --write` no longer need `--force` on a fresh clone, only to
  replace an `ia.md` that exists. **Upgrading:** this pull deletes a tracked
  `ia.md`. Copy yours aside before pulling (`cp architecture/ia.md /tmp/`) and
  copy it back afterwards; git then leaves it alone.

### Added

- `scripts/appconfig.py`, the config helpers every other script imports, now
  has type hints on all seven functions. A test resolves them with
  `typing.get_type_hints` and fails when a function there lacks a hint on a
  parameter or its return, so a new helper cannot arrive untyped. The hints
  are written for the Python 3.9 floor (`Optional[str]`, built-in `dict[...]`)
  and no type checker runs yet, so they are checked for presence and for
  resolving, not for correctness.

- `scripts/build_ia.py` and `scripts/fetch_annotations.py` are type hinted
  the same way. The check now lives in `tests/test_type_hints.py`, which
  lists the hinted scripts; the rest are still unhinted.

- The README walks through one poll in order, under "One poll, in order". A
  table gives each step, the `poll.py` functions that carry it out, and the
  heartbeat status a run that ends there records. The older diagram showed
  where a poll's output goes and left out the token check, the spend checks,
  and the heartbeat. `tests/test_readme.py` checks that every function the
  table names is in `poll.py`, and that the table's statuses are the ones the
  code stamps, none missing and none extra.

- `docs/examples/custom-action-tag.md` walks an adopter through adding an
  action tag of their own (`translate`): the `ia.md` row, a tagged annotation,
  and the action file the next poll writes, made by the watcher's own
  `write_action_file` on a fictional page. A test keeps the example's table
  parsing as exactly that one tag on top of the 17 shipped ones.

- `doctor.py --live` makes one real call through the watcher's own
  `call_sonnet` path and fails when it is not answered. `claude auth status`
  reads only the login stored on the machine, so it cannot tell whether the API
  still accepts that login. The live call is the only billed check (a few cents
  at most), so it is opt-in, and it cannot be combined with `--offline`.

- `docs/examples/bootstrap-preview.md` shows what `bootstrap.py` drafts for a
  fictional account: the preview, the nodes section, and the routing tables,
  taken from a real run on made-up groups. It ends with the edits to make
  before the first poll. The README links to it from the bootstrap section.

- Each poll asks `/api/profile` whose token it holds before it searches. When
  the API does not recognize the token, the poll holds. It does not search,
  the cursor stays put, the log says so once, and the heartbeat reads
  `status: token` until a poll sees a recognized token again. `/api/search`
  answers a revoked token with public rows and no error, so a dead token
  read as a quiet `ok`, and the first public annotation to arrive would have
  moved the cursor past every private one before it. The backfill exits on
  the same check and leaves `data/annotations.jsonl` as it was.

- `claude_env` in `config.json` passes variables to the `claude` CLI, which a
  scheduler never passes from a shell profile. Its main use is a long-lived
  login from `claude setup-token`, as `CLAUDE_CODE_OAUTH_TOKEN`, in place of
  the stored interactive login, which lapsed three times in two months and
  stopped classification each time. `doctor.py` asks `claude auth status` with
  the same environment, names the credential in use, and fails a `claude_env`
  that is not an object. When a `claude_env` credential is refused, the log
  and heartbeat say to replace it rather than to sign in again.

- `"model": "rules"` in `config.json` runs the watcher without the `claude`
  CLI. Each annotation keeps its `routing.json` placement, recorded as `rules`
  rather than `rules-fallback`, nothing is billed, and `doctor.py` skips its
  CLI check. Running without the CLI used to be the side effect of a missing
  binary. Now it is a setting, so a missing binary can be treated as a fault.

- `doctor.py` checks the token against `/api/profile` and fails when the API
  does not recognize it, warns when it belongs to an account other than the
  one `config.json` watches, and warns (not fails) when the API is unreachable.
  `/api/search` answers a bad token with public rows and no error, so this was
  the one silent failure the heartbeat could not see. `--offline` skips it.

- CI runs `actions/checkout@v5` and `actions/setup-python@v6`, the Node 24
  majors, after GitHub deprecated Node 20 actions.

- `doctor.py` warns when `since` in `config.json` is not ISO 8601 or epoch
  milliseconds. The API answers 400 to a date it cannot read, so a bad `since`
  failed the watcher's first poll and every one after it until a cursor
  existed, and it failed the backfill too.

- API errors now carry the reason the API gives in its error body, in the
  watcher log, the heartbeat `detail`, and the backfill's exit message
  (`poll.api_reason`). A bare `400 Bad Request` became
  `400 Bad Request: search_after must be a parsable date…`.

- `scripts/bootstrap.py` runs both drafters as one step: one fetch of the
  adopter's groups and recent annotations, the routing's node ids read off the
  `ia.md` being drafted rather than the one on disk, and both files written or
  neither. The preview prints where each group and busy domain will land, so
  the pair can be checked before anything is written, and the `--force` guard
  runs before any API call. The token check the three bootstrap scripts share
  is now one function, `bootstrap_ia.require_token`.

- `bootstrap_routing.py` drafts a `routing.json` that agrees with the `ia.md`
  `bootstrap_ia.py` drafted: each group points at its `/general` node and each
  busy domain at its child node, instead of every group starting at `inbox` and
  waiting to be hand-mapped. It names only node ids the `ia.md` on disk defines,
  so a taxonomy that is not yours yields `inbox` rather than dangling nodes.
  Both scripts share one node plan (`bootstrap_ia.plan`) and one reader of the
  node ids an `ia.md` defines (`bootstrap_ia.node_ids`).

- `doctor.py` shows today's classification spend on the heartbeat line, as
  "$X of $Y daily ceiling used today" when `max_daily_usd` is set, so the
  budget is visible before it trips rather than only after.

- A daily spend ceiling (`max_daily_usd` in `config.json`, default `0` = off).
  The heartbeat now tracks spend per UTC day (`cost_day`, `cost_usd_today`);
  once the day reaches the ceiling, polls classify nothing, hold the cursor, and
  stamp `status: budget`, which `doctor.py` surfaces as a warning. Only the run
  that hits the ceiling logs it.

- A per-run batch cap (`max_per_run` in `config.json`, default 25). A backlog
  larger than the cap is classified across successive polls rather than in one
  open-ended, serially billed run.

- `scripts/doctor.py`: a one-shot health check (config keys, `claude` binary,
  a scheduler unit for *this* checkout whose interpreter still exists,
  heartbeat freshness). Exits non-zero, so it doubles as a cron or CI check.
- A heartbeat: every completed poll stamps `data/health.json` with the time,
  status, annotations processed, and how many took the rules fallback. A
  timestamp that stops advancing is unambiguous where an empty log is not.
- Interrupt and crash reporting in `scripts/poll.py`. A poll killed by the
  scheduler mid-classification (`SIGTERM` on sleep or unload) now logs where it
  stopped and records `status: interrupted`; an unhandled exception records
  `status: error` with the traceback instead of leaving a stale `ok`.
- `scripts/bootstrap_ia.py`: drafts `architecture/ia.md` from the adopter's own
  groups and annotated domains, carrying the shared action-tag vocabulary over
  from the existing file. The committed taxonomy is one person's, and it is the
  file the classifier reads on every poll — an adopter who leaves it in place
  sorts their annotations into someone else's projects.
- Cost visibility. `poll.py` records the `total_cost_usd` the `claude` CLI
  reports for each classification onto that annotation's map record and log
  line, and `data/health.json` carries a per-run figure and a lifetime total
  that `doctor.py` prints beside the heartbeat.
- `CHANGELOG.md` (this file).

### Changed

- The original design note in `docs/superpowers/specs/` is now marked as a
  historical record and points to the README and INSTALL.md for current
  behavior. The maintainer's account, sites and group names in it are
  replaced with placeholders.

- The three action-file examples in `docs/examples/` (`example-revision.md`,
  `example-hedge.md`, `example-cite.md`) now come from fictional
  `example.org` pages instead of the maintainer's own drafts. They are written
  by the watcher's own `write_action_file`, so they match what lands in
  `actions/`. The README links them from the tagging section.
- README and INSTALL state the real Python floor, 3.9 (macOS's
  `/usr/bin/python3`, which CI tests), rather than 3.11. The README's lint
  steps match CI: ruff pinned, and `ruff format --check` included.
- A request the API rejects (a `4xx` other than `429`, which `search()` never
  retries) is no longer logged as "retrying next run". It is refused the same
  way on every poll until `config.json` changes, so the log line now says a
  retry will not fix it and points at `config.json` and `doctor.py`. Exhausted
  retries on a `429` or `5xx` still say "retrying next run".
- INSTALL.md no longer says a bad token shows up as a `401`. `/api/search`
  answers a token it does not recognize as an anonymous user, with public
  annotations only (probed). The troubleshooting table now lists the real
  symptom: private-group annotations stop arriving and nothing errors.
- CI also runs on Python 3.9, the macOS system `python3` the launchd unit
  uses, on a pinned `ubuntu-24.04` runner since 3.9 is past end-of-life. CI's
  ruff is pinned to the version the code is checked with locally.
- The classifier prompt draws its "new child" example from the first child node
  in your own `ia.md` (`<existing-node>/<child>` if it has none). It used to
  name one author's node on every call, a node most other taxonomies lack.
  `bootstrap_ia.nodes_of` is the shared reader of an `ia.md`'s nodes section.
- `scripts/install_agent.py --write` refuses an interpreter that does not exist
  (`--allow-missing-python` covers generating a unit for another host). An
  uninstalled interpreter had silently stopped the watcher for four days.
- `log()` flushes stdout, so a killed run does not lose the buffered lines that
  explain the kill.

### Fixed

- `poll.main()` now releases its run lock when it returns. Left to garbage
  collection, a run that held the queue on a claude cli failure kept the lock,
  because the caught error's traceback pinned the frame that held it, so a
  second `main()` in the same process found it taken and returned silently. The
  live watcher was unaffected, since each scheduled poll is a new process, but
  a login-lapse test passed without its second poll ever running. That test
  now asserts the second poll retries the held annotation.

- An API reply that parses as JSON but is not the shape the endpoint sends is
  now handled as a network fault, like a reply that is not JSON. A proxy or a
  sign-in portal can answer with JSON of its own. A bare `"OK"` or a list
  crashed the scripts with an `AttributeError` at the first `.get`. A profile
  object with no `userid` read as a dead token, and the poll told the user
  to make a new one. A search object with no `rows` read as a quiet poll that
  found nothing new, with the heartbeat set to `ok`. `bootstrap_ia.get` now
  checks each reply against the shape the API sends (probed live). For
  `/api/profile` that is an object with a `userid`, which is null when
  anonymous. For `/api/profile/groups` it is a list of objects, and for
  `/api/search` an object whose `rows` is a list of objects. Any other reply
  raises `ApiReplyError`, so the poll retries it and sets the heartbeat to
  `api-unreachable`, and `doctor.py` warns instead of failing the token check.

- An API reply that is not JSON or is cut off is now handled as a network
  fault. Before, it crashed every script. A wifi sign-in page or a proxy can
  answer 200 with HTML, and a dropped link can cut a body short. Neither
  raises an `OSError`, so the poll ended in a traceback with the heartbeat
  set to `error`, and the bootstrap scripts and the backfill ended in a
  `JSONDecodeError` or `IncompleteRead` traceback. Now `bootstrap_ia.get`,
  which every script reads replies through, raises `ApiReplyError`, an
  `OSError` that names the endpoint. The poll retries it like a DNS drop,
  logs it once (`hypothesis api unreachable (/api/search: reply was not
  JSON; …); retrying next run`) and sets the heartbeat to `api-unreachable`.
  The other scripts exit with the same line, plus what they left untouched
  (`nothing drafted`, or `annotations.jsonl left as it was`).

- `bootstrap.py`, `bootstrap_ia.py` and `bootstrap_routing.py` exit with one
  line when the API cannot be reached or answers with an error, as the
  backfill already did: `hypothesis api unreachable (…); nothing drafted`, or
  `hypothesis api returned 503 …`. Before, a dropped connection ended them in
  a urllib traceback that did not say whether `ia.md` or `routing.json` had
  been touched. Neither had been, because every fetch runs before any write.
  All four scripts share one handler, `bootstrap_ia.api_or_exit`, and
  `api_reason` moved beside it from `poll.py`, which still imports it.

- `bootstrap.py`, `bootstrap_ia.py` and `bootstrap_routing.py` ask
  `/api/profile` whose token they hold before they draft, and exit with
  nothing written when the API does not recognize it. `/api/profile/groups`
  and `/api/search` answer such a token as anonymous, with the public group
  alone and public rows only, so the draft had no group nodes, still looked
  finished, and with `--write --force` replaced a working `ia.md` and
  `routing.json`. The remedy text now lives once, in `bootstrap_ia.TOKEN_REMEDY`.

- A `claude` binary that will not start (moved by an update, uninstalled, not
  executable) holds the queue like a dead login (`poll.ClaudeMissingError`),
  instead of logging a `FileNotFoundError` and filing every annotation under
  the rules for good. The heartbeat reads `status: no-cli` and names the fixes.
  Both errors share `poll.ClaudeUnavailableError`, and the recovery line is now
  `claude cli answering again`, since it no longer means only a new sign-in.
  `doctor.py` resolves the binary the way `poll.py` does (`appconfig.claude_bin`:
  `claude_bin`, then `PATH`, then `~/.local/bin/claude`), so it no longer fails a
  CLI the watcher would find off a shell's `PATH`.

- A signed-out `claude` CLI no longer files annotations under the rules for
  good. Each one was placed by the rules, marked seen, and passed by the
  cursor, so signing in again never gave it a model pass. A dead login now
  holds the queue, as the daily ceiling does (`poll.ClaudeAuthError`): the
  cursor stays put, the heartbeat reads `status: auth` with a count of what is
  waiting, the lapse is logged once rather than every poll, and the first poll
  after signing in logs `claude cli signed in again` and classifies the queue.
  `doctor.py` now asks `claude auth status` (no model call) and fails when the
  CLI is signed out. A dry run's `processing` log line says `(dry run)`.

- Annotations stamped in the same millisecond as the cursor are no longer
  skipped. `/api/search` truncates `search_after` to milliseconds and returns
  rows strictly after it, while `updated` carries microseconds, so a batch cap,
  a spend stop, or a 200-row page boundary that fell inside one millisecond
  stranded the rest of it for good. Each search now starts one millisecond
  early (`poll.ms_before`) and `seen.json` drops the rows already done. That
  makes any cut safe, so `max_per_run` and `max_daily_usd` no longer stretch to
  keep identical timestamps together. An idle poll is still one request.
- The backfill (`scripts/fetch_annotations.py`) had the same skip on `created`
  (probed live: that sort truncates to milliseconds too) and gave up on the
  first dropped connection. It now pages through `poll.fetch_new(...,
  key="created")` and retries through `poll.search`. A failed pull exits with
  the reason and leaves the previous `data/annotations.jsonl` intact, and the
  new file replaces the old one in a single rename. It also no longer needs a
  `config.json` just to be imported (tests and CI fall back to the example),
  and without a `since` it pulls the whole history instead of a hardcoded date.
- A `config.json` without `since` no longer breaks the watcher. With no saved
  cursor either, `poll.py` asked `/api/search` for `search_after=None`, which
  the api rejects with 400, so every run failed. The first run now starts from
  the current moment and saves it as the cursor (`poll.start_cursor`), so
  nothing billed reaches into history unless `since` asks for it.

## 2026-08-13

### Changed

- `scripts/install_agent.py` generates the scheduler unit (launchd plist or
  systemd user timer) instead of the repo carrying one maintainer's plist.
- Oversized logs are trimmed in place rather than growing without bound.

### Added

- `INSTALL.md`: a from-scratch adoption path for macOS and Linux.

## 2026-08-11

### Changed

- Placement tables (group ids, artifact domains, domain heuristics) moved out of
  code into a gitignored `routing.json`, with `routing.example.json` as the
  template. `scripts/bootstrap_routing.py` drafts one from an adopter's own
  annotation profile.
- `claude` CLI auth failures are reported from the JSON envelope the CLI writes
  to stdout, and fail fast instead of burning retries.

## 2026-08-10

### Added

- MIT `LICENSE`, `ruff` configuration, and a GitHub Actions CI workflow running
  lint and tests.

### Changed

- Transient network faults in the poll path are retried; an outage is logged
  once per outage rather than once per five-minute run.

## 2026-07-15

### Added

- Initial system: `scripts/poll.py` polls the Hypothesis API on an `updated`
  cursor, classifies each new or updated annotation with Claude Sonnet 5 into
  the taxonomy in `architecture/ia.md`, and writes one instruction file per
  action tag into `actions/` (17-tag vocabulary).
- `scripts/fetch_annotations.py` (backfill) and `scripts/build_ia.py`
  (deterministic initial placement).
- A mocked pytest suite: the `claude` CLI and the Hypothesis API are always
  faked, so the suite never spends API money.
