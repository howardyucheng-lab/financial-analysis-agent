# Sets (or rotates) the shared access password of the cloud app WITHOUT rebuilding the image.
# Run by the project developer. The password is typed hidden, hashed here (PBKDF2-HMAC-SHA256,
# 600,000 iterations, random 16-byte salt; same format as app/s3_ui/access.py) and stored only as
# the Container Apps secret "access-pbkdf2". Neither the password nor the hash is printed or saved.
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$RG = 'rg-s3-workbench'; $APP = 's3-workbench'
function Read-Plain($prompt) {
  $s = Read-Host $prompt -AsSecureString
  [System.Net.NetworkCredential]::new('', $s).Password
}
$p1 = Read-Plain 'New access password (16+ characters)'
$p2 = Read-Plain 'Repeat'
if ($p1.Length -lt 16 -or $p1 -ne $p2) { Remove-Variable p1, p2; throw 'Passwords differ or are shorter than 16 characters.' }
$salt = New-Object byte[] 16; [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($salt)
$kdf = New-Object System.Security.Cryptography.Rfc2898DeriveBytes($p1, $salt, 600000, [System.Security.Cryptography.HashAlgorithmName]::SHA256)
$hash = 'pbkdf2_sha256$600000$' + [Convert]::ToBase64String($salt) + '$' + [Convert]::ToBase64String($kdf.GetBytes(32))
Remove-Variable p1, p2
& $az containerapp secret set -g $RG -n $APP --secrets "access-pbkdf2=$hash" -o none
Remove-Variable hash
if ($LASTEXITCODE) { throw 'secret set failed' }
& $az containerapp update -g $RG -n $APP --set-env-vars "S3_ACCESS_PBKDF2=secretref:access-pbkdf2" -o none
if ($LASTEXITCODE) { throw 'env update failed' }
Write-Host 'access password set (secret access-pbkdf2); nothing printed'
