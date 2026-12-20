param([switch]$Remove)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'CoveBooth'
$link = Join-Path ([Environment]::GetFolderPath('Programs')) 'Cove Booth.lnk'
$target = Join-Path $root 'Cove.html'
$source = Join-Path $PSScriptRoot 'Cove.html'
$exists = Test-Path -LiteralPath $link
if ($exists) {
  $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
  if ($shortcut.TargetPath -ne $target -or $shortcut.Arguments) {
    throw 'A different Start menu shortcut already uses this name. It was left unchanged.'
  }
}
if ($Remove) {
  if ($exists) { Remove-Item -LiteralPath $link }
  Write-Output "No Cove shortcut remains. Files in $root and browser data were left intact."
  return
}
$expected = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
if (Test-Path -LiteralPath $target) {
  if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $expected) {
    throw 'Existing Cove.html differs. Back up the installation and use CoveSetup.exe for supported upgrades.'
  }
} else {
  New-Item -ItemType Directory -Force -Path $root | Out-Null
  $temp = Join-Path $root ([guid]::NewGuid().ToString()+'.tmp')
  try {
    [IO.File]::Copy($source,$temp,$false)
    if ((Get-FileHash -LiteralPath $temp -Algorithm SHA256).Hash -ne $expected) { throw 'Copy verification failed' }
    [IO.File]::Move($temp,$target)
  } finally {
    if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp }
  }
}
if (!$exists) {
  $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
  $shortcut.TargetPath = $target
  $shortcut.WorkingDirectory = $root
  $shortcut.Save()
}
Write-Output "Cove Booth is available in $root. Use the Start menu to open."
