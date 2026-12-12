# Makes a temporary Docker config with the Edgegap registry login and returns its folder. The caller sets
# $env:DOCKER_CONFIG to it and deletes the folder when it is done (push.ps1 does both).
# Why not "docker login": Windows' credential store refuses it from a background session ("A specified logon session
# does not exist"), and Windows PowerShell 5.1 spoils a token piped to --password-stdin (both seen 12 Dec 2026).
# Secrets: EdgegapRegistryUser and EdgegapRegistryToken in the SecretStore vault "Local".
param([string]$RegistryHost = 'registry.edgegap.com')
$ErrorActionPreference = 'Stop'

$user = (Get-Secret EdgegapRegistryUser -AsPlainText).Trim()
$token = (Get-Secret EdgegapRegistryToken -AsPlainText).Trim()
$auth = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("${user}:$token"))
$folder = Join-Path ([IO.Path]::GetTempPath()) ('edgegap-docker-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $folder | Out-Null
$config = @{ auths = @{ $RegistryHost = @{ auth = $auth } } } | ConvertTo-Json -Depth 4
[IO.File]::WriteAllText((Join-Path $folder 'config.json'), $config)
return $folder
