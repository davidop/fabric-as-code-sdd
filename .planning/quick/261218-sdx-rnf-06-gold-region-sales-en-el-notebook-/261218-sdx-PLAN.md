---
phase: quick-261218-sdx
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - specs/001-ventas-contoso/spec.md
  - fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py
  - specs/001-ventas-contoso/tasks.md
  - specs/001-ventas-contoso/solution.yml
autonomous: true
requirements: [RNF-06]

must_haves:
  truths:
    - "spec.md defines RNF-06 (La capa gold resume las ventas por región) exactly once, the original RNF-05 smoke-test row is unchanged, and no other spec.md line differs from commit 692b4b8 (per D-01)"
    - "The notebook builds gold_region_sales from silver_sales with one row per Region and a MarginPercentage column computed as TotalMargin / TotalRevenue (x100, 2 decimals, 0 when TotalRevenue is 0), never as an average of percentages"
    - "The notebook stops before writing any table if gold_region_sales has a different row count than the distinct regions in silver_sales, or if its total revenue differs from silver_sales by 0.01 or more"
    - "The notebook writes dbo.gold_region_sales and its final print reports the gold_region_sales row count"
    - "tasks.md has T10 (RNF-06) pointing at the notebook; solution.yml lists RNF-06 on the notebook item and Tables/dbo/gold_region_sales under verify.tables"
    - "validate_spec.py exits 0, pytest passes, and the notebook compiles; nothing was deployed (per D-02, D-03)"
  artifacts:
    - path: "specs/001-ventas-contoso/spec.md"
      provides: "RNF-06 requirement row (renumbered from the duplicate RNF-05)"
      contains: "| RNF-06 | La capa gold resume las ventas por región. |"
    - path: "fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py"
      provides: "gold_region_sales cell, RNF-06 acceptance asserts, dbo.gold_region_sales write"
      contains: "saveAsTable(\"dbo.gold_region_sales\")"
    - path: "specs/001-ventas-contoso/tasks.md"
      provides: "T10 traceability line for RNF-06"
      contains: "T10 (RNF-06)"
    - path: "specs/001-ventas-contoso/solution.yml"
      provides: "Notebook item requirement RNF-06 and smoke-test table"
      contains: "Tables/dbo/gold_region_sales"
  key_links:
    - from: "specs/001-ventas-contoso/tasks.md"
      to: "specs/001-ventas-contoso/spec.md"
      via: "validate_spec.check_traceability: T10 refs must cover every spec row ID, including RNF-06"
      pattern: "T10 \\(RNF-06\\)"
    - from: "specs/001-ventas-contoso/solution.yml"
      to: "fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py"
      via: "smoke_test.build_steps turns each verify.tables entry into an exists check; the notebook must write that table"
      pattern: "saveAsTable\\(\"dbo\\.gold_region_sales\"\\)"
    - from: "specs/001-ventas-contoso/solution.yml"
      to: "specs/001-ventas-contoso/spec.md"
      via: "validate_spec: every items[].requirements ID must exist as a spec row"
      pattern: "requirements: \\[RF-02, RF-03, RF-04, RNF-06\\]"
---

<objective>
Implement the gold-by-region requirement of `specs/001-ventas-contoso/spec.md` in the existing notebook, renumber its duplicate ID to RNF-06, and trace it in `tasks.md` and `solution.yml` (including `verify.tables`). Nothing gets deployed.

Locked decisions (user-approved, do not revisit):
- **D-01:** Commit 692b4b8 added the gold-by-region row with ID `RNF-05`, which duplicates the existing RNF-05 ("Un despliegue solo termina cuando se comprueba", referenced by T07, T09 and slides/index.html). Renumber ONLY the new row to **RNF-06**: change just that ID cell. Every other spec.md line stays byte-identical. Do not touch slides/, T07, T09 or the original RNF-05.
- **D-02:** No deployment of any kind. Do not run `scripts/sdd/deploy.py`, `scripts/sdd/smoke_test.py`, terraform, `fab`, or any GitHub workflow, not even with `--dry-run`. Do not push.
- **D-03:** Done = `.venv/Scripts/python scripts/sdd/validate_spec.py` exits 0 AND `.venv/Scripts/python -m pytest -q` passes AND the notebook compiles. pyspark is not installed and must not be installed; the notebook cannot run locally. The compile check is done in memory with the builtin `compile()` (same syntax check as py_compile), NOT with `python -m py_compile`: see the `__pycache__` note in `<interfaces>`.

