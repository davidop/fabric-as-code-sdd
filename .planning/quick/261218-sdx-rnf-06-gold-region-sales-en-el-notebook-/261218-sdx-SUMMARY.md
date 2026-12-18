---
phase: quick-261218-sdx
plan: 01
subsystem: spec-notebook
tags: [fabric, notebook, gold, rnf-06, traceability]
requires: []
provides:
  - "dbo.gold_region_sales built, checked and written by the existing notebook"
  - "RNF-06 renumbered in spec.md, traced by T10 and solution.yml"
affects: [specs/001-ventas-contoso, fabric-src]
tech-stack:
  added: []
  patterns: ["gold aggregate computed from summed totals, with acceptance asserts before the write cell"]
key-files:
  created: []
  modified:
    - specs/001-ventas-contoso/spec.md
    - fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py
    - specs/001-ventas-contoso/tasks.md
    - specs/001-ventas-contoso/solution.yml
decisions:
  - "D-01: only the duplicate gold-by-region row renumbered RNF-05 -> RNF-06; original RNF-05 untouched"
  - "D-02: nothing deployed or pushed"
  - "D-03: done = validate_spec exit 0 + pytest green + in-memory notebook compile"
metrics:
  tasks: 2
  files: 4
completed: 2026-12-18
status: complete
---

# Phase quick-261218-sdx Plan 01: RNF-06 gold_region_sales en el notebook Summary

The existing notebook now builds `gold_region_sales` (one row per Region, `MarginPercentage` = TotalMargin / TotalRevenue x100, 2 decimals, 0 when revenue is 0), asserts it against silver before any write, and writes `dbo.gold_region_sales`. The duplicate RNF-05 ID is renumbered to RNF-06 and traced in `tasks.md` (T10) and `solution.yml`.

## Commits

| Task | Commit | Message |
|------|--------|---------|
| 1 | 5217e33 | Implementar RNF-06: ventas por región en la capa gold (spec.md, notebook, tasks.md) |
| 2 | 6e1e5cf | Comprobar gold_region_sales al verificar el despliegue (solution.yml) |

## What changed

- `spec.md`: one line differs from 692b4b8 (the ID cell of the gold-by-region row, now RNF-06). Original RNF-05 row intact.
- Notebook: header now "RF-02, RF-03, RF-04 y RNF-06"; new RNF-06 cell between RF-04 and the acceptance cell; two RNF-06 asserts (row count == distinct silver regions; revenue within 0.01 of silver); third write for `dbo.gold_region_sales`; print reports region row count. 7 CELL and 8 METADATA markers.
- `tasks.md`: added T10 (RNF-06) pointing at the notebook.
- `solution.yml`: notebook item requirements `[RF-02, RF-03, RF-04, RNF-06]`; `verify.tables` gains `Tables/dbo/gold_region_sales`.

## Verification (final state, HEAD 6e1e5cf)

```
$ .venv/Scripts/python scripts/sdd/validate_spec.py
[OK] Trazabilidad requisito -> tarea -> artefacto
[OK] Ítems declarados = ítems en el repositorio
[OK] Sin IDs de entorno en las definiciones
[OK] Parámetros para todos los entornos
El repositorio cumple la especificación.   (exit 0)

$ .venv/Scripts/python -m pytest -q
............   [100%]
12 passed in 0.20s

$ in-memory compile of notebook-content.py: compile OK
$ no __pycache__ under fabric-src; verify.tables set == notebook saveAsTable set (contract OK)
$ files changed since 692b4b8 outside .planning: exactly the four planned files
```

Notebook not run locally (pyspark not installed, by design). Expected 4 rows in `gold_region_sales` for the sample CSV when it runs in Fabric.

## Deviations from Plan

None. The plan's line numbers in the notebook were off by a few lines; edits were located by text, with the same result. First attempt at inserting the T10 line failed on my own helper assertion (wrong arrow index) before writing anything; retried correctly.

## Follow-ups (not done, out of scope)

- Add a duplicate-requirement-ID check to `scripts/sdd/validate_spec.py` (it did not detect the RNF-05 duplicate).
- `README.md` alt text, `docs/architecture/stack-diagram.html` and `slides/index.html` list only `silver_sales` and `gold_sales_metrics`; left unchanged per user scope.

## Self-Check: PASSED

- Commits 5217e33 and 6e1e5cf exist; four files changed as planned; nothing pushed or deployed.
