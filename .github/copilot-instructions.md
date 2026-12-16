# Copilot instructions - Fabric as Code con SDD

You are assisting with a spec-driven Microsoft Fabric as Code demo.

Follow these rules:

1. Read `specs/001-ventas-contoso/` first. `spec.md` is the source of intent and `solution.yml` is the machine-readable contract. `docs/gsd/CONTEXT.md` explains how to work with them.
2. Change the specification before the code. Every requirement needs an ID, an acceptance criterion and a task in `tasks.md` that points to an existing artifact.
3. Keep one owner per resource:
   - Terraform (`infra/terraform/`) manages workspaces and permissions.
   - `fabric-cicd` (`scripts/sdd/deploy.py`) publishes the items in `fabric-src/`.
   - Fabric CLI (`scripts/sdd/smoke_test.py`) loads data, runs jobs and checks results.
4. Preserve the repo conventions:
   - Fabric items live under `fabric-src/<Name>.<ItemType>/` and include `.platform`.
   - Names and environments come from `solution.yml`. Do not repeat them in scripts or workflows.
   - Environment-specific values go in `fabric-src/parameter.yml`.
5. Never hardcode tenant IDs, workspace IDs, secrets or connection strings. The only GUIDs allowed in `fabric-src/` are the `logicalId` values of the repository items.
6. When unsure about a Fabric item schema, export a real item instead of inventing one.
7. Every step that calls Fabric must support a dry run.
8. Before finishing, run `python scripts/sdd/validate_spec.py` and `pytest -q`.

Narrative to preserve:

Spec → Plan → Code → Validate → Pull Request → Deploy → Verify

<!-- GSD Configuration — managed by gsd-core installer -->
# Instructions for GSD

- Use the gsd-core skill when the user asks for GSD or uses a `gsd-*` command.
- Treat `/gsd-...` or `gsd-...` as command invocations and load the matching file from `.github/skills/gsd-*`.
- When a command says to spawn a subagent, prefer a matching custom agent from `.github/agents`.
- Do not apply GSD workflows unless the user explicitly asks for them.
- After completing any `gsd-*` command (or any deliverable it triggers: feature, bug fix, tests, docs, etc.), ALWAYS: (1) offer the user the next step by prompting via `ask_user`; repeat this feedback loop until the user explicitly indicates they are done.
<!-- /GSD Configuration -->
