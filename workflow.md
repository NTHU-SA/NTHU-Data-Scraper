# Data publishing workflow

## Branch responsibilities

| Branch | Responsibility |
|---|---|
| `main` | Source, tests, tools, and documentation only; generated `data/` output is ignored and removed from history |
| `data` | Canonical generated dataset and static Pages files at branch root |

These are the only remote branches. GitHub Pages deploys from `data` / root.
Legacy `gh-pages`, `archive/*`, and migration branches have been removed after
transplanting the remaining migration source changes onto the cleaned `main`.

`main` history has been rewritten to remove `data/` and commits that only
updated that directory. Source changes are retained with new commit IDs.
The `data` branch is retained independently; cleaning `main` is not a
repository-wide purge of generated data.

Each workflow run creates an ignored local `data/` directory from the latest
`data` branch before crawling, and only the `data` branch receives
generated-data commits.

Existing clones must refresh `origin/main` and base new work on the rewritten
history. Do not merge the old `main` history back into the cleaned branch;
reapply any unpublished source changes onto the new history instead.

## Scheduled lifecycle

```mermaid
flowchart TD
  snapshot[data branch snapshot] --> hydrate[Hydrate ignored local data directory]
  hydrate --> baseline[Validate hydrated baseline]
  baseline --> crawl[Run scheduled spiders from main]
  crawl --> validate[Validate all JSON and critical datasets]
  validate --> metadata[Generate file_details.json]
  metadata --> index[Generate index.html and .nojekyll]
  index --> final[Validate final candidate]
  final --> commit[Commit changed snapshot to data]
```

The workflow runs on pushes to `main`, every two hours, and manual dispatch.
Its concurrency group permits only one publisher at a time and does not cancel
an in-progress publication. It has only `contents: write` permission.

Data commits use `data(<changed-datasets>): update published snapshot`. Scopes
are sorted alphabetically and derived from the actual staged dataset diff. The
body records every changed path, with generated metadata listed separately. If
the staged tree is unchanged or only publishing controls have changed, the
workflow succeeds without committing or pushing a snapshot. The commit-message
CLI signals this normal no-op with exit code 0, empty stdout, and an informational
message on stderr; the publisher skips publication when the message file is
empty. Git failures still fail the workflow.

Hydration excludes `.git`, `.nojekyll`, `CNAME`, and `index.html`, while
retaining the previous `file_details.json` so unchanged datasets preserve their
meaningful `last_updated` values. Existing datasets are copied before crawling,
so a spider that does not run—or a source retained by its crawler—does not erase its
previous published output. A preserved `CNAME` is restored during publication
if one is ever added to the `data` branch.

The regular spider set remains:

- `nthu_announcements_item`
- `nthu_buses`
- `nthu_courses`
- `nthu_dining`
- `nthu_libraries`
- `nthu_calendars`

Each scheduled spider runs in its own named GitHub Actions step, in the order
listed above, so its logs and status are visible separately. A failure stops
subsequent steps and publication, including failures in the library step.
Expected individual upstream failures are handled internally with logged
last-known-good fallback. The project overrides Scrapy's `crawl` command to
fail on callback/item errors, logged exception tracebacks (including pipeline
open/close and startup failures), and unfinished crawls. This matters because
standard Scrapy can log an implementation error yet exit successfully.

Directory, maps, newsletters, announcement-list, and other legacy datasets are
preserved by hydration. Campus calendars are published at `/calendars.json`;
library calendars remain at `/libraries/calendars.json`.

The course spider downloads only the latest official feed. It preserves
`courses/raw/latest.json`, generates first-stage JSON under
`courses/raw/converted/`, and publishes standard fields at
`courses/latest.json` and `courses/semesters/`. Historical sources are downloaded
manually and imported with `python -m nthu_scraper.course_tool import`; offline
rebuilds use that tool rather than spider modes. Semester rollover archives the
outgoing feed so previous terms remain rebuildable. A successful refresh removes
the obsolete root `courses.json`; the workflow has no `course_mode` input.

## Validation and metadata

`validate_data.py` rejects missing critical datasets (including
`courses/latest.json`), empty JSON files,
and malformed JSON immediately after hydration and again before publication.
The baseline check includes previous publishing metadata, so corrupt existing
JSON cannot silently be overwritten by a crawl. It validates generated
`file_details.json` in the final pass but does not count publishing metadata as
crawler data.
First-stage course JSON must also have a supported version and valid record
structure; original official JSON retains its source-encoding exception.

