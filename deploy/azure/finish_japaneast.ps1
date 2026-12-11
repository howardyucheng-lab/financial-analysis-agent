# Creates the S3 Workbench app in the Japan East environment (after create_infra_japaneast.ps1).
# Run by the project developer. Asks (hidden) for the GHCR pull token (or uses $env:GHCR_READ_TOKEN
# if this shell has it), the shared access password (hashed here: PBKDF2-HMAC-SHA256, 600,000
# iterations, random salt), the OpenAI API key and the SEC user agent. All are stored only as
# Container Apps secrets; nothing is printed or saved. Live Analysis stays off.
$ErrorActionPreference = 'Continue'  # az writes warnings to stderr; failures are caught by exit code
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$RG = 'rg-s3-workbench-jpe'; $ENVN = 'cae-s3-workbench-jpe'; $APP = 's3-workbench'
$IMAGE = 'ghcr.io/howardyucheng-lab/financial-analysis-agent/s3-workbench:0600a2a43f25'
function Read-Plain($prompt) {
  $s = Read-Host $prompt -AsSecureString
  [System.Net.NetworkCredential]::new('', $s).Password
}
$ghcr = if ($env:GHCR_READ_TOKEN) { $env:GHCR_READ_TOKEN } else { Read-Plain 'GHCR token (classic PAT, read:packages)' }
$p1 = Read-Plain 'Shared access password (16+ characters)'
$p2 = Read-Plain 'Repeat the access password'
if ($p1.Length -lt 16 -or $p1 -ne $p2) { throw 'Passwords differ or are shorter than 16 characters; nothing created.' }
$key = Read-Plain 'OPENAI_API_KEY'
$agent = Read-Plain 'SEC_USER_AGENT (project name and contact e-mail)'
if (-not $key.StartsWith('sk-') -or $agent -notmatch '@') { throw 'Unexpected key or user agent format; nothing created.' }
$salt = New-Object byte[] 16; [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($salt)
$kdf = New-Object System.Security.Cryptography.Rfc2898DeriveBytes($p1, $salt, 600000, [System.Security.Cryptography.HashAlgorithmName]::SHA256)
$hash = 'pbkdf2_sha256$600000$' + [Convert]::ToBase64String($salt) + '$' + [Convert]::ToBase64String($kdf.GetBytes(32))
Remove-Variable p1, p2

& $az containerapp create -g $RG -n $APP --environment $ENVN --workload-profile-name Consumption `
  --image $IMAGE --registry-server ghcr.io --registry-username howardyucheng-lab --registry-password $ghcr `
  --target-port 8501 --ingress external --cpu 0.5 --memory 1.0Gi --min-replicas 0 --max-replicas 1 `
  --revisions-mode single --scale-rule-name http-rule --scale-rule-type http --scale-rule-http-concurrency 10 `
  --secrets "access-pbkdf2=$hash" "openai-api-key=$key" "sec-user-agent=$agent" `
  --env-vars S3_VAR_DIR=/data S3_REVIEW_WRITES=session S3_SQLITE_JOURNAL=DELETE `
    S3_ACCESS_PBKDF2=secretref:access-pbkdf2 OPENAI_API_KEY=secretref:openai-api-key SEC_USER_AGENT=secretref:sec-user-agent -o none
$failed = $LASTEXITCODE
Remove-Variable ghcr, hash, key, agent
if ($failed) { throw 'containerapp create failed' }
& "$PSScriptRoot\configure_app.ps1" -RG $RG -APP $APP
$fqdn = & $az containerapp show -g $RG -n $APP --query properties.configuration.ingress.fqdn -o tsv
Write-Host "APP READY: https://$fqdn (Live off; no secret printed)"