RNF-06 acceptance criteria (from spec.md): `gold_region_sales` has one row per region; `MarginPercentage` = total margin / total revenue, not an average of percentages; revenue sums to the same total as in `silver_sales`.

Purpose: close the gap between the new spec row and the repository so the validation gate and the deploy-time smoke test both cover it.
Output: one renumbered spec row, a new notebook cell plus asserts and a write, task T10, and two solution.yml edits. Two atomic commits, each leaving validate_spec and pytest green.
</objective>

<execution_context>
@.claude/gsd-core/workflows/execute-plan.md
@.claude/gsd-core/templates/summary.md
</execution_context>

<context>
@.planning/STATE.md
@specs/001-ventas-contoso/spec.md
@specs/001-ventas-contoso/tasks.md
@specs/001-ventas-contoso/solution.yml
@fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py
@scripts/sdd/validate_spec.py

<interfaces>
Facts the executor needs (already verified by the planner; do not re-derive):

- Git branch `demo/rf-05`, clean tree, HEAD = 692b4b8. All diff checks below use 692b4b8 as the base.
- All four target files are LF in index and working tree (`git ls-files --eol` reports `i/lf w/lf`) and end with a trailing newline. Keep LF and the trailing newline.
- Baseline: pytest = 12 passed; validate_spec.py exit 0. These are the done gates per D-03.
- validate_spec.py traceability rules: spec IDs come from lines matching `^\| (RF|RNF)-\d{2} \|`; task lines must match `- \[[ x]\] (T\d{2}) \((.*?)\): .* → \`(.+?)\`` (the arrow is U+2192, matched literally); every spec ID needs a covering task; every ID in tasks.md or solution.yml `items[].requirements` must exist in spec. `check_no_environment_ids` rejects any GUID in fabric-src other than `.platform` logicalIds and the all-zero current-workspace value.
- smoke_test.build_steps (consumed only at deploy time, NOT to be run here) appends one `exists <lakehouse>/<table>` step per `verify.tables` entry.
- Notebook today: 6 `# CELL ********************` markers and 7 `# METADATA ********************` markers (the first METADATA is the file header). Code cells, in order: imports/params, RF-02 ingest, RF-03 silver, RF-04 gold (`gold_sales_metrics`, lines 91-115), acceptance asserts (lines 117-133), write + print (lines 135-147).
- The RF-04 gold cell is the pattern to mirror: groupBy, `.agg` of four `F.sum(...).alias(...)` columns, then `.withColumn` with `F.when(F.col("TotalRevenue") == 0, F.lit(0.0)).otherwise(F.round(F.col("TotalMargin") / F.col("TotalRevenue") * 100, 2))`.
- PITFALL (verified by planner dry-run): `python -m py_compile <notebook>` writes `fabric-src/nb_fabricgsd_dev_weu_001.Notebook/__pycache__/notebook-content.cpython-312.pyc`. validate_spec.check_no_environment_ids reads every file under fabric-src as UTF-8 and then crashes with UnicodeDecodeError; the folder is also a stray file inside a Fabric item (git ignores it, fabric-cicd might not). Compile in memory instead: `.venv/Scripts/python -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"); print("compile OK")' fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py`. If a `__pycache__` folder ever appears under fabric-src, delete it before running validate_spec. Today none exists.
- Sample data `data/raw/sales.csv`: 5 rows, 4 regions (Madrid x2, Barcelona, Sevilla, Valencia). When the notebook runs in Fabric, gold_region_sales should have 4 rows. Informational only; no local run.
</interfaces>
</context>

<tasks>

<task type="auto">
  <name>Task 1: Renumber the spec row to RNF-06, implement gold_region_sales in the notebook, add T10</name>
  <files>specs/001-ventas-contoso/spec.md, fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py, specs/001-ventas-contoso/tasks.md</files>
  <read_first>
    - specs/001-ventas-contoso/spec.md (line 31 is the row to renumber; line 30 is the original RNF-05 that must not change)
    - fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py (cell format, the RF-04 cell at lines 91-115, acceptance cell 117-133, write cell 135-147)
    - specs/001-ventas-contoso/tasks.md (T09 line, arrow character)
  </read_first>
  <action>
