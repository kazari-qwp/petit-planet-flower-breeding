param([ValidateSet("prob")][string]$Task="prob")
$ErrorActionPreference="Stop"
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$old=[Environment]::CurrentDirectory
$culture=[Threading.Thread]::CurrentThread.CurrentCulture
try {
 [Threading.Thread]::CurrentThread.CurrentCulture=[Globalization.CultureInfo]::InvariantCulture
 [Environment]::CurrentDirectory=$root
  Add-Type -Path (Join-Path $root 'work/nine.cs') -CompilerOptions /optimize
  foreach($i in 1..4){ [Plot]::Run($i) }
  Write-Output 'Updated work/nine1 to nine4. Run python scripts/replay.py.'
} finally {
 [Environment]::CurrentDirectory=$old
 [Threading.Thread]::CurrentThread.CurrentCulture=$culture
}
