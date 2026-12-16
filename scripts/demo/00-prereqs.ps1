Write-Host "Comprobando requisitos de la demo..." -ForegroundColor Cyan

$missing = @()
foreach ($cmd in @("git", "python", "terraform", "fab", "az", "pwsh")) {
    $found = Get-Command $cmd -ErrorAction SilentlyContinue
    if ($null -eq $found) {
        Write-Warning "$cmd no encontrado"
        $missing += $cmd
    } else {
        Write-Host "✓ $cmd -> $($found.Source)"
    }
}

if ($missing -contains "fab") {
    Write-Host "Fabric CLI se instala con: python -m pip install -r requirements.txt" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Siguiente paso: ./scripts/demo/01-spec-to-deploy.ps1" -ForegroundColor Green
