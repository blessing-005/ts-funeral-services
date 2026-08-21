[CmdletBinding()]
param([string]$RepoName='ts-funeral-services')
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$Root=Split-Path -Parent $MyInvocation.MyCommand.Path
$Docs=Join-Path $Root 'docs'
function Step([string]$Message){Write-Host "`n==> $Message" -ForegroundColor Cyan}
function Ensure-Tool([string]$CommandName,[string]$WingetId,[string[]]$ExtraPaths){
  if(Get-Command $CommandName -ErrorAction SilentlyContinue){return}
  if(-not(Get-Command winget -ErrorAction SilentlyContinue)){throw "$CommandName is required. Install it and rerun this script."}
  Write-Host "$CommandName is not installed. This script can install $WingetId using winget." -ForegroundColor Yellow
  $answer=Read-Host 'Install now? [Y/n]'; if($answer -match '^(n|no)$'){throw "$CommandName is required."}
  winget install --id $WingetId -e --accept-package-agreements --accept-source-agreements
  foreach($p in $ExtraPaths){if(Test-Path $p){$env:Path="$p;$env:Path"}}
  if(-not(Get-Command $CommandName -ErrorAction SilentlyContinue)){throw "$CommandName was installed but is not available in this PowerShell session. Reopen PowerShell and rerun."}
}
Set-Location $Root
Step 'Checking prerequisites'
Ensure-Tool 'git' 'Git.Git' @('C:\Program Files\Git\cmd')
Ensure-Tool 'gh' 'GitHub.cli' @('C:\Program Files\GitHub CLI')
Ensure-Tool 'node' 'OpenJS.NodeJS.LTS' @('C:\Program Files\nodejs')
Ensure-Tool 'npm' 'OpenJS.NodeJS.LTS' @('C:\Program Files\nodejs')
Write-Host "Git: $(git --version)" -ForegroundColor DarkGray
Write-Host "Node: $(node --version)" -ForegroundColor DarkGray
Write-Host "GitHub CLI: $(gh --version | Select-Object -First 1)" -ForegroundColor DarkGray

Step 'Building from a clean dependency install'
npm ci --ignore-scripts
if($LASTEXITCODE -ne 0){throw 'npm ci failed.'}
npm run build
if($LASTEXITCODE -ne 0){throw 'Website build failed.'}

Step 'Running pre-deployment checks'
$required=@('index.html','about.html','services.html','fleet.html','gallery.html','faq.html','contact.html','privacy.html','terms.html','assets\js\site.js','assets\css\site.css','assets\images\brand\ts-monogram.png','robots.txt','.nojekyll')
foreach($r in $required){if(-not(Test-Path (Join-Path $Docs $r))){throw "Missing required file: $r"}}
$htmlText=(Get-ChildItem $Docs -Filter '*.html' -File | Get-Content -Raw) -join "`n"
if($htmlText -match '(?i)serenvale|kganya|kanya|mogodi|kgobi|lorem ipsum|placeholder|fictional|mockup|concept website|demo website|TODO|FIXME'){throw 'Customer-facing scan found inherited or unfinished content.'}
if($htmlText -match '(?i)supplied material|supplied ts material|supplied business information|source material|source imagery|uploaded photo|uploaded image|client-provided|private review|review build|brand audit|our analysis|ai generated|generated from|prototype'){throw 'Customer-facing wording scan found internal builder/source-process language.'}
if($htmlText -notmatch 'noindex,nofollow'){throw 'Private-review noindex protection is missing.'}
if($htmlText -notmatch '\+27 73 116 4143'){throw 'Verified TS phone number is missing.'}
if($htmlText -notmatch 'sanenatheo38@gmail.com'){throw 'Verified TS email is missing.'}
if($htmlText -notmatch '12 Greenvale Court'){throw 'Supplied TS address is missing.'}
$secretPatterns=@('gh[pousr]_[A-Za-z0-9]{30,}','-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----','AKIA[0-9A-Z]{16}','AIza[0-9A-Za-z_-]{30,}')
$allText=(Get-ChildItem $Root -Recurse -File | Where-Object {$_.Extension -in '.html','.js','.json','.md','.ps1','.txt','.xml','.css'} | Get-Content -Raw) -join "`n"
foreach($pat in $secretPatterns){if($allText -match $pat){throw 'Secret scan found a credential-like pattern.'}}
Write-Host 'Build, content, noindex and secret checks passed.' -ForegroundColor Green

Step 'Authenticating to GitHub'
& gh auth status *> $null
if($LASTEXITCODE -ne 0){Write-Host 'A browser-based GitHub sign-in will open.' -ForegroundColor Yellow;& gh auth login --web --git-protocol https;if($LASTEXITCODE -ne 0){throw 'GitHub authentication did not complete.'}}
$Login=(& gh api user --jq .login).Trim();if(-not $Login){throw 'Could not determine the authenticated GitHub username.'}
Write-Host "Authenticated as: $Login" -ForegroundColor Green