1. spec.md, per D-01. Use Edit with old_string set to the full unique prefix "| RNF-05 | La capa gold resume las ventas por región. |" and new_string identical except the ID cell reads RNF-06. Do not use replace_all and do not match on the bare ID, because line 30 is the original RNF-05 smoke-test row ("Un despliegue solo termina cuando se comprueba."), which T07, T09 and slides/index.html reference and which must stay byte-identical. The rest of line 31 (both remaining cells) and every other line of spec.md stay byte-identical.

2. Notebook, implementing RNF-06. Keep the Fabric .py cell format exactly: each code cell is the marker line "# CELL ********************", a blank line, the code, a blank line, the marker line "# METADATA ********************", a blank line, then the four META lines copied verbatim from an existing code cell (the opening brace line, the "language": "python" line, the "language_group": "synapse_pyspark" line, the closing brace line), followed by a blank line before the next marker. Comments and messages in Spanish, matching the existing style. Do not touch the file-header META block or the lakehouse logicalId, and add no GUID or workspace/lakehouse ID (RNF-02 gate).
   a. Markdown header (line 22): change the sentence to "Implementa RF-02, RF-03, RF-04 y RNF-06 de `specs/001-ventas-contoso/spec.md`." keeping the leading "# " and the backticks.
   b. New code cell inserted right after the RF-04 cell's METADATA block and before the acceptance-criteria cell. First code line is the comment "# RNF-06: capa gold con las ventas por región". Then assign gold_region_sales with the same parenthesized, chained layout as gold_sales_metrics, i.e. the statement opens with the exact text "gold_region_sales = (" on its own line (the verify gate locates the cell by it) and closes with ")" on its own line. Inside: silver_sales.groupBy("Region"), then .agg with F.sum("Quantity").alias("TotalQuantity"), F.sum("Revenue").alias("TotalRevenue"), F.sum("Cost").alias("TotalCost"), F.sum("Margin").alias("TotalMargin"), then .withColumn("MarginPercentage", ...) using exactly the RF-04 zero-revenue guard expression: F.when(F.col("TotalRevenue") == 0, F.lit(0.0)).otherwise(F.round(F.col("TotalMargin") / F.col("TotalRevenue") * 100, 2)). The column name is exactly MarginPercentage (spec wording). Computing it from the summed totals is what satisfies "margen total entre ingresos totales, no media de porcentajes"; never aggregate the silver MarginPercentage column. Discretion choices, documented: the x100 scale and 2-decimal rounding follow the existing silver and RF-04 convention; the Total* column names follow RF-04; no Environment column, matching gold_sales_metrics.
   c. Acceptance cell: keep its header comment and the existing RF-02/RF-03 asserts unchanged. After the RF-03 assert add a blank line, then:
      - region_rows = gold_region_sales.count() and silver_regions = silver_sales.select("Region").distinct().count(), then assert region_rows == silver_regions with message f"RNF-06: {region_rows} filas en gold_region_sales y {silver_regions} regiones en silver". distinct() and groupBy both treat a null Region as one value, so the two sides agree.
      - silver_revenue = silver_sales.agg(F.sum("Revenue")).first()[0] or 0.0 and region_revenue = gold_region_sales.agg(F.sum("TotalRevenue")).first()[0] or 0.0, then assert abs(region_revenue - silver_revenue) < 0.01 with message f"RNF-06: ingresos por región {region_revenue} y en silver {silver_revenue}". The 0.01 absolute tolerance absorbs floating-point differences from summing in a different order; the "or 0.0" guards the all-null case where F.sum returns None.
      These asserts sit before the write cell, so a failure stops the run before any table is overwritten (same contract as RF-02/RF-03).
   d. Write cell: add a third write line directly after the gold_sales_metrics write, with the same options: gold_region_sales.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("dbo.gold_region_sales"). Replace the print with f"[{ENVIRONMENT}] silver: {silver_rows} filas, gold: {gold_sales_metrics.count()} filas, gold por región: {region_rows} filas" (region_rows comes from the acceptance cell, which runs earlier).
   Net effect on existing lines: only line 22 (header) and the print line change; everything else is insertions.

