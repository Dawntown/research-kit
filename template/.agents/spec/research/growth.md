# Knowledge, Wiki, and Scaling

## Rule 13. Wiki

Wiki access is opt-in and limited to the user's requested operation.

- Read or search wiki content only when the user explicitly requests it, within the requested scope. Do not check for missing pages automatically.
- Write to the wiki only when the user explicitly invokes a `wiki-*` skill for writing. Naming a skill in policy discussion, approving an entity list, completing research or using an API does not invoke a skill or authorize wiki access.
- Read and write permissions are separate: a read skill never authorizes writing, and write authorization does not itself authorize reading. If an invoked skill requires reads outside the authorized scope, state the missing read scope and obtain explicit authorization before reading.
- For authorized writes, follow the invoked skill's format and include references checked as in rule 9 ([writing.md](writing.md)). Its page format and length are managed by that skill; rule 12 ([writing.md](writing.md)) does not apply.
- Repo files refer to entities by wiki page title, never by vault path. Wiki pages hold general knowledge only; experiment-specific records stay in `result.md`.

## Rule 14. Growth

- List every idea or candidate proposal with its status: `grep -m1 '^Status:' ideas/*/idea.md` and `grep -m1 '^Status:' proposals/*/proposal.md`. Keep no separate index (an optional `proposals/README.md` is allowed only for side-by-side comparison and shared notation across sibling candidate directions).
- When a proposal is promoted into an experiment track, mark it `Status: promoted -> ideas/<slug>` in `proposal.md` and set `Origin: proposals/<slug>/proposal.md` in `ideas/<slug>/idea.md`.
- When `ideas/` passes about 15 folders, move stopped and verified ideas to `ideas/_archive/`; move inactive proposals to `proposals/_archive/`.
- Shared code is eligible for promotion to a top-level `lib/` only when a second idea needs it. Promote or extract functions into shared code only when the user explicitly requests it; otherwise, only tell the user which functions may be reusable and keep them in their current location.
- After an idea is stopped or verified, ask whether a rule in this spec should change.
