# Multiplayer test on one PC, without the Unity editor: a dedicated server in Docker with Edgegap's CPU limit, and game
# windows that fly themselves (Builds/Windows). Prints the server load, tick errors and exceptions, then closes what it
# started. Needs Docker Desktop, Builds/Windows and (for -Server build) Builds/LinuxServer. From the repo root:
#   ./Tools/MpTest/local-match.ps1                                  # 2 clients + 8 bots, Capture the Nuke, City04, 5 min
#   ./Tools/MpTest/local-match.ps1 -Server 0.1.10 -Minutes 11       # a released image, a full match
# The tick error at the join ("Large serverTick prediction error"): the clients must wait for the server to start.
#   ./Tools/MpTest/local-match.ps1 -ClientsFirst -Hidden -DelayMs 25 -Minutes 0.5 -Server 0.1.10   # before the fix
#   ./Tools/MpTest/local-match.ps1 -ClientsFirst -Hidden -DelayMs 25 -Minutes 0.5                  # Builds/LinuxServer
# A spectator window that watches the AA trucks (Docs/SpectatorDesign.md); its log is spectator.log:
#   ./Tools/MpTest/local-match.ps1 -Clients 1 -Hidden -Spectate vehicles
# The broken city is the same for everyone: client 2 joins 60 s after client 1 (after the first blast), and a spectator watches.
# Compare the check numbers of the [City] lines it prints:
#   ./Tools/MpTest/local-match.ps1 -Clients 2 -Hidden -TestBlast 50 -LateSeconds 60 -Spectate all -HideSpectator -Minutes 2
# Logs: Logs/mptest/<time>/. The server's log is read with Tools/MatchLogs/summarize.py.
param(
    [ValidateRange(1, 8)][int]$Clients = 2,
    [int]$Bots = 8,
    [string]$Mode = 'ctn',
    [string]$Map = 'Map_SatansCauldron',
    [double]$Minutes = 5,
    # "build" = Builds/LinuxServer, else a released image tag.
    [string]$Server = 'build',
    # Another game build (the .exe), to test a released server with its own client.
    [string]$Client = '',
    [double]$Cpus = 0.5,
    # Start the clients first and the server after ClientLead seconds.
    [switch]$ClientsFirst,
    [int]$ClientLead = 40,
    # Clients without a window (-batchmode): nothing opens on the desktop.
    [switch]$Hidden,
    # One more window that only watches: "all" or "vehicles".
    [ValidateSet('', 'all', 'vehicles')][string]$Spectate = '',
    # The spectator has no window either.
    [switch]$HideSpectator,
    # The last client starts this many seconds after the others (0 = together).
    [int]$LateSeconds = 0,
    # Wait in the lobby first, as online (2 min); else the match starts at once.
    [switch]$Lobby,
    # Sets a nuke off this many seconds into every round (0 = never): two rounds, then the results.
    [int]$TestBlast = 0,
    # Extra round trip, ms (udp-delay.py): 25 makes it about as far as Edgegap (40 ms).
    [int]$DelayMs = 0,
    # Memory one client commits (measured 3-4 GB, 17 Dec: hidden 3.7 GB) and what must stay free for the rest of the PC.
    [double]$ClientGB = 4,
    [double]$SpareGB = 4,
    # Only check that everything is there; start nothing.
    [switch]$Check,
    [string]$Registry = 'registry.edgegap.com/superhotdancergames-wffvi2kvblrl/airwing-server'
)
# Not 'Stop': docker writes to stderr, which Windows PowerShell 5.1 treats as an error.
$ErrorActionPreference = 'Continue'
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$exe = if ($Client) { $Client } else { Join-Path $root 'Builds\Windows\AirwingNitro.exe' }
$linux = Join-Path $root 'Builds\LinuxServer'
$name = 'airwing-mptest'
$port = 7979
$joinPort = if ($DelayMs -gt 0) { 7980 } else { $port }
$relay = $null