3. tasks.md: insert one line directly after the T09 line, inside "## Implementación": "- [x] T10 (RNF-06): resumir las ventas por región → " followed by the notebook path fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py wrapped in backticks. Copy the arrow character from an existing task line (U+2192), because the validator regex matches it literally. T01-T09 (T03 keeps RF-02, RF-03, RF-04) and V01-V03 stay unchanged.

4. Local verification only, per D-02/D-03: run the verify block. Compile the notebook in memory as the verify block does; do not use python -m py_compile (it drops a `__pycache__` folder into the Notebook item and breaks validate_spec). Do not install pyspark. Do not run deploy.py, smoke_test.py, terraform, fab or any workflow.

5. Commit only these three files (git add each path explicitly; do not add .planning files here unless the execute workflow requires it). Message, Spanish imperative, no [GSD] prefix despite config.json commit_prefix: subject "Implementar RNF-06: ventas por región en la capa gold", blank line, body "El requisito reutilizaba el ID RNF-05, que ya es el de la comprobación del despliegue. Se renumera solo esa fila.", blank line, trailer "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Do not push.
  </action>
  <verify>
    <automated>.venv/Scripts/python -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"); print("compile OK")' fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py && test -z "$(find fabric-src -name __pycache__)" && .venv/Scripts/python scripts/sdd/validate_spec.py && .venv/Scripts/python -m pytest -q && test "$(git diff --numstat 692b4b8 -- specs/001-ventas-contoso/spec.md)" = "$(printf '1\t1\tspecs/001-ventas-contoso/spec.md')" && test "$(git diff --numstat 692b4b8 -- fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py | cut -f2)" = "2" && test "$(git diff --numstat 692b4b8 -- specs/001-ventas-contoso/tasks.md | cut -f1-2)" = "$(printf '1\t0')" && test "$(grep -c '^| RNF-05 | Un despliegue solo termina cuando se comprueba. |' specs/001-ventas-contoso/spec.md)" = "1" && test "$(grep -c '^| RNF-0[56] |' specs/001-ventas-contoso/spec.md)" = "2" && test "$(grep -c '^| RNF-06 | La capa gold resume las ventas por regi' specs/001-ventas-contoso/spec.md)" = "1" && test "$(grep -c -F -- '- [x] T10 (RNF-06): resumir las ventas por regi' specs/001-ventas-contoso/tasks.md)" = "1" && .venv/Scripts/python -c 'p="fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py"; s=open(p,encoding="utf-8").read(); assert s.count("# CELL ********************")==7, "cells"; assert s.count("# METADATA ********************")==8, "metadata"; assert "Implementa RF-02, RF-03, RF-04 y RNF-06 de" in s; c=s.split("gold_region_sales = (")[1].split("# METADATA")[0]; assert "groupBy(\"Region\")" in c and "alias(\"TotalRevenue\")" in c and "alias(\"TotalMargin\")" in c and "\"MarginPercentage\"" in c and "F.col(\"TotalMargin\") / F.col(\"TotalRevenue\")" in c and "F.when(F.col(\"TotalRevenue\") == 0" in c, c; assert s.index("gold_sales_metrics = (") < s.index("gold_region_sales = (") < s.index("raw_rows = raw_sales.count()") < s.index("saveAsTable(\"dbo.gold_region_sales\")"); assert s.count("saveAsTable(\"dbo.gold_region_sales\")")==1; assert s.count("RNF-06:")>=3 and "< 0.01" in s and "{region_rows} filas\")" in s; print("notebook OK")' && test "$(git ls-files --eol specs/001-ventas-contoso/spec.md specs/001-ventas-contoso/tasks.md fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py | grep -c 'w/lf')" = "3"</automated>
  </verify>
  <done>
    - spec.md differs from 692b4b8 in exactly one line: the gold-by-region row now starts "| RNF-06 |"; the original RNF-05 row is intact (D-01).
    - The notebook has a new RNF-06 cell between the RF-04 cell and the acceptance cell, two RNF-06 asserts (row count vs distinct regions; revenue total within 0.01), a dbo.gold_region_sales write, and a print that includes the region row count; header says "RF-02, RF-03, RF-04 y RNF-06"; 7 CELL and 8 METADATA markers; only 2 pre-existing lines changed.
    - tasks.md has one added line, T10 (RNF-06) pointing at the notebook.
    - In-memory compile of the notebook, validate_spec.py (exit 0) and pytest all pass; no `__pycache__` under fabric-src; one commit created, nothing pushed or deployed (D-02, D-03).
  </done>
