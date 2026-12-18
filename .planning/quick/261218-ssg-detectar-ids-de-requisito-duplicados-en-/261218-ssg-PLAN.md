---
phase: quick-261218-ssg
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - tests/test_spec.py
  - scripts/sdd/validate_spec.py
autonomous: true
requirements: [RNF-04]

must_haves:
  truths:
    - "validate_spec.check_traceability reports '<ID>: el ID se repite en spec.md (N veces)' once for every requirement ID that appears in two or more spec.md rows, sorted by ID and listed before the other traceability errors (per D-05)"
    - "Run against the spec.md, tasks.md and solution.yml of commit 692b4b8, check_traceability now returns exactly ['RNF-05: el ID se repite en spec.md (2 veces)']; the old code returned [] there, which is the bug being closed"
    - "The new test test_duplicate_requirement_id_is_rejected failed before the implementation (full suite: 1 failed, 12 passed) and passes after it (13 passed) (per D-03)"
    - "validate_spec.py exits 0 on the real repository, the public function signatures and the run_checks headings are unchanged, and the existing 12 tests still pass (per D-01, D-03)"
    - "Only scripts/sdd/validate_spec.py and tests/test_spec.py changed, in one commit, LF endings kept; nothing deployed or pushed (per D-01, D-02, D-04)"
  artifacts:
    - path: "scripts/sdd/validate_spec.py"
      provides: "Duplicate requirement-ID check inside check_traceability"
      contains: "el ID se repite en spec.md"
    - path: "tests/test_spec.py"
      provides: "Unit test for the duplicate-ID error"
      contains: "def test_duplicate_requirement_id_is_rejected(tmp_path):"
  key_links:
    - from: "tests/test_spec.py"
      to: "scripts/sdd/validate_spec.py"
      via: "test calls validate_spec.check_traceability(spec_text, tasks_text, SOLUTION, tmp_path) and asserts the exact error list"
      pattern: "check_traceability\\(\"\\| RF-01 \\| x \\|\\\\n\\| RF-01 \\| y \\|\""
    - from: "scripts/sdd/validate_spec.py"
      to: "specs/001-ventas-contoso/spec.md"
      via: "run_checks passes spec.md to check_traceability under the heading 'Trazabilidad requisito → tarea → artefacto'; the duplicate count uses the same row regex as the defined set"
      pattern: "Counter\\(ids\\)"
    - from: ".github/workflows/validate.yml"
      to: "scripts/sdd/validate_spec.py"
      via: "CI runs the gate on every PR (and deploy-test.yml before publishing), so a duplicate ID now blocks the pipeline instead of passing silently"
      pattern: "python scripts/sdd/validate_spec.py"
---

<objective>
Make the validation gate reject a requirement ID that is defined more than once in `specs/001-ventas-contoso/spec.md`.

Why: `check_traceability` reduces the spec IDs to a set, so a repeated ID collapses into one and counts as "covered" by the tasks of the other requirement. Commit 692b4b8 did exactly that: it reused `RNF-05` for a new requirement with no implementation, and the gate passed. Quick task 261218-sdx renumbered that row to RNF-06 by hand. This task closes the hole in the gate itself. Requirement traced: RNF-04 (no change reaches `test` without validation), through T05 in tasks.md, which already points at `scripts/sdd/validate_spec.py`. No spec, tasks or solution change is needed.

Locked decisions (from the user and orchestrator; do not revisit):
- **D-01:** Files in scope: `scripts/sdd/validate_spec.py` and `tests/test_spec.py` ONLY. Do not touch `specs/` (spec.md, tasks.md, solution.yml) or any other file. The public functions keep their signatures (`check_traceability(spec, tasks, solution, root=ROOT)` and the others), so the existing tests keep passing unchanged.
- **D-02:** No deployment of any kind. Do not run deploy.py, smoke_test.py, terraform, fab or any GitHub workflow, not even with `--dry-run`. Do not push.
- **D-03:** Done = the new test fails before the implementation (red shown) AND `.venv/Scripts/python scripts/sdd/validate_spec.py` exits 0 on the real repo AND `.venv/Scripts/python -m pytest -q` reports 13 passed.
- **D-04:** One commit containing both files (test + implementation). Spanish imperative subject "Rechazar IDs de requisito duplicados en la puerta de validación", trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, no `[GSD]` prefix (ignore `gsd.commit_prefix` in .planning/config.json). Files are LF and stay LF (system git has core.autocrlf=true).

