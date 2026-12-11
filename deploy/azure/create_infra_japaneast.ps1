# Japan East infrastructure for S3 Workbench (moved from East Asia because the OpenAI API refuses
# requests from Hong Kong: 403 "Country, region, or territory not supported").
# Same design as East Asia: Log Analytics (0.1 GB/day cap, 30 days), Storage + 1 GiB Azure Files
# share, Container Apps environment in WorkloadProfiles mode (Express does not support Azure Files)
# with the share registered as environment storage "s3data". Keys are read into variables only and
# never printed. Idempotent enough to re-run after a partial failure.
$ErrorActionPreference = 'Continue'  # az writes warnings to stderr; failures are caught by exit code
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$LOC = 'japaneast'; $RG = 'rg-s3-workbench-jpe'
$LAW = 'law-s3-workbench-jpe'; $ST = 'sts3wbjpe01'; $SHARE = 's3data'; $ENVN = 'cae-s3-workbench-jpe'

function Invoke-Az { & $az @args; if ($LASTEXITCODE) { throw "az $($args[0..2] -join ' ') failed" } }

Invoke-Az group create -n $RG -l $LOC -o none
Invoke-Az monitor log-analytics workspace create -g $RG -n $LAW -l $LOC --retention-time 30 --quota 0.1 -o none
Invoke-Az storage account create -g $RG -n $ST -l $LOC --sku Standard_LRS --kind StorageV2 `
  --min-tls-version TLS1_2 --allow-blob-public-access false -o none
$stKey = & $az storage account keys list -g $RG -n $ST --query "[0].value" -o tsv
if ((& $az storage share-rm exists -g $RG --storage-account $ST -n $SHARE --query exists -o tsv) -ne 'true') {
  Invoke-Az storage share-rm create -g $RG --storage-account $ST -n $SHARE --quota 1 -o none
}
Write-Host 'log analytics, storage and share ready'

$sub = & $az account show --query id -o tsv
$lawId = & $az monitor log-analytics workspace show -g $RG -n $LAW --query customerId -o tsv
$lawKey = & $az monitor log-analytics workspace get-shared-keys -g $RG -n $LAW --query primarySharedKey -o tsv
$url = "https://management.azure.com/subscriptions/$sub/resourceGroups/$RG/providers/Microsoft.App/managedEnvironments/$ENVN`?api-version=2026-03-02-preview"
$body = @{ location = $LOC; properties = @{
  environmentMode = 'WorkloadProfiles'
  workloadProfiles = @(@{ name = 'Consumption'; workloadProfileType = 'Consumption' })
  appLogsConfiguration = @{ destination = 'log-analytics'; logAnalyticsConfiguration = @{ customerId = $lawId; sharedKey = $lawKey } }
} } | ConvertTo-Json -Depth 6 -Compress
$f = Join-Path $env:TEMP 's3-env.json'; [IO.File]::WriteAllText($f, $body)
try { Invoke-Az rest --method put --url $url --body "@$f" -o none } finally { Remove-Item $f; Remove-Variable lawKey }
do { Start-Sleep 15; $state = & $az containerapp env show -g $RG -n $ENVN --query properties.provisioningState -o tsv } while ($state -notin 'Succeeded', 'Failed')
if ($state -ne 'Succeeded') { throw "environment $state" }
Invoke-Az containerapp env storage set -g $RG -n $ENVN --storage-name $SHARE --azure-file-account-name $ST `
  --azure-file-account-key $stKey --azure-file-share-name $SHARE --access-mode ReadWrite -o none
Remove-Variable stKey
Write-Host "environment $ENVN ready with storage $SHARE; no keys printed"
