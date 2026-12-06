param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("5xx", "database-timeout", "high-latency")]
    [string]$Scenario,
    [ValidateRange(1, 1000)]
    [int]$Requests = 90,
    [ValidateRange(0, 5000)]
    [int]$DelayMilliseconds = 250,
    [string]$BaseUrl = "http://127.0.0.1:8002"
)
$ErrorActionPreference = "Stop"
$path = switch ($Scenario) {
    "5xx" { "/demo/fail" }
    "database-timeout" { "/demo/database-timeout" }
    "high-latency" { "/demo/slow" }
}
$successes = 0
$failures = 0
$watch = [System.Diagnostics.Stopwatch]::StartNew()
for ($i = 1; $i -le $Requests; $i++) {
    try {
        Invoke-WebRequest -Uri "$BaseUrl$path" -TimeoutSec 5 -UseBasicParsing | Out-Null
        $successes++
    } catch { $failures++ }
    if ($DelayMilliseconds -gt 0) { Start-Sleep -Milliseconds $DelayMilliseconds }
}
$watch.Stop()
[pscustomobject]@{
    Scenario = $Scenario
    Requests = $Requests
    SuccessfulResponses = $successes
    ErrorResponses = $failures
    ElapsedSeconds = [math]::Round($watch.Elapsed.TotalSeconds, 1)
} | Format-List
