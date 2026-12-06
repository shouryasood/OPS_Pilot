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
    kubectl apply -f infrastructure\monitoring\prometheus\failure-scenario-rules.yaml
    if ($LASTEXITCODE -ne 0) { throw "Could not install failure-scenario Prometheus alerts." }
    if ($All -or $Scenario -ne "high-latency") {
        kubectl apply -f scenarios\kubernetes\namespace.yaml
        if ($LASTEXITCODE -ne 0) { throw "Could not create failure-scenarios." }
    }
    $files = @{
        "crashloop" = "scenarios\kubernetes\crashloop.yaml"
        "cpu-saturation" = "scenarios\kubernetes\cpu-saturation.yaml"
        "memory-growth" = "scenarios\kubernetes\memory-growth.yaml"
        "database-timeout" = "scenarios\kubernetes\database-timeout.yaml"
        "bad-deployment" = "scenarios\kubernetes\bad-deployment.yaml"
        "image-pull-backoff" = "scenarios\kubernetes\image-pull-backoff.yaml"
        "replica-shortage" = "scenarios\kubernetes\replica-shortage.yaml"
    }
    if ($All) {
        foreach ($name in $files.Keys) {
            kubectl apply -f $files[$name]
            if ($LASTEXITCODE -ne 0) { throw "Applying '$name' failed." }
        }
        Write-Host "Applied all bounded lab workloads. App fault traffic is separate."
    } elseif ($Scenario -eq "high-latency") {
        kubectl rollout status deployment/payment-service -n demo-app --timeout=120s
        if ($LASTEXITCODE -ne 0) { throw "payment-service is not ready." }
        Write-Host "No lab pod needed; use traffic.ps1 -Scenario high-latency."
    } else {
        kubectl apply -f $files[$Scenario]
        if ($LASTEXITCODE -ne 0) { throw "Applying '$Scenario' failed." }
    }
    if ($Scenario -ne "high-latency") { kubectl get pods -n failure-scenarios -o wide }
} finally { Pop-Location }


