# After create_app.ps1: mount Azure Files at /data (mountOptions nobrl) and add health probes.
# Needs no secret: it patches only the template (containers, volumes) of the existing app.
$az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$RG = 'rg-s3-workbench'; $APP = 's3-workbench'
$sub = & $az account show --query id -o tsv
$url = "https://management.azure.com/subscriptions/$sub/resourceGroups/$RG/providers/Microsoft.App/containerApps/$APP`?api-version=2026-03-02-preview"
$app = & $az rest --method get --url $url | ConvertFrom-Json
$c = $app.properties.template.containers[0]
$probe = @{ path = '/_stcore/health'; port = 8501 }
$container = @{
  name = $c.name; image = $c.image; env = $c.env; resources = $c.resources
  volumeMounts = @(@{ volumeName = 's3data'; mountPath = '/data' })
  probes = @(
    @{ type = 'Startup'; httpGet = $probe; initialDelaySeconds = 10; periodSeconds = 10; failureThreshold = 12 },
    @{ type = 'Liveness'; httpGet = $probe; periodSeconds = 30 },
    @{ type = 'Readiness'; httpGet = $probe; periodSeconds = 10 }
  )
}
$body = @{ properties = @{ template = @{
  containers = @($container); scale = $app.properties.template.scale
  volumes = @(@{ name = 's3data'; storageName = 's3data'; storageType = 'AzureFile'; mountOptions = 'nobrl' })
} } } | ConvertTo-Json -Depth 10 -Compress
$f = Join-Path $env:TEMP 's3-app-patch.json'; [IO.File]::WriteAllText($f, $body)
try { & $az rest --method patch --url $url --body "@$f" -o none } finally { Remove-Item $f }
Write-Host 'volume and probes applied'
