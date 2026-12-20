# Only the isolated staging directory is modified.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'windows_check_process.ps1')
$stage = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
$buildLine = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'Windows-Checks.html'))
$version = [regex]::Match($buildLine,"build='([^']+)'").Groups[1].Value
if (!$version) { throw 'Worksheet build missing' }
function Invoke-CoveProbe([int]$expectedExit) {
  $exe = Join-Path $stage 'CoveDiagnostics.exe'
  Invoke-CoveCheck -Path $exe -ExpectedExit $expectedExit
  $reports = @(Get-ChildItem -LiteralPath $stage -Filter 'Cove-Windows-*.json')
  if ($reports.Count -ne 1) { throw 'Expected exactly one Windows report' }
  $r = Get-Content -LiteralPath $reports[0].FullName -Raw | ConvertFrom-Json
  if ($r.kind -ne 'CoveWindowsProbe' -or $r.build -ne $version -or $r.files.Count -ne 6 -or $r.windowsBuild -lt 1) { throw 'Invalid Windows diagnostic report' }
  if ($r.files[0] -ne $true -or $r.files[1] -ne $true -or $r.files[2] -ne $true -or $r.files[3] -ne $true -or $r.files[4] -ne $true -or $r.files[5] -ne ($expectedExit -eq 0)) { throw 'File status mismatch' }
  Remove-Item -LiteralPath $reports[0].FullName
}
try {
  New-Item -ItemType Directory -Path $stage | Out-Null
  foreach ($name in @('Cove.html','Windows-Checks.html','Cove.exe','CoveSetup.exe','CovePrint.exe','CoveCamera.exe','CoveDiagnostics.exe')) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $stage
  }
  Invoke-CoveProbe 0
  Remove-Item -LiteralPath (Join-Path $stage 'Windows-Checks.html')
  Invoke-CoveProbe 2
  Write-Output 'PASS Windows report collected and missing worksheet detected'
} finally {
  if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
