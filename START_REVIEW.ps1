[CmdletBinding()]
param([int]$Port = 4173)
$ErrorActionPreference='Stop'
$Root=Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
function Need([string]$Name,[string]$WingetId,[string[]]$Paths){
  if(Get-Command $Name -ErrorAction SilentlyContinue){return}
  if(-not(Get-Command winget -ErrorAction SilentlyContinue)){throw "$Name is required. Install it and rerun this script."}
  Write-Host "$Name is not installed. This script can install $WingetId." -ForegroundColor Yellow
  $a=Read-Host 'Install now? [Y/n]'; if($a -match '^(n|no)$'){throw "$Name is required."}
  winget install --id $WingetId -e --accept-package-agreements --accept-source-agreements
  foreach($p in $Paths){if(Test-Path $p){$env:Path="$p;$env:Path"}}
  if(-not(Get-Command $Name -ErrorAction SilentlyContinue)){throw "$Name was installed but is not available in this terminal. Reopen PowerShell and rerun."}
}
Need 'node' 'OpenJS.NodeJS.LTS' @('C:\Program Files\nodejs')
Need 'npm' 'OpenJS.NodeJS.LTS' @('C:\Program Files\nodejs')
Write-Host "`n==> Building TS Funeral Services review site" -ForegroundColor Cyan
npm ci --ignore-scripts
if($LASTEXITCODE -ne 0){throw 'npm ci failed.'}
npm run build
if($LASTEXITCODE -ne 0){throw 'Website build failed.'}
$env:PORT=$Port
Write-Host "`nOpen http://127.0.0.1:$Port/ in your browser." -ForegroundColor Green
try{Start-Process "http://127.0.0.1:$Port/"}catch{}
node scripts/serve.mjs
