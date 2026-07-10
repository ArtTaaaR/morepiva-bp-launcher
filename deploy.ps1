# Deploy to GitHub Pages
# 1) gh auth login
# 2) .\deploy.ps1

$ErrorActionPreference = "Stop"
$git = "C:\Program Files\Git\cmd\git.exe"
$gh = "C:\Program Files\GitHub CLI\gh.exe"
$repoName = "morepiva-bp-launcher"

& $gh auth status | Out-Null

$owner = (& $gh api user -q .login).Trim()
if (-not $owner) {
  throw "Не вдалося визначити GitHub-акаунт."
}

Write-Host "GitHub: $owner"

$repoExists = $false
try {
  & $gh repo view "$owner/$repoName" | Out-Null
  $repoExists = $true
} catch {
  $repoExists = $false
}

if (-not $repoExists) {
  & $gh repo create $repoName --public --source . --remote origin --description "Bitrix24 services and BP launcher"
} else {
  $remotes = & $git remote
  if ($remotes -notcontains "origin") {
    & $git remote add origin "https://github.com/$owner/$repoName.git"
  }
}

& $git branch -M main
& $git push -u origin main

& $gh api -X POST "repos/$owner/$repoName/pages" -f build_type=legacy -f source[branch]=main -f source[path]=/ 2>$null
if ($LASTEXITCODE -ne 0) {
  & $gh api -X PUT "repos/$owner/$repoName/pages" -f build_type=legacy -f source[branch]=main -f source[path]=/ | Out-Null
}

Start-Sleep -Seconds 3
$pages = & $gh api "repos/$owner/$repoName/pages" 2>$null | ConvertFrom-Json
$url = if ($pages.html_url) { $pages.html_url } else { "https://$owner.github.io/$repoName/" }

Write-Host ""
Write-Host "Готово!"
Write-Host "Сайт: $url"
Write-Host "Репозиторій: https://github.com/$owner/$repoName"
