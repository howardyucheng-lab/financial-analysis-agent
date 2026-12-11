# Creates the S3 Workbench container app in the prepared environment (East Asia).
# Run in a PowerShell where the developer has set $env:GHCR_READ_TOKEN (classic PAT, read:packages only).
# Public demo (V1.0.1 access model): external HTTPS, no IP allowlist, visitor reviews in per-session
# sandboxes, Live Analysis off. The token is never printed or written to disk; the email is an argument.
param(
  [Parameter(Mandatory)] [string] $Image,
  [Parameter(Mandatory)] [string] $BudgetEmail
)
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$RG = 'rg-s3-workbench'; $ENVN = 'cae-s3-workbench'; $APP = 's3-workbench'
if (-not $env:GHCR_READ_TOKEN) { throw 'Set $env:GHCR_READ_TOKEN in this shell first.' }

& $az containerapp create -g $RG -n $APP --environment $ENVN --workload-profile-name Consumption `
  --image $Image --registry-server ghcr.io --registry-username howardyucheng-lab `
  --registry-password $env:GHCR_READ_TOKEN --target-port 8501 --ingress external `
  --cpu 0.5 --memory 1.0Gi --min-replicas 0 --max-replicas 1 --revisions-mode single `
  --scale-rule-name http-rule --scale-rule-type http --scale-rule-http-concurrency 10 `
  --env-vars S3_VAR_DIR=/data S3_REVIEW_WRITES=session S3_SQLITE_JOURNAL=DELETE -o none
if ($LASTEXITCODE) { throw 'containerapp create failed' }
Write-Host 'app created'

$start = (Get-Date -Day 1).ToString('yyyy-MM-dd')
$n = { param($t) @{ enabled = $true; operator = 'GreaterThan'; threshold = $t; contactEmails = @($BudgetEmail) } }
$notes = @{ a50 = (& $n 50); a80 = (& $n 80); a100 = (& $n 100) } | ConvertTo-Json -Depth 4 -Compress
& $az consumption budget create --budget-name s3-workbench-monthly --amount 10 --category cost `
  --time-grain monthly --start-date $start --end-date 2027-11-01 --notifications $notes -o none
if ($LASTEXITCODE) { Write-Host 'budget NOT created (see error above)' } else { Write-Host 'budget created' }
Write-Host 'done; token not printed'
