# Launch only the staged self-test and wait for that process, with a deadline.
function Invoke-CoveCheck {
  param([Parameter(Mandatory)][string]$Path, [int]$ExpectedExit = 0, [ValidateSet("--check","--invalid")][string]$Argument = "--check")
  $name = Split-Path -Leaf $Path
  Write-Host "Checking $name (expected exit $ExpectedExit)"
  $process = Start-Process -FilePath $Path -WorkingDirectory (Split-Path -Parent $Path) -ArgumentList $Argument -PassThru
  try {
    if (!$process.WaitForExit(60000)) {
      $title = $process.MainWindowTitle
      if (!$process.HasExited) { $process.Kill(); $null = $process.WaitForExit(5000) }
      throw "$name exceeded 60 seconds during $Argument. Window title was '$title'."
    }
    if ($process.ExitCode -ne $ExpectedExit) {
      throw "$name returned $($process.ExitCode), expected $ExpectedExit"
    }
    Write-Host "PASS $name returned $ExpectedExit"
  } finally {
    $process.Dispose()
  }
}
