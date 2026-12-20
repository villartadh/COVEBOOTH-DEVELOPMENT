# Disposable Windows CI profile only. Never overwrite a pre-existing shortcut.
$ErrorActionPreference = 'Stop'
$original = $env:LOCALAPPDATA
$link = Join-Path ([Environment]::GetFolderPath('Programs')) 'Cove Booth.lnk'
if (Test-Path -LiteralPath $link) { throw 'Use a fresh test account.' }
$stage = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
try {
  $env:LOCALAPPDATA = $stage
  $file = Join-Path $stage 'CoveBooth/Cove.html'
  $installer = Join-Path $PSScriptRoot 'Install.ps1'
  & $installer
  & $installer
  if (!(Test-Path -LiteralPath $link)) { throw 'Shortcut missing' }
  if ((Get-FileHash $file).Hash -ne (Get-FileHash (Join-Path $PSScriptRoot 'Cove.html')).Hash) { throw 'Copy differs' }
  $keep = Join-Path $stage 'CoveBooth/Cove.previous.html'
  [IO.File]::WriteAllText($keep,'backup')
  [IO.File]::WriteAllText($file,'edited')
  $blocked = $false
  try { & $installer } catch {
    if ($_.Exception.Message -notlike 'Existing Cove.html differs*') { throw }
    $blocked = $true
  }
  if (!$blocked -or [IO.File]::ReadAllText($file) -ne 'edited' -or [IO.File]::ReadAllText($keep) -ne 'backup') { throw 'Existing files changed' }
  & $installer -Remove
  if ((Test-Path -LiteralPath $link) -or !(Test-Path -LiteralPath $file)) { throw 'Shortcut removal failed' }
  Write-Output 'PASS install, repeated install, collision refusal, backup preservation and shortcut removal'
} finally {
  $env:LOCALAPPDATA = $original
  if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