# 1. Checks.
$problems = @()
if (-not (Test-Path $exe)) { $problems += "no client build: $exe" }
if ($Server -eq 'build' -and -not (Test-Path (Join-Path $linux 'AirwingServer.x86_64'))) { $problems += "no server build: $linux" }
docker version --format '{{.Server.Version}}' 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) { $problems += 'Docker does not answer (start Docker Desktop)' }
elseif (docker ps -aq --filter "name=^$name$") { $problems += "a container '$name' exists: an other test runs, or: docker rm -f $name" }
if (Get-NetUDPEndpoint -LocalPort $port -ErrorAction SilentlyContinue) { $problems += "UDP port $port is in use (the editor in play?)" }
$freeGB = (Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB
$needGB = $Clients * $ClientGB + $SpareGB + $(if ($Spectate) { 4 } else { 0 })
if ($freeGB -lt $needGB) { $problems += ('not enough memory: {0:0} GB free, {1:0} GB needed (close the Unity editor, or use fewer clients)' -f $freeGB, $needGB) }
if ($problems) { $problems | ForEach-Object { Write-Warning $_ }; exit 1 }
Write-Host ('Ready: {0:0} GB free, {1:0} GB needed.' -f $freeGB, $needGB)
if ($Check) { exit 0 }

$logs = Join-Path $root ('Logs\mptest\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force $logs | Out-Null

function Start-Server {
    # The build runs inside a released image (the same Linux), so it needs no docker build.
    $tag = $Server
    $mount = @()
    if ($Server -eq 'build') {
        $tag = docker images $Registry --format '{{.Tag}}' | Select-Object -First 1
        $mount = @('-v', "${linux}:/app:ro")
    }
    # The worker count is also in the image since 0.1.9; given twice it does no harm.
    docker run -d --name $name --cpus $Cpus -p "${port}:7979/udp" @mount "${Registry}:$tag" -mode $Mode -map $Map -bots $Bots `
        -lobby $(if ($Lobby) { 1 } else { 0 }) -idleStart 300 -idleEmpty 60 -job-worker-count 1 -testBlast $TestBlast | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'the server did not start' }
    Write-Host "$(Get-Date -Format T) server started ($Server)"
}

function Start-Clients {
    # Through a scheduled task: started from a background session the game has no desktop and hangs at the first frame.
    $bat = Join-Path $logs 'clients.bat'
    $lines = @('@echo off')
    $window = if ($Hidden) { '-batchmode' } else { '-screen-fullscreen 0 -screen-width 960 -screen-height 540' }
    if ($Spectate) {
        $lines += "start /b `"`" `"$exe`" -join 127.0.0.1:$joinPort -spectate -watch $Spectate -loadLog -profile spectator " +
            "$(if ($HideSpectator) { '-batchmode' } else { '-screen-fullscreen 0 -screen-width 1280 -screen-height 720' }) -logFile `"$logs\spectator.log`""
    }
    foreach ($i in 1..$Clients) {
        if ($LateSeconds -gt 0 -and $i -eq $Clients) { $lines += "timeout /t $LateSeconds /nobreak >nul" }
        $lines += "start /b `"`" `"$exe`" -join 127.0.0.1:$joinPort -bot -loadLog -profile p$i $window -logFile `"$logs\c$i.log`""
        $lines += 'timeout /t 3 /nobreak >nul'
    }
    [IO.File]::WriteAllLines($bat, $lines)
    $user = (Get-CimInstance Win32_ComputerSystem).UserName
    $task = 'AirwingMpTest'
    Register-ScheduledTask -TaskName $task -Action (New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"$bat`"") `
        -Principal (New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited) -Force | Out-Null
    try { Start-ScheduledTask -TaskName $task; Start-Sleep (5 + 3 * $Clients + $LateSeconds) }
    finally { Unregister-ScheduledTask -TaskName $task -Confirm:$false }
    Write-Host "$(Get-Date -Format T) clients running: $(@(Get-MyClients).Count) of $Clients"
}

# Only the windows of this run: their log folder is on the command line.
function Get-MyClients { Get-CimInstance Win32_Process -Filter "Name='AirwingNitro.exe'" | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($logs) } }

# 2. Run.
try {
    if ($DelayMs -gt 0) {
        $relay = Start-Process python -ArgumentList "`"$PSScriptRoot\udp-delay.py`" $joinPort $port $DelayMs" -PassThru -WindowStyle Hidden
        Start-Sleep 1
        if ($relay.HasExited) { throw 'the delay relay did not start (python, port 7980?)' }
    }
    if ($ClientsFirst) { Start-Clients; Start-Sleep $ClientLead; Start-Server }
    else { Start-Server; Start-Sleep 25; Start-Clients }
    $end = (Get-Date).AddMinutes($Minutes)
    # With -ClientsFirst the time counts from the first join.
    if ($ClientsFirst) {
        $limit = (Get-Date).AddSeconds(90)
        while ((Get-Date) -lt $limit -and -not (docker logs $name 2>&1 | Select-String 'joined;' -Quiet)) { Start-Sleep 3 }
        $end = (Get-Date).AddMinutes($Minutes)
    }
    while ((Get-Date) -lt $end) {
        Start-Sleep 5
        if ((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB -lt 2) { Write-Warning 'Less than 2 GB of memory free: test stopped early.'; break }
        if (-not (docker ps -q --filter "name=^$name$")) { Write-Warning 'The server stopped.'; break }
    }
}
finally {
    $serverLog = Join-Path $logs 'server.log'
    if (docker ps -aq --filter "name=^$name$") {
        [IO.File]::WriteAllLines($serverLog, [string[]]@(docker logs $name 2>&1 | ForEach-Object { "$_" }))
        docker rm -f $name | Out-Null
    }
    Get-MyClients | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    if ($relay -and -not $relay.HasExited) { Stop-Process -Id $relay.Id -Force }
}

# 3. Result.
$exception = '^[A-Za-z.]*Exception:'
if (Test-Path $serverLog) {
    Write-Host "joins: $(@(Select-String $serverLog -Pattern 'joined;').Count) of $Clients, server exceptions: $(@(Select-String $serverLog -Pattern $exception).Count)"
    Select-String $serverLog -Pattern '\[Load\]' | Select-Object -Last 3 | ForEach-Object { Write-Host $_.Line }
}
foreach ($i in 1..$Clients) {
    $log = Join-Path $logs "c$i.log"
    if (-not (Test-Path $log)) { Write-Warning "client $i wrote no log"; continue }
    $found = Select-String $log -Pattern 'RTT (\d+) ms' | Select-Object -Last 1
    $rtt = if ($found) { $found.Matches.Groups[1].Value } else { '?' }
    Write-Host "client ${i}: RTT $rtt ms, tick errors $(@(Select-String $log -Pattern 'Large serverTick').Count), exceptions $(@(Select-String $log -Pattern $exception).Count)"
}
if ($Spectate) { Write-Host "spectator: exceptions $(@(Select-String (Join-Path $logs 'spectator.log') -Pattern $exception).Count)" }
foreach ($log in Get-ChildItem $logs -Filter *.log) {
    Select-String $log.FullName -Pattern '^\[City\].*check' | ForEach-Object { Write-Host "$($log.BaseName): $($_.Line)" }
}
Write-Host "logs: $logs"