Source merge and replacement rules are documented in [README.md](README.md#data-safety).
The announcement crawler normalizes HTTP(S) article URLs in both fresh results
and retained previous sources before publication, filtering unrecoverable links.
It logs each rejection and saves affected individual announcement files
consistently with the aggregate. Sources remain present even if filtering
removes all their articles. Network, empty-page, and structural parsing failures
still retain previous valid articles. This is syntax validation, not an HTTP
availability check. All URL-producing crawlers share the rules documented in
[README.md](README.md#url-handling); baseline JSON-integrity checks are unchanged.
Normal metadata generation hashes the resulting sanitized files.

The library crawler also normalizes retained RSS image URLs even when upstream
requests fail. Broken images become null with a warning, not missing articles;
RSS article link text and unknown publisher fields are preserved. The crawler
validates RSS record structure before writing, and invalid calendar event
boundaries retain the previous source instead of publishing a payload the API
would reject.

JSON writes, including publishing metadata, use same-directory atomic
replacement while preserving their prior serialization formats. Storage
errors propagate; the workflow never publishes after a required step fails.
Multi-file writes are not local transactions: discard/re-hydrate a failed
candidate before manually publishing it.

`generate_file_detail.py` hashes the exact bytes of each published data asset.
Unchanged hashes preserve their previous `last_updated`; changed and new files
receive an offset-aware Asia/Taipei timestamp. The top-level timestamp is the
newest meaningful file timestamp and therefore remains stable when no dataset
changes.

Publishing controls (`file_details.json`, `index.html`, `.nojekyll`, and
`CNAME`) are excluded from the inventory. Content versions use:

```text
sha256 == version == SHA-256 of the exact file bytes
```

`sha256` is for verifying exact file contents; `version` is for cache identities
and version management. Their values are currently identical, but the fields
have separate purposes. The former `last_commit` field is removed. Consumers
that used it as an opaque cache identity, including NTHU-Data-API, must read
`version` instead. During migration,
the generator can still read an old 64-character content hash from `sha256` or
`last_commit` to preserve unchanged files' update times; it does not treat a
legacy 40-character Git SHA as a content hash.

The generated index displays a `version` prefix, without using `sha256` as a
fallback, and links each update time to
`/commits/data/<file-path>` in the source repository. This opens the file's
branch history, not a specific immutable commit, and never uses content hashes
as Git commit IDs. Dataset, inventory, and home URLs resolve from the website
root to avoid duplicated directory prefixes when viewing a nested URL.

The existing generated-only publication rule also applies to this metadata
migration and index changes: they publish alongside the next actual dataset
change, not in a standalone publishing-controls commit.

## Dependency management

`pyproject.toml` and `uv.lock` are the only dependency sources.

```bash
uv sync
uv run pytest -q
uv run python -m scrapy crawl nthu_buses
```

CI uses Python 3.15 and frozen lockfile installs. `setup-uv` caches the uv,
Python, and package downloads; tests run with two pytest workers on the standard
GitHub-hosted runner. Both workflows use Node.js 24 Actions:
`actions/checkout@v7` and `astral-sh/setup-uv@v10` (pinned to a commit).

## GitHub Pages deployment

Pages is configured under **Settings → Pages → Deploy from a branch** with
branch **data** and folder **/ (root)**.

1. Confirm `data` contains the complete root-level snapshot.
2. Wait for deployment and verify <https://data.nthusa.tw/>.
3. Verify `/buses.json`, `/courses/latest.json`, `/announcements.json`, and
   `/file_details.json`.
4. Verify NTHU-Data-API cache refresh behavior.
5. Wait for at least one scheduled crawl and confirm another normal commit can
   be pushed to `data`.

If repository rules later protect `data`, GitHub Actions must be permitted to
push without weakening unrelated protections.

## Rollback

If a published snapshot fails verification, pause publishing and restore a
known-good snapshot from `data` history as a new commit on `data`. Keep Pages
pointing at `data` / root, fix the crawler or publisher on `main`, and resume
publishing after verification. The legacy `gh-pages` and archive branches are
no longer available as remote rollback targets.

Do not restore old ancestry to the cleaned `main` branch.