</task>

<task type="auto">
  <name>Task 2: Add RNF-06 and gold_region_sales to the solution.yml contract</name>
  <files>specs/001-ventas-contoso/solution.yml</files>
  <read_first>
    - specs/001-ventas-contoso/solution.yml (items block and verify.tables block)
  </read_first>
  <action>
1. In the notebook item (name nb_fabricgsd_dev_weu_001, type Notebook), change the requirements list from [RF-02, RF-03, RF-04] to [RF-02, RF-03, RF-04, RNF-06]. The Lakehouse item stays [RF-01].

2. Under verify.tables, add the entry "Tables/dbo/gold_region_sales" as a new list item directly after the Tables/dbo/gold_sales_metrics line, with the same four-space indent and "- " prefix as its siblings. Final order: silver_sales, gold_sales_metrics, gold_region_sales. Keep the trailing newline and LF endings.

3. Nothing else changes: header comments, environments, seed, verify.run stay byte-identical. Effect at deploy time (not exercised here): smoke_test.build_steps adds an exists check for dbo.gold_region_sales after running the notebook, matching the write added in Task 1. Per D-02, do not run smoke_test.py or deploy.py, not even with --dry-run, and do not trigger any workflow.

4. Run the verify block (the done gates of D-03 plus a one-off coherence check that every verify.tables entry is a table the notebook writes, and a scope check that only the four planned files changed since 692b4b8 outside .planning). No new test file is added: pyspark is unavailable locally and test_repository_meets_the_spec already enforces traceability.

5. Commit only solution.yml. Message, Spanish imperative, no [GSD] prefix: subject "Comprobar gold_region_sales al verificar el despliegue", blank line, trailer "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Do not push.
  </action>
  <verify>
    <automated>.venv/Scripts/python scripts/sdd/validate_spec.py && .venv/Scripts/python -m pytest -q && .venv/Scripts/python -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"); print("compile OK")' fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py && test -z "$(find fabric-src -name __pycache__)" && .venv/Scripts/python -c 'import re,yaml; s=yaml.safe_load(open("specs/001-ventas-contoso/solution.yml",encoding="utf-8")); items={i["type"]:i for i in s["items"]}; assert items["Notebook"]["requirements"]==["RF-02","RF-03","RF-04","RNF-06"], items; assert items["Lakehouse"]["requirements"]==["RF-01"], items; assert s["verify"]["tables"]==["Tables/dbo/silver_sales","Tables/dbo/gold_sales_metrics","Tables/dbo/gold_region_sales"], s["verify"]; src=open("fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py",encoding="utf-8").read(); written=set(re.findall(r"saveAsTable\(.dbo\.(\w+).\)",src)); verified={t.rsplit("/",1)[1] for t in s["verify"]["tables"]}; assert verified==written,(verified,written); print("contract OK", sorted(verified))' && test "$(git diff --numstat 692b4b8 -- specs/001-ventas-contoso/solution.yml | cut -f1-2)" = "$(printf '2\t1')" && test "$(git ls-files --eol specs/001-ventas-contoso/solution.yml | grep -c 'w/lf')" = "1" && test "$(git diff --name-only 692b4b8 -- . ':(exclude).planning' | LC_ALL=C sort | tr '\n' ' ')" = "fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py specs/001-ventas-contoso/solution.yml specs/001-ventas-contoso/spec.md specs/001-ventas-contoso/tasks.md "</automated>
  </verify>
  <done>
    - solution.yml: notebook item requirements are [RF-02, RF-03, RF-04, RNF-06]; verify.tables lists silver_sales, gold_sales_metrics and gold_region_sales; 2 insertions / 1 deletion vs 692b4b8, nothing else changed.
    - The set of verify.tables names equals the set of tables the notebook writes with saveAsTable.
    - Since 692b4b8, outside .planning, exactly four files changed: the notebook, solution.yml, spec.md, tasks.md (slides/, scripts/, tests/ untouched).
    - validate_spec.py exit 0, pytest passes, notebook compiles; one commit created, nothing pushed or deployed (D-02, D-03).
  </done>
