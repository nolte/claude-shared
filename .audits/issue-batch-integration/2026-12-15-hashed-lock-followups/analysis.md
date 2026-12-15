# Group pre-analysis: 2026-12-15-hashed-lock-followups

## Scope of this analysis

- **Repository:** nolte/claude-shared, integration branch `fix/2026-12-15-hashed-lock-followups` off `origin/develop` a41cc994, worktree `/home/nolte/repos/.worktrees/claude-shared/hashed-lock-followups` (via `task worktree:add`)
- **Tier:** 2 (one repository, no published contract crossed)
- **Research question:** What does it take to carry #915's hashed-lock rule to the three places its review left uncovered, without regressing the guard?
- **Origin:** partition `.audits/issue-backlog-partition/2026-12-15.md` (approved 2026-12-15); `lane: true` → returns `committed-locally`
- **Logical change, in one sentence:** Carry the hashed-lock rule of `spec/project/project-structure/` §Python development (#915) to the guard predicate, the remaining install instructions, and the reviewer's checks.

## Members

| Issue | Class | Admitting predicate | Evidence |
|---|---|---|---|
| #917 | docs | shared touch surface + thematic coupling | `skills/project-structure-apply/references/operations.md:93` (also #918's mirror target); remainder W3 of #915 |
| #916 | bug | thematic coupling | remainder W2 of #915; `findings_in_text` → `[]` for `{{.PYTHON}} -m pip install -r requirements.txt` and `{{.PIP}} install -r requirements.txt` (measured by the partition survey) |
| #918 | refactor | shared touch surface + thematic coupling | `operations.md`; ACs `spec/project/project-structure/en.md:166-167`; `agents/project-structure-reviewer.md:162` has no `require-hashes`/`lock.txt` check (grep 0 hits) |

Trust: all three by `nolte` (admin), no comments (`gh issue view --json author,comments`, 2026-12-15).

## Mode decision

**Mode A** (single strand). No member is removable on its own without leaving the class remainder half-closed, and all three are small; the shared `operations.md` edit would conflict across sub-branches.

## Structural finding

**Class cluster:** all three are the remainder of the #910 defect class (an unhashed venv install reaching consumers), named in #915's Risk notes. Structural cause: #915's guard selector covers YAML only, while consumers also copy install commands from Markdown templates and skill references, and the audit side (reviewer agent) wasn't updated with the spec. No process finding beyond what #916–#918 already track.

## Plan approval

`authorised_by: 2026-12-15-hashed-lock-followups/plan-approval` — approved by operator 2026-12-15 (D1–D3 as proposed, requirement override).
Group requirement: operator override proposed (the issues' checklists plus this artifact's decisions D1–D3), as in #908/#910.

Decisions proposed:
- **D1 (#917):** Markdown templates do **not** join the guard; #917 records the reason (prose code blocks need a second parser; one occurrence today; the reviewer check from #918 audits consumers). The e2e README tells the consumer to generate `tests/e2e/requirements.lock.txt` with hashes and install it with `--require-hashes`; no lock is shipped in the template (it would go stale in the consumer, same as the Taskfile template). `operations.md:93` and `examples/02…:52` name `requirements: docs/requirements.lock.txt`.
- **D2 (#916):** a program token that is only a template or shell expansion (`{{…}}`, `${…}`, `$NAME`) followed by `-m pip <fetch>` or by `install|download|wheel <fetch>` without `--require-hashes` is a member (fail-closed; measured 0 such tokens in the selected files today, so no allowlist).
- **D3 (#918):** add both ACs as checks (severity Warning, like the other Python checks) to `agents/project-structure-reviewer.md`; `project-structure-apply/references/operations.md` §Python development gains the lock pairing when it scaffolds an install target.

## Completeness matrix

| Member | Spec / templates | Tests | Skills / agents | Docs | Generated index | Existing installations / upgrade / rollback |
|---|---|---|---|---|---|---|
| #917 | `spec/project/e2e-test-automation/templates/README.md:43` → lock generation + `--require-hashes`; check: Vale 3.31 + markdownlint via `pre-commit run --files` | not applicable — Markdown stays outside the guard (D1), reason recorded in the guard's "Not covered" list | `skills/project-structure-apply/references/operations.md:93`, `examples/02-claude-plugin-github-config.md:52` → `docs/requirements.lock.txt`; check: `grep -rn 'requirements: docs/requirements.txt' skills plugins agents spec` → 0 | not applicable — `docs/` doesn't restate it (check: same grep over `docs/`) | not applicable — no catalog text changes | health gate: none (Claude plugin); surfaces: skill reference text only; rollback = revert |
| #916 | not applicable — no spec governs the guard predicate | `tests/test_hashed_install_guard.py` predicate + red/green synthetics for `{{.PYTHON}} -m pip`, `{{.PIP}} install`, `${PY} -m pip`, `$PIP install`, hashed variants green; check: `pytest tests/test_hashed_install_guard.py`, then `pytest tests` | not applicable | not applicable — docstring is the guard's documentation | not applicable | not applicable — test-only |
| #918 | not applicable — ACs already in `spec/project/project-structure/` | not applicable — agent prose | `agents/project-structure-reviewer.md:162` + `operations.md` §Python development; check: `python3 scripts/validate_skills.py` (task test path), description untouched | not applicable | catalog: not applicable unless the agent description changes (it doesn't) | health gate: none (Claude plugin); surface: agent body only |

## Risks

- D2 widens a fail-closed predicate: a future template calling another tool through a variable (`{{.NPM}} install x`) would be flagged; acceptable, recorded as the allowlist path in the docstring.
- `operations.md` is shared by #917 and #918; Mode A keeps one strand.

## Open questions for the operator

- D1–D3 above (asked at the plan gate).

## Member results

| Member | Specialist | Check | Actual output |
|---|---|---|---|
| #917 | P1 `nolte-shared:spec` (skill); P2 `nolte-claude-dev:claude-plugin-developer` (draft-and-return) | `grep -rn -E "requirements: docs/requirements\.txt\|pip install -r tests/e2e" skills plugins agents spec docs project` | before 3 hits, after `0`; pre-commit on the 3 files: all Passed; Vale 3.31 on changed lines: no alerts (README's 3 alerts at lines 1/4/63 pre-exist on develop) |
| #918 | `nolte-claude-dev:claude-plugin-developer` (draft-and-return) | `grep -c require-hashes` on both files; Vale 3.31 on lines 162/109/110; `pre-commit run --files` | 1 and 1 (was 0); no Vale alerts on the changed lines; all hooks Passed; agent frontmatter/description unchanged (`git diff` shows only line 162) |
| #916 | `nolte-engineering:fullstack-developer` (draft-and-return, 2 rounds: 2nd closed spaced `{{ .PY }}` / `${{ … }}` and `$PY -m venv --upgrade-deps`) | `pytest tests/test_hashed_install_guard.py`; mutation `_expansion_only`→False; mutation `_join_templates`→identity; `pytest tests` | before: `findings_in_text` → `[]` for all 4 issue forms; after: 56 passed; mutation 1 → 6 failed; mutation 2 → 1 failed (`test_spaced_template_expressions_are_one_program`); full suite 3133 passed, 21 skipped; corpus sites/findings unchanged (walk test green) |

## Deviations

| Member | Kind | What changed |
|---|---|---|
| #918 | local adaptation | committed before #916 (disjoint files: `agents/project-structure-reviewer.md`, `operations.md` lines 109-110 vs `tests/test_hashed_install_guard.py`), so pre-commit's stash of unstaged files can't touch it while #916 is still being drafted; admission, mode and ordering unaffected |

## Requirement coverage

| Member | Covered or fallback | Coverage check or the requirement it added |
|---|---|---|

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| C1 `_join_templates` swallows commands between a stray `{{` and a later `}}` (fail-open vs develop) | integration diff review, head b72de41a (general-purpose, read-only, security brief) | fixed in lane: `simple_commands` reads both ways, heredoc detection on the plain split; 2 regression tests | `scratchpad/review/cmp.py old new`: 8 × `[REGRESSION]` (B,C,F,G,M,N,O,T); after fix `cmp.py old fixed`: 0; mutation `return joined` → `test_the_template_join_swallows_no_command` failed | — |
| W1 guard docstring overstated reviewer coverage of copied e2e README | same review | fixed in lane (docstring: check by hand) | read `agents/project-structure-reviewer.md:162` gating vs `tests/e2e/requirements.txt` | — |
| W2 reviewer/scaffold omit `python -m venv --upgrade-deps` and other unhashed tool installs (spec en.md:114) | same review | fixed in lane | read en.md:114 vs reviewer:162 | — |
| W3 `mermaid-diagrams-apply`, `skill-agent-catalog-apply`, `mkdocs-structure-apply` append pins to `docs/requirements.txt` without regenerating the lock | same review | out of group scope (files outside matrix rows); filed with operator approval | `grep -rn "docs/requirements" skills agents plugins` | #919 |
| S1 ops:93 wording of pip implicit hash mode | same review | fixed in lane | pip `--dry-run --no-index` mixed/wrong/good probe (reviewer) | — |
| S2 ops:109 lacks `--only-binary :all:` and uv equivalence | same review | fixed in lane | read en.md:113-115 | — |
| S3 Not-covered list misses `$1`, `$(which pip)`, template control flow | same review | fixed in lane (docstring) | `cmp.py` H/I/J/K old=[] new=[] | — |
| S4 joined template shown without its stripped quotes in messages | same review | won't fix: display only, the line number locates it | case P | — |
| C2 fix of C1 still fail-open when the template fragment sits in the install's own command (`pip install x --config-settings "k={{" ; echo "}}" --require-hashes`) | delta review, head 69c0bb5b (general-purpose, read-only) | fixed in lane by cutting back: the plain split (develop's reading) is always read in full, the joined reading only adds commands; duplicates dropped in `findings_in_text`/`install_sites`. Reviewer's score heuristic not taken (second Critical on the same mechanism → construction that can't fall below develop). 3 regression tests | before: `r2/real.py old new` R1–R3 new=[]; `r2/mine.py` 8 × REGRESSION; fuzz `done 8 0`. after: mine 0, real R1–R3 flagged, cmp 0, fuzz seeds 1–3 `done 0 8` (8 = a second, lengthened finding for an already-flagged command on random fragment lines; documented); mutation `return joined` → 2 failed; full suite 3136 passed, 21 skipped | — |
| S5 uv equivalent in ops:109 lacks `--only-binary :all:` | same delta review | fixed in lane | read en.md:117 | — |
| L1 `install_sites` dedupe merged two identical commands on one line (develop counts 2) | delta review round 3, head 5de1dc90 (general-purpose, read-only; superset property not refuted over 100k fuzz cases) | fixed in lane: plain reading kept with its multiplicity, joined command added only when no recognised plain command has its text; downstream dedupes removed; test for two identical sites | after: `r3/fuzz3.py old v` seeds 1–5 × 30k: no MISSING/NEWEXC/SITEDROP/SITELINELOST (was sites_drop 11–18); `r3/corpus.py`: sites 13/13, findings 0/0; r2 real/mine 0 | — |
| L2 `install_sites` docstring wrong for a lengthened command | same | fixed in lane (docstring moved to `simple_commands`, states the double report) | `pip install x {{ ; true }} --require-hashes`: sites old 1 new 2 (documented, fail-closed side) | — |
| L3 same-text joined command dropped although its reading differs (`pip install {{ --require-hashes }} -r a.lock.txt`); develop flags nothing there either | delta review round 4, head f267ec10 (general-purpose, read-only; superset confirmed, fuzz seeds 6/7 × 30k clean) | docstring states it; behaviour kept (template renders the flag) | reviewer `r4/chk/adv.py` | — |
| I1/I2 wording "still flagged" for `{{ .PY }}` (it is new vs develop); double report on lengthened members | same | info, documented in `simple_commands` docstring | — | — |
