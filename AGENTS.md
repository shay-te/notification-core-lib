# AGENTS Notes — notification-core-lib

## This library is built on core-lib — follow its rulebook

`notification-core-lib` is a `*-core-lib`: it follows the shared core-lib architecture
(`data → data_access → service`), conventions, and scaffolding. Those rules are
**not** repeated here — they live in the `core-lib` package, so there is exactly
one source of truth:

| Read | For |
|---|---|
| `core-lib/AGENTS.md` | **Read first.** The AGNOSTIC principles, then the canonical recipe (§0–§17): naming, folder tree, config, entities, DataAccess, services, composition root, observers, jobs, migrations, tests, build order, things to avoid, final checklist. |
| `core-lib/skills/` | Copy-paste scaffolding templates, one per core-lib part. |

Find them in the `core-lib` checkout beside this repo (`../core-lib/`) or in the
installed `core-lib` package.

## MANDATORY — load the matching skill before you write code

**Before you create or modify any part below, first load the matching core-lib
skill** (open and follow it). This is a hard rule, not a suggestion: match the
row and load the skill *before* writing code. Never write core-lib code from
memory when a matching skill exists. If more than one row matches (e.g. a new
entity that also needs a migration), load all that apply.

| If you are about to… | You MUST first load |
|---|---|
| add or change an entity / table / model / column / nested enum | [`core-lib-entity`](../core-lib/skills/core-lib-entity/SKILL.md) |
| add or change a DataAccess / DAO / repository / query / get_by / list | [`core-lib-data-access`](../core-lib/skills/core-lib-data-access/SKILL.md) |
| add or change a Service / business logic / public method / caching | [`core-lib-service`](../core-lib/skills/core-lib-service/SKILL.md) |
| add or change an external client / provider / SDK / connection factory | [`core-lib-connection`](../core-lib/skills/core-lib-connection/SKILL.md) |
| add a migration / alter / create / drop a table, column, index, constraint | [`core-lib-migration`](../core-lib/skills/core-lib-migration/SKILL.md) |
| add / fix / restructure tests or raise coverage | [`core-lib-tests`](../core-lib/skills/core-lib-tests/SKILL.md) |

## This library is AGNOSTIC

Like every core-lib, this package must know **nothing** about the host
application that consumes it — no brand, no host env-var names, no
host-specific text, in source, tests, comments, docstrings, field names, or
fixtures. Anything host-specific is *injected* as a parameter with a safe
neutral default. The full rule is the "this library is AGNOSTIC" block in
`core-lib/AGENTS.md`.

## notification-core-lib-specific notes

- **Read state is one marker per user, not a flag per notification.** `user_notification` holds the newest
  notification id the user read; `read(user_id, notification_id)` only moves it forward, so reading the newest
  notification reads every older one. `all` marks a row `is_read` when its id is at or below the marker, and
  `get_unread_count` counts the rows above it, unfiltered by `all`'s title and `meta_data` filters. A user with no
  marker reads every row as read and has no unread ones. The marker is not per project: reading in one project marks
  the older notifications of the user's other projects read too.
- `get_unread_count` is uncached: a new notification changes the count of every user of its project, which no
  invalidation can reach.
- The title filter of `all` / `get_count`: each word of `title` is in a value (never a key) of `meta_data[TITLE_PARAMS_KEY]`
  or in the title: the stored one with `titles=None`, else one of `titles[word]`. A host whose titles are translation
  keys sends `titles` as `{word: the keys whose wording holds it}`.

## Helper map

No `helpers.py` or `*_helper.py` yet. The constants other modules import live in `constants/core_lib_constants.py`:

- `CACHE` — the cache handler name every `@Cache` here uses.
- `NOTIFICATION_CORE_LIB_NAME` — the observer name `@Observe` fires `EVENT_NOTIFICATION_CREATED` under.
- `DEFAULT_PROJECT_ID` — the project a call names when it names none.
- `PER_PAGE_NOTIFICATIONS` — the rows one `all` page holds (`start_row` pages it).
- `TITLE_PARAMS_KEY` — the `meta_data` key holding the values a title is filled with; the `title` filter searches them.

_Anything generic — a rule every core-lib should follow — belongs in
`core-lib/AGENTS.md` instead, so every core-lib inherits it. If you catch
yourself re-explaining the same thing in a prompt, that is the signal to add it
there._
