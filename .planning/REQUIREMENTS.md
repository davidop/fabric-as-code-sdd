# Requirements

Solution requirements live in [`specs/001-ventas-contoso/spec.md`](../specs/001-ventas-contoso/spec.md) and are not repeated here. This file covers the session itself.

| ID | Requirement | Status |
|---|---|---|
| S-01 | The demo covers the full cycle: requirements, specification, implementation and automated deployment | Done |
| S-02 | Terraform, Fabric CLI and `fabric-cicd` each have a visible, separate role | Done |
| S-03 | Every step can be shown without a tenant | Done |
| S-04 | A change in the specification visibly changes the result | Done |
| S-05 | The slides use the event template | Done |
| S-06 | The full cycle has been run against the demo tenant | Pending |

## Constraints

- Do not invent Fabric item schemas.
- Do not rename existing Fabric items.
- Do not commit secrets or environment IDs.
- Do not relax the validation gate to make a change pass.
