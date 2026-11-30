# Hypothesis Annotation System

Pulls every Hypothesis annotation by a given account, sorts it into an
information architecture, and watches for new annotations — each new or
edited annotation is classified into the architecture by **Claude Sonnet 5**,
and each action tag on an annotation (`revision`, `hedge`, `cite`, `bug`, and
13 more, listed under [Driving the system](#driving-the-system-from-hypothesis))
generates a concrete instruction file for the target written artifact or
development object.

## How it works

```
Hypothesis API ──(poll every 5 min, cursor on `updated`)──▶ scripts/poll.py
                                                                │
                       claude -p --model claude-sonnet-5 ◀──────┤ per annotation
                                                                │
              ┌─────────────────────────────────────────────────┤
              ▼                          ▼                      ▼
   architecture/map.jsonl       actions/<date>-<type>-<id>.md   logs/watcher.log
   (node + role per annotation) (one file per action tag)
```

Hypothesis offers no webhooks, so a launchd agent polls every 5 minutes —
the closest thing to "runs every single time there is a new annotation."
Because the cursor tracks `updated` (not `created`), **adding a tag like
`revision` to an old annotation also triggers the routine**. The API compares
the cursor only to the millisecond, so each search re-reads the cursor's own
millisecond and `data/seen.json` skips what is already classified; a run cut
short anywhere resumes without losing an annotation.

### One poll, in order

A poll is `main`, which takes the lock, and then `poll_once`, which reads top
to bottom in the order below. Each row is also a place a run can end. The last
column is the status that run leaves in `data/health.json`, which is what
`doctor.py` reports.

| Step | In `scripts/poll.py` | A run that ends here records |
|---|---|---|
| Take the lock. If the previous poll is still going, exit without a word. | `main` | nothing |
| Trim both logs. Read `data/cursor.json`, or start from `since` when there is none, and read `data/seen.json`. | `trim_log`, `start_cursor` | |
| Ask `/api/profile` whose token this is. If the answer is nobody, hold without searching. | `token_owner` | `token` |
| Search for every annotation updated since the cursor. | `fetch_new` | `api-unreachable` or `api-error`, from this call or the one before |
| Drop what `seen.json` already has. Most polls end here, with nothing new. | `poll_once` | `ok` |
| Check the day's spend against `max_daily_usd`, then cut the batch to `max_per_run`. | `spent_today`, `cap_batch` | `budget` |
| Place each annotation by the rules, then ask Sonnet to refine the placement (skipped under `"model": "rules"`). A failure on one annotation keeps its rule placement. A CLI that cannot answer at all stops the loop and holds the rest. | `process`, `classify`, `call_sonnet` | `auth` or `no-cli` |
| Write the annotation's `map.jsonl` record and one file per action tag, then mark it seen and move the cursor to it. | `upsert_map`, `write_action_file` | |
| Rewrite `overview.md` and stamp the heartbeat. | `write_overview`, `record_health` | `ok`, or `budget` when the ceiling cut the loop short |

Two more statuses can come from any step: `interrupted` when the scheduler
stops a run with `SIGTERM`, and `error` for an exception nothing caught.
`--dry-run` walks the same steps but prints each record instead of writing it,
and leaves the cursor, `seen.json`, and the heartbeat alone.

## Layout

| Path | Purpose |
|---|---|
| `config.json` | API token, the account to watch, owner label, model, backfill start (`since`), spend caps (chmod 600) |
| `config.example.json` | The committed template for `config.json` |
| `routing.json` | Your placement tables — group ids, own-artifact domains |
| `routing.example.json` | Documented schema and precedence for the above |
| `data/annotations.jsonl` | Your backfill: every annotation from `since` onward, as the API returned it |
| `data/cursor.json`, `data/seen.json` | Watcher state |
| `data/health.json` | Heartbeat written by every completed poll |
| `logs/watcher.log` | One line per classified annotation, action file, fault, and recovery |
| `logs/launchd.log` | The scheduler's own stdout and stderr (the name is the same under systemd and cron) |
| `architecture/ia.md` | Your taxonomy — hand-editable; Sonnet reads it on every classification |
| `architecture/ia.example.md` | A sample taxonomy for a fictional account; read while `ia.md` is absent, and the template the bootstrap drafts from |
| `architecture/map.jsonl` | One record per annotation: node, workflow, role, quote, note, link |
| `architecture/overview.md` | Generated per-node counts |
| `architecture/emergent-nodes.md` | Sub-nodes Sonnet proposed; review and fold into ia.md |
| `actions/` | Generated instruction files for tagged editorial directives |
| `scripts/appconfig.py` | Loads `config.json` / `routing.json` with `.example` fallbacks |
| `scripts/bootstrap.py` | Runs both drafters below in one step, from one API pass |
| `scripts/bootstrap_ia.py` | Drafts an `architecture/ia.md` from your own annotation history |
| `scripts/bootstrap_routing.py` | Drafts a `routing.json` from your own Hypothesis groups |
| `scripts/fetch_annotations.py` | Full re-pull (backfill) |
| `scripts/build_ia.py` | Rule-based initial sort of the backfill |
| `scripts/poll.py` | The watcher + Sonnet 5 classifier |
| `scripts/install_agent.py` | Generates the scheduler unit (launchd / systemd / cron) |
| `scripts/doctor.py` | Health check: is the watcher scheduled, alive, and classifying? |

Your token and your annotation content stay out of git. `config.json`,
`routing.json`, `architecture/ia.md`, `map.jsonl`, `overview.md`,
`emergent-nodes.md`, and everything under `data/`, `actions/`, and `logs/` are
gitignored. The `.example` files are the committed fallbacks a fresh clone runs on.

## Adopting it for your own annotations

**[INSTALL.md](INSTALL.md) is the full path** — requirements, config, backfill,
scheduling on macOS/Linux, and troubleshooting. The short version:

Nothing personal is compiled into the code. Three gitignored files hold everything
that differs between people: `config.json`, `routing.json`, and `architecture/ia.md`.

```sh
cp config.example.json config.json && chmod 600 config.json
# fill in api_token (hypothes.is → Developer), user (acct:you@hypothes.is), owner

python3 scripts/bootstrap.py                  # preview where each group will land
python3 scripts/bootstrap.py --write          # your taxonomy and routing, from your own history
```

Until `architecture/ia.md` exists the classifier reads `architecture/ia.example.md`,
a sample taxonomy for a fictional account, so draft your own first. Once either
file exists, `--write` needs `--force` to replace it. `bootstrap.py` runs two
drafters in order, from one fetch of your groups and recent annotations, and
writes both files or neither. The first, `bootstrap_ia.py`, writes the nodes
section as one node per group you belong to, each group's busiest domains as
children, and your public reading under `reading`. The action-tag vocabulary
below it is the same for everyone and carries over untouched. Then
`bootstrap_routing.py` writes a `routing.json` naming every group and pointing
each group, and each of its busiest domains, at the node `bootstrap_ia.py` just
drafted for it. Anything missing from `ia.md` starts at `inbox`. Add your own
sites by hand. `routing.example.json` documents the whole schema, including the
order the tables are consulted in. Skip the file entirely and everything lands
in `inbox` — the rules are only a prior, and Sonnet still places each annotation
against `ia.md`. [`docs/examples/bootstrap-preview.md`](docs/examples/bootstrap-preview.md)
shows the preview and both drafts for a fictional account, and what to edit
before the first poll.

## Driving the system from Hypothesis

Tag any annotation and within ~5 minutes each action tag produces its own
instruction file in `actions/` (tags combine — `hedge` + `cite` yields two
files):

- **Prose & argument** — `revision`, `expansion`, `condense`, `restructure`,
  `hedge`, `reframe`, `exemplify`, `counter`, `define`
- **Research & evidence** — `cite`, `evidence`, `verify`, `question`,
  `synthesize` (draws on sibling annotations at the same node)
- **Development objects** — `bug`, `feature`, `a11y`
- **Status (no action file)** — `outstanding`, `resolved`

The Action vocabulary section of `architecture/ia.md` defines these tags. Each
row of a table headed `| Tag | Directive |` is one action tag, and its
directive is what Sonnet, which reads `ia.md` on every classification, is
asked to do. Add a row (say `` `translate` ``) and that tag writes files from
the next poll. Delete a row and it stops. Reword a directive and the
instructions change. A tag must be a plain slug (letters, digits, `-` or `_`).
`doctor.py` names any row the watcher cannot use. The two status tags are
fixed in code (`STATUS_TAGS` in `scripts/build_ia.py`). An `ia.md` with no
Directive table falls back to the 17 tags above (`BUILTIN_ACTION_TAGS`).
[`custom-action-tag.md`](docs/examples/custom-action-tag.md) walks through
adding `translate`, from the row to the file the next poll writes.

Untagged annotations are still classified into the IA with a one-sentence
"role" statement.

Each action file names the page, links the annotation in context, and quotes
the anchor and your note before Sonnet's instructions.
[`example-revision.md`](docs/examples/example-revision.md) shows one tag on one
annotation. [`example-hedge.md`](docs/examples/example-hedge.md) and
[`example-cite.md`](docs/examples/example-cite.md) are the two files one
annotation tagged `hedge` + `cite` produces. All three come from fictional
pages, written by the watcher's own `write_action_file`.

## Operations

```sh
# is the watcher actually running?
python3 scripts/doctor.py

# watch it work
tail -f logs/watcher.log

# run once by hand (or preview without writing)
python3 scripts/poll.py
python3 scripts/poll.py --dry-run

# install / pause / resume the watcher (see INSTALL.md for systemd and cron)
python3 scripts/install_agent.py --write
launchctl unload ~/Library/LaunchAgents/local.hypothesis-watcher.plist
launchctl load   ~/Library/LaunchAgents/local.hypothesis-watcher.plist

# full re-backfill + re-sort (rebuilds map from rules; Sonnet judgments are overwritten)
python3 scripts/fetch_annotations.py && python3 scripts/build_ia.py
```

Editing `architecture/ia.md` immediately changes how Sonnet classifies —
it is included in every classification prompt.

Both logs are self-limiting: a poll that finds either past 1 MB rewrites it in
place, keeping the last ~250 KB behind a `--- earlier entries trimmed ---`
marker. Nothing external rotates them, and 288 runs a day would otherwise grow
them without bound.

## Tests and lint

The suite mocks the Hypothesis API and the `claude` subprocess, so it never
spends API money, and `conftest.py` redirects every write path to a tmp dir so
runs never touch `logs/`, `data/`, or `actions/`. `pytest` and `ruff` are
dev-only dependencies (no runtime deps beyond the stdlib):

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install pytest "ruff==0.11.2"
pytest
ruff check .
ruff format --check .
```

GitHub Actions runs the same three on every push and pull request
(`.github/workflows/ci.yml`) on Python 3.9, the oldest supported and the one
macOS ships as `/usr/bin/python3`, and on 3.11 and 3.12. Ruff is pinned there
too, so a new release's rules cannot fail CI on code that passed locally. CI has neither
`config.json` nor `routing.json`; both fall back to their committed `.example`
so imports still resolve, and the routing tests supply fictional tables of their
own rather than asserting against anyone's real groups.

## Checking that the watcher is alive

An empty `watcher.log` is ambiguous: a quiet week and a watcher that never
starts look identical, because a job the scheduler cannot spawn writes nothing
at all. `scripts/doctor.py` checks the things whose absence is otherwise
invisible and exits non-zero if any of them is broken:

- the config keys `poll.py` needs (the token is never printed), the `claude`
  binary, and whether it is signed in
- a launchd/systemd unit for *this* checkout whose interpreter still exists —
  the one failure that kills the watcher silently, since launchd answers
  `last exit code = 78: EX_CONFIG`, runs nothing, and logs nothing
- the heartbeat: every completed poll stamps `data/health.json`, so a timestamp
  older than three intervals means no poll is happening. The same file records
  how many annotations took the rules fallback on the last run, which is how a
  live-but-degraded classifier shows up. A hold only a person can clear (a
  token the API no longer recognizes, a CLI signed out or gone) is a warning
  for its first day and a failure after that, so `doctor.py --offline`, which
  skips the token check, still exits non-zero on a token that has stayed dead.

The sign-in check asks `claude auth status`, which reads the login stored on
your machine and costs nothing, but cannot tell whether the API still accepts
that login. `python3 scripts/doctor.py --live` adds one real call through the
watcher's own code path, which settles it. It is the only check that is
billed (a few cents at most), so it runs only when you ask.

A run that does not complete says so rather than leaving the last good stamp in
place. The scheduler sends `SIGTERM` when the machine sleeps or the job is
unloaded, which can land in the middle of a classification that takes minutes;
that run logs where it stopped and records `status: interrupted`. An unhandled
exception records `status: error` with the traceback. Neither loses work — the
cursor only advances once an annotation is fully written, so the next run
re-fetches whatever was in flight — but `doctor.py` reports both as warnings
instead of a green heartbeat.

Classification is not free — one annotation is one `claude -p` call, on the
order of ten to twenty cents. Every run records what the CLI says it charged, per
annotation in `architecture/map.jsonl` and in the watcher log, and `doctor.py`
reports the lifetime total alongside the heartbeat. Annotations that took the
rules fallback cost nothing and record nothing.

One run classifies at most `max_per_run` annotations (default 25, `0` for no
limit). A larger backlog — a first run with an old `since`, a bulk re-tag — is
paced across successive runs instead of billed in one sitting; the log and the
heartbeat's `detail` say how many were deferred.

`max_daily_usd` caps what classification may cost per UTC day (`0`, the
default, for no ceiling; `config.example.json` sets 5). The count cap bounds
one run, but a queue that stays full all day would still add up. Once the day's
spend reaches the ceiling, polls stop classifying and the cursor holds, so the
waiting annotations are picked up after midnight UTC, none skipped. The
heartbeat reads `status: budget` and `doctor.py` warns until then. The check
runs before each call, so a day can overshoot by at most one classification.

```sh
python3 scripts/doctor.py
ok   config: watching acct:you@hypothes.is
ok   claude cli: /usr/local/bin/claude, signed in
ok   scheduler: local.hypothesis-watcher.plist runs /usr/bin/python3
ok   heartbeat: last poll 3 min ago, 0 processed, $4.31 spent on classification to date
```

## When classification stops working

Sonnet failures are non-fatal — the annotation still gets placed by the rules
and the record is marked `rules-fallback`. The watcher log names the cause.

A CLI that cannot answer at all is the exception. An expired login, the most
common cause, is reported once as `claude cli is not authenticated (…)`; a
binary that is gone, which an update or reinstall can cause, as `claude cli
could not start (…)`. Either fails every annotation the same way, so the
watcher does not file them under the rules. It holds the queue, as the daily
ceiling does: the cursor stays put, the heartbeat reads `status: auth` or
`status: no-cli` with a count of what is waiting, and `doctor.py` fails its
`claude cli` check (it asks `claude auth status`, which makes no model call).
Sign in again, or reinstall or set `claude_bin`; the next poll logs `claude cli
answering again` and classifies the held annotations. Each poll during the
lapse retries one call, which fails fast and costs nothing.

The login an interactive `claude` sign-in stores has to refresh itself, and it
lapses now and then. To give the watcher a login that outlasts it, run `claude
setup-token` and put the token in `config.json` as `"claude_env":
{"CLAUDE_CODE_OAUTH_TOKEN": "…"}`; `doctor.py` then reports `signed in with
CLAUDE_CODE_OAUTH_TOKEN from config.json`. When that token is the one refused,
the log and heartbeat say to replace it rather than to sign in.

To run without the CLI on purpose, set `"model": "rules"` in `config.json`.
Every annotation is then placed by `routing.json` alone and recorded as
`rules`, nothing is billed, and `doctor.py` skips the CLI check.

## Network faults

Polling rides out transient failures — DNS loss on a sleeping laptop, connection
resets, SSL EOF, read timeouts, and `429`/`5xx` from the API — with three
attempts and exponential backoff inside one five-minute interval. If they all
fail, the run logs a single line and exits cleanly rather than raising; the
message is written once per outage, not once per poll, and a recovery line
follows when the API answers again. Requests the API rejects (a `4xx`, such as
`400` for an unreadable `since`) are not retried: the log line says a retry will
not fix them and points at `config.json` instead.

A token the API no longer recognizes, because it was revoked or regenerated, is
the one fault `/api/search` never reports. It answers such a token as an
anonymous user, with public annotations only and no error, so private-group
annotations simply stop arriving. Each poll first asks `/api/profile` whose
token it holds, and when the answer is nobody, it does not search. It logs
`the hypothesis api does not recognize the token…` once, the heartbeat reads
`status: token`, and the cursor stays put, since filing a public annotation
would move it past every private one before it. The backfill
(`fetch_annotations.py`) exits for the same reason and leaves
`data/annotations.jsonl` as it was, and the bootstrap scripts exit without
drafting, since a draft from the anonymous answer has no group nodes. Make a
new token at hypothes.is/account/developer and put it in `config.json`. The
next poll logs `recognizes the token again` and picks up from the cursor.

## License

MIT — see [LICENSE](LICENSE).
