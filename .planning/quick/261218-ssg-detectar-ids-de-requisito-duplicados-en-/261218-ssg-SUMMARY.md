---
phase: quick-261218-ssg
plan: 01
subsystem: validation-gate
tags: [sdd, validate_spec, traceability, tdd]
requirements: [RNF-04]
key-files:
  modified:
    - scripts/sdd/validate_spec.py
    - tests/test_spec.py
decisions:
  - "Duplicate requirement IDs are reported inside check_traceability, one error per ID, sorted, before the other traceability errors"
  - "Duplicate task numbers in tasks.md are intentionally not checked (D-06)"
commit: bb73e44
status: complete
---

# Quick 261218-ssg: Rechazar IDs de requisito duplicados Summary

`check_traceability` now counts spec IDs with `Counter` over the same row regex and reports `"<ID>: el ID se repite en spec.md (N veces)"` for every ID that appears in two or more rows. This closes the hole that let commit 692b4b8 reuse `RNF-05` without the gate noticing.

## Commit

- `bb73e44` Rechazar IDs de requisito duplicados en la puerta de validación (scripts/sdd/validate_spec.py, tests/test_spec.py). Not pushed.

## Changes

- `scripts/sdd/validate_spec.py`: added `from collections import Counter`; `check_traceability` now builds `ids = re.findall(...)` (same regex), `defined = set(ids)`, and starts `errors` with the sorted duplicate errors. Signatures and run_checks headings unchanged. Diff: 5 insertions, 3 deletions.
- `tests/test_spec.py`: new `test_duplicate_requirement_id_is_rejected` (6 insertions, 0 deletions).

## Red output (Task 1, before implementation)

```
FAILED tests/test_spec.py::test_duplicate_requirement_id_is_rejected - Assert...
1 failed, 12 passed in 0.19s
```

The failure was the AssertionError diff `Right contains one more item: 'RF-01: el ID se repite en spec.md (2 veces)'`; validate_spec.py was unmodified.

## Green output (Task 2)

```
[OK] Trazabilidad requisito → tarea → artefacto
[OK] Ítems declarados = ítems en el repositorio
[OK] Sin IDs de entorno en las definiciones
[OK] Parámetros para todos los entornos

El repositorio cumple la especificación.      (exit 0)
13 passed in 0.12s
```

## 692b4b8 regression

Running the new `check_traceability` on the spec.md, tasks.md and solution.yml of commit 692b4b8:

```
692b4b8 regression OK: ['RNF-05: el ID se repite en spec.md (2 veces)']
```

The old code returned `[]` there.

## Final validate_spec.py output (after commit)

Exit 0, "El repositorio cumple la especificación." with all four sections `[OK]` (as above).

## Post-commit checks

- Subject matches the D-04 text, 0 occurrences of "GSD", trailer present once.
- `git show --name-only HEAD`: only `scripts/sdd/validate_spec.py` and `tests/test_spec.py`.
- `git ls-files --eol`: `i/lf w/lf` for both files. No deleted files. `git status --porcelain -- scripts tests specs` empty.
- Nothing pushed; no deploy.py, smoke_test.py, terraform, fab or workflow call (D-02).

## Decisions

- **D-06:** duplicate task numbers (`T\d{2}`) in tasks.md are intentionally not checked. Task numbers do not feed requirement coverage (coverage comes from the IDs inside the parentheses), so a repeated task number cannot hide an uncovered requirement.

## Deviations from Plan

- **Task 1 not committed on its own (intentional, per plan D-04):** the red test was left uncommitted and both files were committed together in Task 2, so no commit on the branch leaves pytest failing. This departs from the per-task commit default of the execute workflow.
- Otherwise none: plan executed exactly as written. No stubs, no new threat surface.

## Self-Check: PASSED

- scripts/sdd/validate_spec.py and tests/test_spec.py exist and contain the changes.
- Commit bb73e44 exists on demo/rf-05.
