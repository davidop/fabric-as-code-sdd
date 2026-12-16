# Roadmap

## Phase 1: Stabilize Demo (Done)

Dry-run demo for Global Fabric Day 2026: item definitions, validation and Bulk Import.

## Phase 2: Spec-Driven Cycle (In Progress)

**Goal:** Go from a specification to a verified deployment for Fabric Christmas Presents 2026.

- [x] Specification, plan, tasks and contract in `specs/001-ventas-contoso/`
- [x] Terraform for workspaces and permissions
- [x] `fabric-cicd` deployment with per-environment parameters
- [x] Fabric CLI smoke test
- [x] CI validation and manual deployment workflow
- [x] Runbook and slides
- [ ] Full run against the demo tenant (V01 to V03 in `tasks.md`)

## Phase 3: Semantic Model and Report (Planned)

Add both items through a new specification and check that the report binds to the target model.

## Phase 4: Production (Planned)

Add `prod` with mandatory approval, remote Terraform state and OIDC instead of a client secret.

## Phase 5: Observability (Future)

Data freshness, failed jobs and capacity consumption.
