param(
    [ValidateSet("crashloop", "cpu-saturation", "memory-growth", "database-timeout", "high-latency", "bad-deployment", "image-pull-backoff", "replica-shortage")]
    [string]$Scenario,
    [switch]$All
)
$ErrorActionPreference = "Stop"
if ([bool]$All -eq [bool]$Scenario) { throw "Pass one -Scenario value or -All." }
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Push-Location $root
try {
    $context = kubectl config current-context
    if ($LASTEXITCODE -ne 0 -or $context.Trim() -ne "kind-opspilot") { throw "Expected kubectl context kind-opspilot; got '$context'." }
    if ($All) {
        kubectl delete namespace failure-scenarios --ignore-not-found=true --wait=true --timeout=120s
        if ($LASTEXITCODE -ne 0) { throw "Could not delete failure-scenarios." }
        Write-Host "Removed only failure-scenarios; demo-app and monitoring were not changed."
    } elseif ($Scenario -eq "high-latency") {
        Write-Host "High-latency requests create no persistent resource; stop traffic.ps1."
    } else {
        $files = @{
            "crashloop" = "scenarios\kubernetes\crashloop.yaml"
            "cpu-saturation" = "scenarios\kubernetes\cpu-saturation.yaml"
            "memory-growth" = "scenarios\kubernetes\memory-growth.yaml"
            "database-timeout" = "scenarios\kubernetes\database-timeout.yaml"
            "bad-deployment" = "scenarios\kubernetes\bad-deployment.yaml"
            "image-pull-backoff" = "scenarios\kubernetes\image-pull-backoff.yaml"
            "replica-shortage" = "scenarios\kubernetes\replica-shortage.yaml"
        }
        kubectl delete -f $files[$Scenario] --ignore-not-found=true --wait=true --timeout=120s
        if ($LASTEXITCODE -ne 0) { throw "Could not reset '$Scenario'." }
        Write-Host "Removed '$Scenario' only from failure-scenarios."
    }
} finally { Pop-Location }