Planner discretion (choices made, documented here):
- **D-05 (message and placement):** the error string is `"<ID>: el ID se repite en spec.md (<N> veces)"`, following the existing `"<ID>: <mensaje>"` Spanish format. N is always 2 or more, so "veces" is always plural. One error per duplicated ID, sorted by ID, at the start of the traceability error list. Duplicates stay under the existing heading "Trazabilidad requisito → tarea → artefacto" (they break the requirement → task mapping); no new heading. Only the `check_traceability` docstring changes. The module docstring is generic and stays as it is.
- **D-06 (task numbers left out):** duplicate task numbers (`T\d{2}`) in tasks.md are NOT checked. Task numbers do not feed requirement coverage: coverage comes from the IDs inside the parentheses. So a repeated task number cannot hide an uncovered requirement; at worst an artifact error message is ambiguous. The fix is not clearly valuable and the request is about requirement IDs. Report this choice in the SUMMARY.

Output: one new test (red, then green), 1 added import line, and 3 changed lines in `check_traceability`, all in a single commit.
</objective>

<execution_context>
@.claude/gsd-core/workflows/execute-plan.md
@.claude/gsd-core/templates/summary.md
</execution_context>

<context>
@.planning/STATE.md
@scripts/sdd/validate_spec.py
@tests/test_spec.py

<interfaces>
Facts the executor needs. The planner already checked these and dry-ran both tasks on an LF copy of HEAD with the repo's .venv; do not re-derive them:

- Branch `demo/rf-05`, HEAD f34f707, clean tree, not pushed. Base for the diff checks: f34f707. The orchestrator may add `.planning` commits on top; the scope checks exclude `.planning`.
- Both target files are LF in the index and the working tree (`git ls-files --eol` reports `i/lf w/lf`) and end with a trailing newline. Keep both.
- Baseline: pytest = 12 passed (9 in tests/test_spec.py, 3 in tests/test_repo_structure.py); validate_spec.py exits 0. No ruff, flake8 or isort config exists. Long lines (up to about 130 characters) are already normal in both files.
- validate_spec.py today: the stdlib imports are lines 8-11 (`import json`, `import re`, `import sys`, `from pathlib import Path`), then line 13 `import yaml`. Line 23 is the signature `def check_traceability(spec: str, tasks: str, solution: dict, root: Path = ROOT) -> list[str]:`. Line 24 is the docstring "Todo requisito tiene tarea, y toda tarea apunta a un artefacto que existe.", line 25 is `errors = []`, and line 26 is `defined = set(re.findall(rf"^\| ({REQUIREMENT}) \|", spec, re.MULTILINE))`. The rest of the function uses `defined` as a set (`defined - covered`, `... - defined`); that stays.
- tests/test_spec.py: traceability tests are `test_requirement_without_task_is_rejected` (lines 32-35) and `test_task_without_artifact_is_rejected` (lines 38-40). The tasks-text literal to copy is `"- [x] T01 (RF-01): x → \`a.tf\`"` from line 34; the arrow is U+2192 and the validator regex matches it literally. `SOLUTION["items"]` declares only RF-01.
- Dry-run results (same venv): RED, the full suite printed "1 failed, 12 passed". The failure is an AssertionError whose diff includes `Right contains one more item: 'RF-01: el ID se repite en spec.md (2 veces)'`. GREEN printed "13 passed" and validate_spec.py exited 0. `git diff --numstat` for validate_spec.py was 5 insertions, 3 deletions. Run against 692b4b8's spec/tasks/solution, the new check_traceability returned `['RNF-05: el ID se repite en spec.md (2 veces)']`. With two duplicates (RF-01 twice, RNF-02 three times), the duplicate errors come first, RF-01 before RNF-02 (plain string sort), then the usual "sin tarea" errors.
- Running pytest or importing validate_spec creates `__pycache__/` and `.pytest_cache/`; both are gitignored. A one-off `python -c` that imports validate_spec from the repo root must first insert `scripts/sdd` into sys.path, because the module does `from contract import ...`.
- CI: `.github/workflows/validate.yml` (PRs) and `deploy-test.yml` (before publishing) both run `python scripts/sdd/validate_spec.py`. Nothing runs on a local commit.
</interfaces>
</context>

