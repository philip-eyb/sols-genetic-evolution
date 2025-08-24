Param(
  [ValidateSet("patch","minor","major")]
  [string]$level = "patch",
  [string]$file = "../dna/sols_dna_v0_1.json"
)
$path = Join-Path $PSScriptRoot $file
$json = Get-Content $path -Raw | ConvertFrom-Json
function Inc-Version($v, $level) {
  $parts = $v.Split(".")
  if ($parts.Count -lt 3) { $parts = @("0","1","0") }
  $maj=[int]$parts[0]; $min=[int]$parts[1]; $pat=[int]$parts[2]
  switch ($level) {
    "patch" { $pat++ }
    "minor" { $min++; $pat=0 }
    "major" { $maj++; $min=0; $pat=0 }
  }
  return "$maj.$min.$pat"
}
$json.metadata.version = Inc-Version $json.metadata.version $level
$json.metadata.created = (Get-Date).ToString("s")
$json | ConvertTo-Json -Depth 50 | Set-Content -Path $path -Encoding UTF8
Write-Host "Bumped to version $($json.metadata.version) @ $($json.metadata.created)"
