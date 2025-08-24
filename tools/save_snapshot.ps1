Param(
  [ValidateSet("patch","minor","major")]
  [string]$level = "patch",
  [string]$message = "dna: snapshot update"
)
$repoRoot = (Resolve-Path "$PSScriptRoot\..").Path
Set-Location $repoRoot
python .\tools\validate_dna.py
if ($LASTEXITCODE -ne 0) { Write-Error "Validation failed"; exit 1 }
powershell -ExecutionPolicy Bypass -File .\tools\bump_version.ps1 -level $level
if ($LASTEXITCODE -ne 0) { Write-Error "Bump failed"; exit 1 }
git add dna/ runtime/ tools/ README.md .gitignore .gitattributes .gitmessage .github/
$ver = (Get-Content .\dna\sols_dna_v0_1.json -Raw | ConvertFrom-Json).metadata.version
git commit -m "$message (v$ver)"
git tag "v$ver"
Write-Host "Committed and tagged v$ver"