Step 'Confirming repository name'
$repoInput=Read-Host "Public repository name [$RepoName]";if($repoInput){$RepoName=$repoInput.Trim()}
if($RepoName -notmatch '^[A-Za-z0-9._-]+$'){throw 'Repository name may contain only letters, numbers, dot, underscore and hyphen.'}
$PagesBase="https://$Login.github.io/$RepoName"

Step 'Preparing GitHub Pages metadata'
Get-ChildItem $Docs -File -Recurse | Where-Object {$_.Extension -in '.html','.xml','.txt'} | ForEach-Object {
  $text=Get-Content $_.FullName -Raw
  $updated=$text.Replace('__CANONICAL_BASE__',$PagesBase)
  if($updated -ne $text){Set-Content -Path $_.FullName -Value $updated -Encoding UTF8}
}

Step 'Initialising Git safely'
if(-not(Test-Path (Join-Path $Root '.git'))){git init}
git branch -M main
if(-not(git config --get user.name)){git config user.name $Login}
if(-not(git config --get user.email)){git config user.email "$Login@users.noreply.github.com"}
$remote=git remote get-url origin 2>$null;if($LASTEXITCODE -ne 0){$remote=$null}
$Target="$Login/$RepoName";$exists=$true;& gh repo view $Target *> $null;if($LASTEXITCODE -ne 0){$exists=$false}
if($remote -and $remote -notmatch [regex]::Escape("$Login/$RepoName")){throw "This folder already has an origin remote that does not appear to be $Target. The script will not overwrite it."}

git add .
$hasHead=$true;git rev-parse --verify HEAD *> $null;if($LASTEXITCODE -ne 0){$hasHead=$false}
if(-not $hasHead){git commit -m 'Publish TS Funeral Services private review website'}else{$changes=git status --porcelain;if($changes){git commit -m 'Update TS Funeral Services private review website'}}

Step 'Creating or connecting the GitHub repository'
if(-not $exists){& gh repo create $Target --public --source . --remote origin --push --description 'TS Funeral Services private review website';if($LASTEXITCODE -ne 0){throw 'Repository creation or initial push failed.'}}else{if(-not $remote){git remote add origin "https://github.com/$Target.git"};git push -u origin main;if($LASTEXITCODE -ne 0){throw 'Push failed.'}}

Step 'Enabling GitHub Pages from main/docs'
& gh api --method POST "repos/$Target/pages" -f 'source[branch]=main' -f 'source[path]=/docs' *> $null
if($LASTEXITCODE -ne 0){& gh api --method PUT "repos/$Target/pages" -f 'source[branch]=main' -f 'source[path]=/docs' *> $null;if($LASTEXITCODE -ne 0){throw 'Could not configure GitHub Pages. Check repository permissions and Pages availability.'}}

Step 'Waiting for GitHub Pages'
$ready=$false
for($i=1;$i -le 36;$i++){
  $statusRaw=& gh api "repos/$Target/pages" --jq .status 2>$null;if($LASTEXITCODE -eq 0 -and $statusRaw){$status=$statusRaw.Trim()}else{$status='pending'}
  Write-Host "Pages status: $status ($i/36)" -ForegroundColor DarkGray
  if($status -eq 'built'){try{$r=Invoke-WebRequest -Uri "$PagesBase/" -Method Head -MaximumRedirection 5 -TimeoutSec 15;if($r.StatusCode -ge 200 -and $r.StatusCode -lt 400){$ready=$true;break}}catch{}}
  Start-Sleep -Seconds 10
}
$result=@"
TS Funeral Services - GitHub Pages Deployment
Repository: https://github.com/$Target
Review URL: $PagesBase/
Pages source: main /docs
Search indexing: disabled (noindex / robots disallow)
Status: $(if($ready){'LIVE'}else{'PUBLISHED - GitHub may still be finishing the first build'})
Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss K')
"@
Set-Content -Path (Join-Path $Root 'DEPLOYMENT_RESULT.txt') -Value $result -Encoding UTF8
Write-Host "`n==============================================" -ForegroundColor Green
Write-Host 'TS FUNERAL SERVICES DEPLOYMENT COMPLETE' -ForegroundColor Green
Write-Host "Repository: https://github.com/$Target"
Write-Host "Review URL: $PagesBase/" -ForegroundColor Cyan
Write-Host 'Search indexing remains disabled for private review.' -ForegroundColor Yellow
Write-Host "==============================================`n" -ForegroundColor Green
try{Start-Process "$PagesBase/"}catch{}
