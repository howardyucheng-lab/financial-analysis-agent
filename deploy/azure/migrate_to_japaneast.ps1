# Moves the S3 Workbench app from East Asia to Japan East (the subscription allows only ONE
# Container Apps environment, so the East Asia app and environment are deleted first).
# Run by the project developer in their own terminal. The four secrets (GHCR pull token, access
# password hash, OpenAI key, SEC user agent) are read from the old app into memory and written to
# the new app; they are never printed or saved. The East Asia storage account (sts3wbpgo9ih, the
# original /data) and Log Analytics workspace are NOT deleted here.
$ErrorActionPreference = 'Continue'  # az writes warnings to stderr; failures are caught by exit code
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
function Invoke-Az { & $az @args; if ($LASTEXITCODE) { throw "az $($args[0..2] -join ' ') failed" } }
$OLD_RG = 'rg-s3-workbench'; $OLD_ENV = 'cae-s3-workbench'; $APP = 's3-workbench'
$RG = 'rg-s3-workbench-jpe'; $ENVN = 'cae-s3-workbench-jpe'

# 1. secrets and image from the old app (memory only)
$image = & $az containerapp show -g $OLD_RG -n $APP --query "properties.template.containers[0].image" -o tsv
$sec = @{}
foreach ($s in (& $az containerapp secret list -g $OLD_RG -n $APP --show-values -o json | ConvertFrom-Json)) { $sec[$s.name] = $s.value }
foreach ($n in 'ghcrio-howardyucheng-lab', 'access-pbkdf2', 'openai-api-key', 'sec-user-agent') {
  if (-not $sec[$n]) { throw "secret $n not found on the old app; nothing was deleted" }
}
Write-Host "read 4 secrets (not shown); image $image"

# 2. delete the East Asia app and environment (storage and logs stay)
Invoke-Az containerapp delete -g $OLD_RG -n $APP --yes -o none
Invoke-Az containerapp env delete -g $OLD_RG -n $OLD_ENV --yes -o none
Write-Host 'East Asia app and environment deleted'

# 3. final copy of /data (overwrites the earlier copy with anything written since)
$ks = & $az storage account keys list -g $OLD_RG -n sts3wbpgo9ih --query "[0].value" -o tsv
$kd = & $az storage account keys list -g $RG -n sts3wbjpe01 --query "[0].value" -o tsv
Invoke-Az storage file copy start-batch --account-name sts3wbjpe01 --account-key $kd --destination-share s3data `
  --source-account-name sts3wbpgo9ih --source-account-key $ks --source-share s3data -o none
Remove-Variable ks, kd
Write-Host '/data copied to Japan East'

# 4. Japan East environment (+ storage registration)
& "$PSScriptRoot\create_infra_japaneast.ps1"

# 5. the app: same image, size, scale, env; Live off
Invoke-Az containerapp create -g $RG -n $APP --environment $ENVN --workload-profile-name Consumption `
  --image $image --registry-server ghcr.io --registry-username howardyucheng-lab `
  --registry-password $sec['ghcrio-howardyucheng-lab'] --target-port 8501 --ingress external `
  --cpu 0.5 --memory 1.0Gi --min-replicas 0 --max-replicas 1 --revisions-mode single `
  --scale-rule-name http-rule --scale-rule-type http --scale-rule-http-concurrency 10 `
  --secrets "access-pbkdf2=$($sec['access-pbkdf2'])" "openai-api-key=$($sec['openai-api-key'])" "sec-user-agent=$($sec['sec-user-agent'])" `
  --env-vars S3_VAR_DIR=/data S3_REVIEW_WRITES=session S3_SQLITE_JOURNAL=DELETE `
    S3_ACCESS_PBKDF2=secretref:access-pbkdf2 OPENAI_API_KEY=secretref:openai-api-key SEC_USER_AGENT=secretref:sec-user-agent -o none
$sec.Clear(); Remove-Variable sec
& "$PSScriptRoot\configure_app.ps1" -RG $RG -APP $APP
$fqdn = & $az containerapp show -g $RG -n $APP --query properties.configuration.ingress.fqdn -o tsv
Write-Host "MIGRATION DONE: https://$fqdn (Live off; no secret printed)"