</task>

</tasks>

<threat_model>
ASVS level 1; block on high. No new dependencies, no network calls, no credentials in scope.

## Trust Boundaries

| Boundary | Description |
|----------|-------------|
| Files/raw/sales.csv -> notebook | CSV content (seeded from data/raw/sales.csv) is parsed by Spark with a fixed schema; only affects data quality of the tables, not code paths |
| repo -> Fabric workspace | fabric-cicd / Fabric CLI publish and run the notebook. Not crossed in this task (D-02); only the definitions that will later cross it change |

## STRIDE Threat Register

| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-sdx-01 | Tampering | notebook gold_region_sales aggregation | mitigate | RNF-06 asserts in the acceptance cell (row count == distinct regions in silver; revenue total within 0.01 of silver) run before the write cell, so inconsistent aggregates never overwrite dbo tables and the smoke-test job fails |
| T-sdx-02 | Information Disclosure | notebook-content.py, solution.yml | mitigate | No GUIDs, workspace IDs or secrets added; validate_spec.check_no_environment_ids (RNF-02 gate) runs in both tasks' verify blocks |
| T-sdx-03 | Denial of Service | Fabric dev/test workspaces | mitigate | D-02 forbids deploy.py, smoke_test.py, terraform, fab and workflows; no push. deploy-test.yml is workflow_dispatch only and validate.yml only runs on PR or push to main, so local commits trigger nothing |
| T-sdx-04 | Repudiation | spec traceability (duplicate requirement IDs) | accept | validate_spec.py does not detect duplicate IDs; this task removes the existing duplicate by hand (D-01) and the scope check proves only the planned files changed. Adding a duplicate-ID check is out of scope and offered as a follow-up |
| T-sdx-05 | Tampering | specs/ and fabric-src/ contract drift | mitigate | Task 2 verify asserts the verify.tables set equals the notebook's saveAsTable set and that solution.yml requirement IDs exist in spec (validate_spec), so the deploy-time smoke test cannot check a table the notebook never writes |
</threat_model>

<verification>
Run from the repo root after both tasks:
- `.venv/Scripts/python scripts/sdd/validate_spec.py` exits 0 and prints "El repositorio cumple la especificación."
- `.venv/Scripts/python -m pytest -q` reports all tests passed (12 baseline; this plan adds none).
- `.venv/Scripts/python -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"); print("compile OK")' fabric-src/nb_fabricgsd_dev_weu_001.Notebook/notebook-content.py && test -z "$(find fabric-src -name __pycache__)"` succeeds.
- `git log --oneline 692b4b8..HEAD` shows the two task commits (plus any .planning commit the workflow adds); `git status` is clean apart from .planning files; nothing pushed.
- No deploy.py, smoke_test.py, terraform, fab or workflow invocation appears in the execution transcript (D-02).
</verification>

<success_criteria>
- RNF-06 exists once in spec.md; the original RNF-05 and all other spec lines are untouched (D-01).
- The existing notebook builds, checks and writes dbo.gold_region_sales per the three RNF-06 acceptance criteria.
- tasks.md has T10 (RNF-06); solution.yml carries RNF-06 on the notebook item and Tables/dbo/gold_region_sales under verify.tables.
- validate_spec.py exit 0, pytest green, notebook compiles, nothing deployed (D-02, D-03).
</success_criteria>

<output>
Create `.planning/quick/261218-sdx-rnf-06-gold-region-sales-en-el-notebook-/261218-sdx-SUMMARY.md` when done. Note in it, as follow-ups only (not done here): a duplicate-requirement-ID check in validate_spec.py, and that README.md alt text, docs/architecture/stack-diagram.html and slides/index.html list only silver_sales and gold_sales_metrics (left unchanged per user scope).
</output>