<tasks>

<task type="auto" tdd="true">
  <name>Task 1 (RED): Add the failing duplicate-ID test</name>
  <files>tests/test_spec.py</files>
  <read_first>
    - tests/test_spec.py (lines 32-40: the two traceability tests to mirror and sit next to)
  </read_first>
  <behavior>
    - Spec text with two rows `| RF-01 | x |` and `| RF-01 | y |`, both covered by task T01 whose artifact exists: check_traceability returns exactly ["RF-01: el ID se repite en spec.md (2 veces)"] and nothing else (no "sin tarea" error, no "no está en spec.md" error, no artifact error). That isolates the new behavior.
    - Before Task 2 the function returns [] for that input, so this test must fail with an AssertionError, not an import or collection error.
  </behavior>
  <action>
1. Per D-01, edit only tests/test_spec.py. Insert a new test function directly after `test_task_without_artifact_is_rejected` and before `test_undeclared_item_is_rejected`, with two blank lines on each side (PEP 8, same as the rest of the file). It mirrors `test_requirement_without_task_is_rejected`:
   - Signature: `def test_duplicate_requirement_id_is_rejected(tmp_path):`
   - First line: touch `tmp_path / "a.tf"`, so T01's artifact exists.
   - Second line: `errors = validate_spec.check_traceability(...)`. The spec argument is the Python string literal containing `| RF-01 | x |`, an escaped newline `\n`, and `| RF-01 | y |`. Both rows use the same ID, and the second description cell differs only to look realistic. The tasks argument is the exact literal copied from line 34 (T01 covering RF-01, arrow, backticked a.tf). Then SOLUTION, then tmp_path.
   - Third line: assert that errors equals a one-element list holding exactly the string `RF-01: el ID se repite en spec.md (2 veces)` (message per D-05).
   Keep LF line endings and the trailing newline. Do not change any other test.

