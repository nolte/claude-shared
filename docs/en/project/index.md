---
title: Project
audience: [maintainer]
content_mode: meta
track: developer-docs
last_updated: 2026-05-28
---

# Project

This section orients you around the `project/` planning tree (mission, goals, roadmap, sprints, features) and the planning-suite skills that operationalise it.

The planning suite bundles skills and one agent that operationalise the `mission`, `roadmap`, `sprint`, `feature`, and `release-artifact` specs in an adopting repository. This page shows the typical order in which the skills are invoked and maps each skill to the artefact it writes.

The planning cadence itself ships as its own plugin, `nolte-planning`, installed on top of `nolte-shared`: the mission, roadmap, feature, and sprint skills below are called as `/nolte-planning:<name>`. The supporting skills this page also references (`audience-identify` upstream, `release-notes-curate` and `release-publish-trigger` downstream) stay in `nolte-shared` and keep the `/nolte-shared:<name>` prefix. Adoption is voluntary—a repository without a `project/` directory doesn't install the plugin at all, and so carries none of its weight.

**Lifecycle overview**

In what order are the planning-suite skills invoked, and which artefact does each one write?

<!-- diagram-source: user-described—Planning suite skills mapped to their lifecycle stage plus the artefact each writes -->
```mermaid
flowchart TB
    subgraph foundation["Foundation (one-time)"]
        ai["audience-identify"] --> aud["AUDIENCES.md"]
        aud --> ri["roadmap-init"]
        ri --> goals["project/goals.md"]
        ri --> rmap["project/roadmap.md"]
    end

    subgraph mission["Mission (when an MVP is defined)"]
        md["mission-define"] --> mfile["project/mission.md"]
        mr["mission-revise"] -. lifecycle flips .-> mfile
    end

    subgraph cycle["Per-sprint cycle"]
        rp["roadmap-plan"]
        fd["feature-decompose"]
        fcr(["feature-consistency-reviewer"])
        sp["sprint-plan"]
        se["sprint-execute"]
        sr["sprint-review"]

        rp --> fd
        fd -. dispatches .-> fcr
        fd --> ffiles["project/features/"]
        ffiles --> sp
        sp --> sfiles["project/sprints/"]
        sfiles --> se
        se --> sr
    end

    aud --> md
    goals --> md
    rmap --> rp
```

The stadium shape (`feature-consistency-reviewer`) marks the only agent in the suite; every rectangle is a skill or an on-disk artefact. Dashed edges mark dispatch or lifecycle relationships; solid edges mark write operations.

## Skill-to-stage map

| Stage | Skill | Writes / reads | Governing spec |
|---|---|---|---|
| Foundation | `audience-identify` | writes the audience artefact (typically `AUDIENCES.md`) | `audience-identification` |
| Foundation | `roadmap-init` | writes `project/roadmap.md` and `project/goals.md` | `roadmap` |
| Mission | `mission-define` | first-writes `project/mission.md`, sets `mvp_status: defining` | `mission` |
| Mission | `mission-revise` | edits `project/mission.md`, flips `mvp_status` (with stabilisation gate) | `mission` |
| Per-sprint cycle | `roadmap-refine` | enforces the detail-level invariant; emits violations | `roadmap` |
| Per-sprint cycle | `roadmap-plan` | adds items, promotes detail, flips `mvp` | `roadmap`, `mission` |
| Per-sprint cycle | `feature-decompose` | writes `project/features/<slug>.md`; dispatches `feature-consistency-reviewer` | `feature` |
| Per-sprint cycle | `sprint-plan` | writes `project/sprints/<NNNN>-<slug>.md` with `status: planned`; clears or re-targets `target_sprint` after a sprint is closed or cancelled | `sprint`, `roadmap` |
| Per-sprint cycle | `sprint-execute` | promotes `planned → active`, drives feature transitions, writes `last_commit` | `sprint`, `feature` |
| Per-sprint cycle | `sprint-review` | promotes `active → review → closed` with artefact validation | `sprint`, `release-artifact` |

## The agent: `feature-consistency-reviewer`

Invoked exclusively by `feature-decompose`, never directly by the operator. Read-only tools (`Read`, `Grep`, `Glob`, `Bash`); produces a structured findings list that the parent skill writes into the feature's `consistency_check` frontmatter and `## Consistency notes` section. The feature's `draft → ready` gate stays closed while any `overlap` or `duplication` finding remains unresolved.

## Optional release chain during sprint review

While a sprint is in `review`, `sprint-review` may optionally chain into two existing skills (operator-opt-in, never automatic):

- `release-notes-curate`: augments the open `release-drafter` draft with project-type-specific sections.
- `release-publish-trigger`: validates the pre-publish gates and dispatches `release-publish.yml` via `gh workflow run`.

The publish comes first, then the validation of the published artefact, then `closed`. When a check fails and a source change can fix it, the sprint goes back to `active`.

In a project that publishes via `release-publish.yml`, the chain decision (chained or skipped) **MUST** be recorded verbatim in `## Review notes` regardless of which way it falls.

## When adoption pays off

The suite earns its weight once a hobby project ships more than a handful of releases. From that point on, the question of why the work is being done deserves a formal answer. A repository that's purely a library or a tool with no clearly identified user audience treats audience identification and the mission statement as overhead. The specs explicitly permit that absence.

Adoption typically begins like this:

1. Run `audience-identify`, commit the artefact.
2. Run `roadmap-init`, populate `goals.md` and `roadmap.md`.
3. Only when a clear deliverable emerges for a concrete audience: invoke `mission-define`.
4. Per sprint thereafter, only the three sprint skills (`sprint-plan` → `sprint-execute` → `sprint-review`), plus `feature-decompose` as needed.

`roadmap-refine` and `roadmap-plan` are invoked on demand, not every sprint.
