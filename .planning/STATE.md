# Operational State: Phase 2

**Phase:** 2 (Spec-Driven Cycle)
**Status:** In progress
**Updated:** 2026-12-16

## Completed

- Repository adapted to the Fabric Christmas Presents 2026 session
- Notebook rewritten: Fabric cell format, cost per product, acceptance checks, writes to `dbo`
- Bicep placeholder replaced with Terraform
- `fabric-cicd` is now the main deployment path; Bulk Import stays as an alternative

## Verified

- Validation gate, unit tests and `terraform test` (mock provider)
- Notebook logic on Spark 3.5
- `fabric-cicd` publishing against a simulated Fabric API: order, ID rebinding and parameters

## Pending

1. Run V01, V02 and V03 (`specs/001-ventas-contoso/tasks.md`) against the demo tenant.
2. Configure the GitHub `test` environment (`docs/GITHUB_SETUP.md`).
3. Record a backup video.
