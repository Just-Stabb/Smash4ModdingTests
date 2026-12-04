# Smash 4 rollback tests (phase 2, run 58 on): the unattended run's helper. RUN58.bat and the session files call it.
#  -Mode Wait: waits until the probe writes smash4_done.txt in the log folder (or Cemu closes, or -Minutes pass), then closes
#              Cemu (asked first, forced after 20 seconds); prints the run's state; exit 0 when it says OK, else 1.
#  -Mode FindGame: prints the path of Smash 4's cross_f.rpx found in Cemu's mlc01 folder or its game paths (settings.xml).
#  -Mode Zip: zips the log folder's files whose names start with one of -Prefixes (comma-separated), and the -Extra files.
# It reads and writes only Cemu's folder and its log folder.
param(
  [Parameter(Mandatory = $true)][ValidateSet('Wait', 'FindGame', 'Zip')][string]$Mode,
  [string]$LogDir = '',
  [string]$CemuDir = '',
  [int]$Minutes = 12,
  [string]$Dest = '',
  [string]$Prefixes = '',
  [string]$Extra = ''
)
function Get-Cemu { Get-Process -Name 'Cemu' -ErrorAction SilentlyContinue }

if ($Mode -eq 'Wait') {
  $done = Join-Path $LogDir 'smash4_done.txt'
  $started = Get-Date
  $end = $started.AddMinutes($Minutes)
  $status = ''
  while ($true) {
    if (Test-Path -LiteralPath $done) {
      Start-Sleep -Seconds 2
      $status = [string](Get-Content -LiteralPath $done -TotalCount 1)
      break
    }
    if (-not (Get-Cemu) -and ((Get-Date) - $started).TotalSeconds -gt 30) {
      $status = 'FAILED: Cemu closed before the run was over - a crash, or closed by hand'
      break
    }
    if ((Get-Date) -gt $end) {
      $status = "FAILED: not over after $Minutes minutes - stuck in a menu, or frozen"
      break
    }
    Start-Sleep -Seconds 2
  }
  if (Get-Cemu) {
    Get-Cemu | ForEach-Object { [void]$_.CloseMainWindow() }
    $wait = (Get-Date).AddSeconds(20)
    while ((Get-Cemu) -and (Get-Date) -lt $wait) { Start-Sleep -Seconds 1 }
    Get-Cemu | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
  }
  if (-not (Test-Path -LiteralPath $done)) { Set-Content -LiteralPath $done -Value $status }
  Write-Output "  $status"
  if ($status -like 'OK*') { exit 0 } else { exit 1 }
}

if ($Mode -eq 'FindGame') {
  $roots = New-Object System.Collections.Generic.List[string]
  foreach ($d in @($LogDir, $CemuDir)) { if ($d) { $roots.Add((Join-Path $d 'mlc01\usr\title')) } }
  $settings = Join-Path $LogDir 'settings.xml'
  if (Test-Path -LiteralPath $settings) {
    try {
      [xml]$x = Get-Content -LiteralPath $settings -Raw
      $m = $x.SelectSingleNode('//mlc_path')
      if ($m -and $m.InnerText) { $roots.Insert(0, (Join-Path $m.InnerText 'usr\title')) }
      foreach ($n in $x.SelectNodes('//GamePaths/Entry')) { if ($n.InnerText) { $roots.Add($n.InnerText) } }
    } catch { }
  }
  foreach ($r in $roots) {
    if (-not (Test-Path -LiteralPath $r)) { continue }
    $hit = Get-ChildItem -LiteralPath $r -Recurse -Filter 'cross_f.rpx' -File -ErrorAction SilentlyContinue |
      Where-Object { $_.FullName -notmatch '\\0005000e\\' -and $_.FullName -notmatch '\\0005000c\\' } | Select-Object -First 1
    if ($hit) { Write-Output $hit.FullName; exit 0 }
  }
  exit 1
}

if ($Mode -eq 'Zip') {
  $files = @()
  foreach ($pre in ($Prefixes -split ',')) {
    if ($pre) { $files += @(Get-ChildItem -LiteralPath $LogDir -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -like ($pre + '*') }) }
  }
  foreach ($e in ($Extra -split ',')) {
    if ($e) { $f = Join-Path $LogDir $e; if (Test-Path -LiteralPath $f) { $files += @(Get-Item -LiteralPath $f) } }
  }
  if ($files.Count -eq 0) { Write-Output '  no files to zip'; exit 1 }
  if (Test-Path -LiteralPath $Dest) { Remove-Item -LiteralPath $Dest -Force }
  Compress-Archive -LiteralPath ($files | ForEach-Object { $_.FullName }) -DestinationPath $Dest -CompressionLevel Optimal
  if (Test-Path -LiteralPath $Dest) { exit 0 } else { exit 1 }
}
