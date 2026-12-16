# Recorre el ciclo completo en modo ensayo. No llama a Fabric.
param(
    [string]$Environment = "test"
)

$ErrorActionPreference = "Stop"

function Invoke-Step {
    param([string]$Title, [scriptblock]$Action)

    Write-Host ""
    Write-Host "== $Title" -ForegroundColor Cyan
    & $Action
    if ($LASTEXITCODE -ne 0) { throw "Ha fallado el paso: $Title" }
}

Invoke-Step "1. La puerta: ¿el repositorio cumple la especificación?" {
    python scripts/sdd/validate_spec.py
}
Invoke-Step "2. Terraform: un workspace por entorno (proveedor simulado)" {
    terraform -chdir=infra/terraform init -backend=false | Out-Null
    terraform -chdir=infra/terraform test
}
Invoke-Step "3. fabric-cicd: qué se publicaría en $Environment" {
    python scripts/sdd/deploy.py --environment $Environment --dry-run
}
Invoke-Step "4. Fabric CLI: cómo se comprobaría" {
    python scripts/sdd/smoke_test.py --environment $Environment --dry-run
}

Write-Host ""
Write-Host "Ciclo completo ensayado. Guion: docs/demo/RUNBOOK.md" -ForegroundColor Green