2. Prove RED by running the verify command. The full suite must print "1 failed, 12 passed". The failing node must be the new test, and the failure must be the assertion diff ("Right contains one more item: 'RF-01: el ID se repite en spec.md (2 veces)'"), which shows the function returned [] (today's set-based code). scripts/sdd/validate_spec.py must still be unmodified at this point. Save the last lines of the pytest output for the SUMMARY (the red evidence D-03 requires).

3. Do NOT commit. The suite is red on purpose, and per D-04 the test is committed together with the implementation in Task 2, so no commit on the branch leaves pytest failing. If the execute workflow wants a commit per task, record this deviation in the SUMMARY.
  </action>
  <verify>
    <automated>out="$(.venv/Scripts/python -m pytest -q 2>&1)"; echo "$out" | tail -n 3; git diff --quiet -- scripts/sdd/validate_spec.py && test "$(echo "$out" | tail -n 1 | cut -d' ' -f1-4)" = "1 failed, 12 passed" && echo "$out" | grep -q '^FAILED tests/test_spec.py::test_duplicate_requirement_id_is_rejected' && echo "$out" | grep -qF "Right contains one more item: 'RF-01: el ID se repite en spec.md (2 veces)'" && test "$(grep -c '^def test_duplicate_requirement_id_is_rejected(tmp_path):$' tests/test_spec.py)" = "1" && test "$(git diff --numstat -- tests/test_spec.py | cut -f2)" = "0" && test "$(git ls-files --eol tests/test_spec.py | grep -c 'w/lf')" = "1" && echo "RED OK"</automated>
  </verify>
  <done>
    - tests/test_spec.py has test_duplicate_requirement_id_is_rejected between the artifact test and the undeclared-item test; only insertions, LF kept.
    - The full suite reports "1 failed, 12 passed"; the failure is the new test's assertion (the function returned []), and validate_spec.py is untouched.
    - Red output saved for the SUMMARY; nothing committed.
  </done>
</task>

<task type="auto" tdd="true">
  <name>Task 2 (GREEN): Count spec IDs in check_traceability and commit</name>
  <files>scripts/sdd/validate_spec.py, tests/test_spec.py</files>
  <read_first>
    - scripts/sdd/validate_spec.py (import block, lines 8-13; check_traceability, lines 23-42)
  </read_first>
  <behavior>
    - Unique IDs: no new error; all existing traceability tests still give their exact lists.
    - An ID that appears in N >= 2 spec rows gives exactly one error "<ID>: el ID se repite en spec.md (N veces)".
    - Several duplicated IDs: one error each, sorted by ID, before the artifact, "sin tarea" and "no está en spec.md" errors.
    - Against the 692b4b8 spec/tasks/solution: exactly ["RNF-05: el ID se repite en spec.md (2 veces)"].
    - The real repository: validate_spec.py exits 0 (spec.md has no duplicates today).
  </behavior>
  <action>
1. Per D-01, change only scripts/sdd/validate_spec.py, and keep every function signature and the run_checks headings.
   a. Imports: add `from collections import Counter` on a new line right after `import sys` and before `from pathlib import Path`. That keeps plain imports before from-imports in the stdlib group, as in the rest of the file.
   b. In check_traceability, replace the docstring and the two lines below it (`errors = []` and the `defined = set(re.findall(...))` line) with four lines:
      - docstring: "Cada requisito tiene un ID único y una tarea, y toda tarea apunta a un artefacto que existe."
      - `ids = re.findall(...)` with exactly the same pattern, string and flags as today's line 26 (rf"^\| ({REQUIREMENT}) \|", spec, re.MULTILINE). Reusing the same regex means the duplicate count and the defined set always see the same rows.
      - `defined = set(ids)`. It keeps feeding the existing coverage checks unchanged.
      - `errors = ` a list comprehension over `sorted(Counter(ids).items())` that yields the f-string `"{req}: el ID se repite en spec.md ({count} veces)"` for each (req, count) pair with count > 1 (message, order and placement per D-05). This replaces the empty-list initialisation, so the duplicate errors come first and the existing loop and `errors +=` lines keep appending after them.
   Leave everything else in the file as it is: the task loop, the in_contract logic, the two existing `errors +=` lines, the other checks, run_checks, main and the module docstring. Per D-06, do not add a task-number duplicate check. Keep LF and the trailing newline.

2. Prove GREEN by running the verify block. It checks:
   - the real-repo gate exits 0;
   - the full suite reports exactly "13 passed" (12 existing tests unchanged, plus the new one);
   - a one-off regression against commit 692b4b8: the gate now reports the RNF-05 duplicate that it silently accepted before;
   - content and scope: one Counter import, one message string, an unchanged signature, 3 deleted lines in validate_spec.py, no deletions in test_spec.py, only these two files changed outside .planning since f34f707, and LF in both.
   Per D-02, run nothing that deploys.

3. Commit per D-04. Run `git add scripts/sdd/validate_spec.py tests/test_spec.py`, naming both paths explicitly; do not stage .planning files in this commit. Then use plain `git commit`, not the gsd commit helper, because it adds the [GSD] prefix. Pass three -m paragraphs:
   - subject: "Rechazar IDs de requisito duplicados en la puerta de validación";
   - body: "Un ID repetido en spec.md se colapsaba en el conjunto de requisitos y quedaba cubierto por las tareas del otro requisito, como pasó con RNF-05 en 692b4b8.";
   - trailer: "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>".
   Do not push. Then run the post-commit checks in `<verification>`.
  </action>
  <verify>
    <automated>.venv/Scripts/python scripts/sdd/validate_spec.py && out="$(.venv/Scripts/python -m pytest -q 2>&1)" && echo "$out" | tail -n 1 && test "$(echo "$out" | tail -n 1 | cut -d' ' -f1-2)" = "13 passed" && .venv/Scripts/python -c 'import subprocess,sys,yaml; sys.path.insert(0,"scripts/sdd"); import validate_spec as v; show=lambda f: subprocess.run(["git","show","692b4b8:specs/001-ventas-contoso/"+f],capture_output=True,check=True).stdout.decode("utf-8"); errs=v.check_traceability(show("spec.md"),show("tasks.md"),yaml.safe_load(show("solution.yml"))); assert errs==["RNF-05: el ID se repite en spec.md (2 veces)"], errs; print("692b4b8 regression OK:", errs)' && test "$(grep -c '^from collections import Counter$' scripts/sdd/validate_spec.py)" = "1" && test "$(grep -c 'el ID se repite en spec.md' scripts/sdd/validate_spec.py)" = "1" && test "$(grep -c '^def check_traceability(spec: str, tasks: str, solution: dict, root: Path = ROOT) -> list\[str\]:$' scripts/sdd/validate_spec.py)" = "1" && test "$(git diff --numstat f34f707 -- scripts/sdd/validate_spec.py | cut -f2)" = "3" && test "$(git diff --numstat f34f707 -- tests/test_spec.py | cut -f2)" = "0" && test "$(git diff --name-only f34f707 -- . ':(exclude).planning' | LC_ALL=C sort | tr '\n' ' ')" = "scripts/sdd/validate_spec.py tests/test_spec.py " && test "$(git ls-files --eol scripts/sdd/validate_spec.py tests/test_spec.py | grep -c 'w/lf')" = "2" && echo "GREEN OK"</automated>
  </verify>
  <done>
    - check_traceability reports each duplicated spec ID once, as "<ID>: el ID se repite en spec.md (N veces)", sorted and first; `defined` is still the set used by the existing checks; signatures and headings unchanged.
    - validate_spec.py exits 0 on the real repo; pytest reports 13 passed; against 692b4b8 the gate now returns the RNF-05 duplicate error.
    - Since f34f707, outside .planning, only validate_spec.py (3 lines deleted, 5 inserted) and test_spec.py (insertions only) changed; both LF.
    - One commit with the D-04 subject, body and trailer; nothing pushed or deployed (D-02).
  </done>
</task>

</tasks>

<threat_model>
ASVS level 1; block on high. No new dependencies (collections is stdlib), no network calls, no credentials, no deployment.

## Trust Boundaries

| Boundary | Description |
|----------|-------------|
| spec author -> validation gate | spec.md, tasks.md and solution.yml are edited by people (or agents) in PRs; the gate is the control that decides whether those edits describe an implemented system |
| repo -> CI (validate.yml, deploy-test.yml) | CI runs validate_spec.py before merge and before publishing to `test`; this change only alters what the gate rejects, and nothing is pushed here (D-02) |

## STRIDE Threat Register

| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-ssg-01 | Tampering | validate_spec.check_traceability (spec IDs reduced to a set) | mitigate | Count IDs with Counter over the same row regex and emit one error per ID that appears 2+ times (Task 2). test_duplicate_requirement_id_is_rejected locks the behavior; the Task 2 verify replays commit 692b4b8 and requires the RNF-05 duplicate error |
| T-ssg-02 | Repudiation | requirement → task traceability | mitigate | A requirement can no longer borrow another requirement's tasks through a shared ID, so every spec row has its own coverage claim; the error names the ID and the count |
| T-ssg-03 | Denial of Service | CI gate (false positive blocks PRs/deploys) | mitigate | The check reuses the existing row regex (no broader matching), and Task 2 verify requires validate_spec.py exit 0 on the real repository and the 12 existing tests unchanged |
| T-ssg-04 | Tampering | duplicate task numbers in tasks.md | accept | Not checked (D-06): task numbers do not feed requirement coverage, so a duplicate cannot hide an uncovered requirement; impact is limited to an ambiguous artifact error message |
| T-ssg-05 | Denial of Service | Fabric dev/test workspaces | mitigate | D-02 forbids deploy.py, smoke_test.py, terraform, fab and workflows; no push. Local commits trigger no workflow |
| T-ssg-06 | Information Disclosure | error messages | accept | Messages contain only requirement IDs and counts from a public repo file; no secrets or environment IDs |
</threat_model>

<verification>
Run from the repo root after Task 2's commit:
- `.venv/Scripts/python scripts/sdd/validate_spec.py` exits 0 and prints "El repositorio cumple la especificación."
- `.venv/Scripts/python -m pytest -q` reports 13 passed.
- `git log -1 --format=%s | grep -c '^Rechazar IDs de requisito duplicados en la puerta de validaci'` prints 1; `git log -1 --format=%B | grep -c '^Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>$'` prints 1; `git log -1 --format=%s | grep -c 'GSD'` prints 0.
- `git show --name-only --format= HEAD | LC_ALL=C sort | tr '\n' ' '` prints "scripts/sdd/validate_spec.py tests/test_spec.py ".
- `git status --porcelain -- scripts tests specs` prints nothing; `git ls-files --eol scripts/sdd/validate_spec.py tests/test_spec.py` shows i/lf w/lf for both.
- Nothing pushed (`git status -sb` still shows no upstream tracking change); no deploy.py, smoke_test.py, terraform, fab or workflow call in the transcript (D-02).

Source coverage audit:

| Source | Item | Covered by |
|--------|------|------------|
| GOAL | Duplicate requirement-ID check in validate_spec.py | Task 2 (implementation), Task 1 (test) |
| REQ | RNF-04 (validation gate, via T05) | Task 2 |
| CONTEXT | D-01 scope / signatures | Tasks 1-2 actions + Task 2 scope verify |
| CONTEXT | D-02 no deploy / no push | Both actions, threat T-ssg-05, verification |
| CONTEXT | D-03 red -> green, exit 0, 13 passed | Task 1 verify (red), Task 2 verify (green) |
| CONTEXT | D-04 single commit, message, LF | Task 2 step 3 + verification |
| RESEARCH | none (quick task, no research) | n/a |
</verification>

<success_criteria>
- A requirement ID repeated in spec.md makes the gate fail with "<ID>: el ID se repite en spec.md (N veces)" under "Trazabilidad requisito → tarea → artefacto".
- Red shown before the implementation (1 failed, 12 passed), green after (13 passed); validate_spec.py exit 0 on the real repo (D-03).
- Replaying 692b4b8 now yields the RNF-05 duplicate error the old gate missed.
- One commit touching only scripts/sdd/validate_spec.py and tests/test_spec.py, LF, D-04 message; nothing deployed or pushed (D-01, D-02, D-04).
</success_criteria>

<output>
Create `.planning/quick/261218-ssg-detectar-ids-de-requisito-duplicados-en-/261218-ssg-SUMMARY.md` when done. Include:
- the red output (last pytest lines from Task 1);
- the green output (13 passed, plus the gate's exit 0);
- the 692b4b8 regression result;
- the commit hash;
- the D-06 note: duplicate task numbers in tasks.md are intentionally not checked, because they cannot hide uncovered requirements;
- a deviation note if Task 1 was left uncommitted contrary to the workflow's per-task commit default.
</output>
