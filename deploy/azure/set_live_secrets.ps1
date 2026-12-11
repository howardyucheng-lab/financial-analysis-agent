# Sets (or rotates) the Live engine credentials of the cloud app WITHOUT rebuilding the image.
# Run by the project developer. Values are typed hidden and stored only as Container Apps secrets
# "openai-api-key" and "sec-user-agent", exposed to the app as OPENAI_API_KEY / SEC_USER_AGENT via
# secretref. Nothing is printed or saved. Live Analysis itself stays off until S3_LIVE_ENABLED=1.
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$RG = 'rg-s3-workbench'; $APP = 's3-workbench'
function Read-Plain($prompt) {
  $s = Read-Host $prompt -AsSecureString
  [System.Net.NetworkCredential]::new('', $s).Password
}
$key = Read-Plain 'OPENAI_API_KEY'
$agent = Read-Plain 'SEC_USER_AGENT (project name and contact e-mail)'
if (-not $key.StartsWith('sk-') -or $agent -notmatch '@') {
  Remove-Variable key, agent; throw 'Unexpected format: the key starts with sk-, the user agent contains an e-mail.'
}
& $az containerapp secret set -g $RG -n $APP --secrets "openai-api-key=$key" "sec-user-agent=$agent" -o none
$failed = $LASTEXITCODE
Remove-Variable key, agent
if ($failed) { throw 'secret set failed' }
& $az containerapp update -g $RG -n $APP --set-env-vars "OPENAI_API_KEY=secretref:openai-api-key" "SEC_USER_AGENT=secretref:sec-user-agent" -o none
if ($LASTEXITCODE) { throw 'env update failed' }
Write-Host 'Live engine secrets set (openai-api-key, sec-user-agent); nothing printed'
