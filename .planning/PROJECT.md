# Project: Fabric as Code con SDD

## Session

**Fabric as Code: de la especificación al despliegue con SDD**

Fabric Christmas Presents 2026 (2026-12-26 to 2027-01-05). Speakers: David Oliva and Jorge Fernández Sánchez.

Previous edition: "Stop Clicking", Global Fabric Day 2026, Madrid.

## Vision

Build and deploy a Microsoft Fabric solution from a specification instead of from the portal. The specification drives development, infrastructure and automation, with AI agents doing the implementation work.

## Core Message

Menos ClickOps, más especificaciones, código y automatización.

## Who Owns What

| Layer | Tool | Location |
|---|---|---|
| Intent | Spec + GSD | `specs/001-ventas-contoso/`, `docs/gsd/` |
| Infrastructure | Terraform | `infra/terraform/` |
| Artifacts | `fabric-cicd` | `fabric-src/`, `scripts/sdd/deploy.py` |
| Operations | Fabric CLI | `scripts/sdd/smoke_test.py` |
| Control | Git + GitHub Actions | `.github/workflows/` |

## In Scope

- One specification with a machine-readable contract
- Two environments (`dev`, `test`), one Lakehouse and one Notebook
- A validation gate, a dry run for every step and a smoke test
- Runbook and slides for the session

## Out of Scope

- Semantic model and report (next increment)
- Fabric capacity provisioning
- A production environment
- Complete coverage of Fabric item types

## Success Criteria

- `python scripts/sdd/validate_spec.py` and `pytest -q` pass
- `terraform test` passes
- The runbook works without a tenant, and also against the demo tenant
