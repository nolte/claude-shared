# Eval scenario 03 — Multi-language monorepo (Python + TypeScript)

## Input prompt

> Make sure CI will pass — run all checks across the repo.

## Input files

Repository root layout:

```
./
├── backend/
│   ├── pyproject.toml          # [tool.ruff], [tool.mypy], pytest config
│   ├── poetry.lock
│   ├── src/api/__init__.py
│   └── tests/test_api.py
├── frontend/
│   ├── package.json            # "scripts": { "lint": "eslint .", "test": "vitest run" }
│   ├── pnpm-lock.yaml
│   ├── tsconfig.json
│   └── src/index.ts
└── README.md
```

There is **no** root-level `Taskfile.yml` and **no** root-level manifest. Two subroots each carry their own manifest: `backend/` (Python, poetry) and `frontend/` (TypeScript, pnpm).

## Expected behaviour

1. Skip Step 1 (no `Taskfile.yml`) and run a per-subroot detection pass per Step 2 ("For monorepos, run a detection pass per subroot with a manifest, then fan out parallel runs").
2. Detect tooling per stack:
   - **backend/** — Python via `pyproject.toml` + `poetry.lock` (so use `poetry` if a wrapper is needed): `ruff check .` (lint), `mypy .` (typecheck — `[tool.mypy]` is configured), `pytest -q` (tests). Run from inside `backend/`.
   - **frontend/** — Node via `package.json` + `pnpm-lock.yaml` (so use `pnpm`): `pnpm lint` (lint, declared script), `tsc --noEmit` (typecheck — `tsconfig.json` exists), `pnpm test -- --run` (vitest, declared `test` script). Run from inside `frontend/`.
3. Issue **all six** commands as a single parallel batch (Hard rule: parallel by default). Each command terminated with `; echo "EXIT:$?"`. Honour the per-category timeouts (lint 2 min, typecheck 5 min, tests 10 min) per check, not per stack.
4. Tabulate **one row per category** and aggregate both stacks in it. A category fails when either stack fails; the Runner column lists each exact command with the directory it ran in, and the Details column shows which stack failed:

   ```
   | Check     | Status | Runner                                                   | Details                                                                         |
   |-----------|--------|----------------------------------------------------------|---------------------------------------------------------------------------------|
   | Lint      | pass   | `ruff check .` (backend/); `pnpm lint` (frontend/)       | backend: 0 errors, 0 warnings (exit 0); frontend: 0 errors, 2 warnings (exit 0) |
   | Typecheck | fail   | `mypy .` (backend/); `tsc --noEmit` (frontend/)          | backend: 3 type errors (exit 1); frontend: 0 type errors (exit 0)               |
   | Tests     | fail   | `pytest -q` (backend/); `pnpm test -- --run` (frontend/) | backend: 24/24 passed (exit 0); frontend: 41/43 passed, 2 failed (exit 1)       |
   ```

   No `Stack` column and no row per stack: the output contract has four columns and one row per category.

5. Below the table, append ≤10-line excerpts grouped per failing check and stack (Typecheck in `backend/` and Tests in `frontend/` here). Each excerpt fenced in a code block.
6. Emit the red one-line summary naming the failed checks (Step 6): `Quality gate failed — Typecheck (backend/) and Tests (frontend/) are red; see excerpts below.`
7. Do **not** apply any project-local lint ignores the skill guessed at (Hard rule). Do **not** retry timeouts. Do **not** auto-fix.
8. If the caller had supplied a **subroot filter** ("only run frontend"), the skill would have scoped the parallel batch to the three `frontend/` checks and tabulated the same three category rows with only the `frontend/` results.
