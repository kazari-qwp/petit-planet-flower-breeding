param([Parameter(Mandatory)][ValidateSet("prob","ice14","four","ma")][string]$Task,[switch]$Final)
$ErrorActionPreference="Stop"
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$old=[Environment]::CurrentDirectory
$culture=[Threading.Thread]::CurrentThread.CurrentCulture
try {
 [Threading.Thread]::CurrentThread.CurrentCulture=[Globalization.CultureInfo]::InvariantCulture
 [Environment]::CurrentDirectory=$root
 if ($Task -eq "prob") {
  Add-Type -Path (Join-Path $root 'work/nine.cs') -CompilerOptions /optimize
  foreach($i in 1..4){ [Plot]::Run($i) }
  Write-Output 'Updated work/nine1 to nine4. Run python scripts/replay.py.'
 } else {
  $src=$Task
  $tail=$Task+'end'
  if($Task -eq 'ma'){ $src='fix'; $tail='fcheck' }
  $text=(Get-Content (Join-Path $root "work/$src.cs") -Raw).TrimEnd().TrimEnd('}')+(Get-Content (Join-Path $root "work/$tail") -Raw)
  Add-Type -TypeDefinition $text -CompilerOptions /optimize
  [Plot]::Check($Task,$Final.IsPresent)
  Write-Output 'Results saved in work/.'
 }
} finally {
 [Environment]::CurrentDirectory=$old
 [Threading.Thread]::CurrentThread.CurrentCulture=$culture
}
