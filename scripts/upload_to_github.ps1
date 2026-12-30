<#
.SYNOPSIS
    Upload this workspace to GitHub using the GitHub CLI (gh) and git.

.DESCRIPTION
    Creates an initial commit if needed, creates the GitHub repository if it
    does not exist yet, sets the "origin" remote, and pushes the current branch.

.PARAMETER RepoName
    Name of the GitHub repository. Default: youtube-mp3-downloader

.PARAMETER Visibility
    Repository visibility: public or private. Default: public

.PARAMETER Description
    GitHub repository description.

.EXAMPLE
    .\scripts\upload_to_github.ps1 -RepoName "youtube-mp3-downloader" -Visibility public

.EXAMPLE
    .\scripts\upload_to_github.ps1 -RepoName "yt-mp3" -Visibility private
#>
param(
    [string]$RepoName = "youtube-mp3-downloader",

    [ValidateSet("public", "private")]
    [string]$Visibility = "public",

    [string]$Description = "Download YouTube audio as MP3 - local CLI and FastAPI endpoint"
)

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)  # repo root

# 1. Check required tools
foreach ($tool in @("git", "gh")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        throw "'$tool' is not installed or not on PATH."
    }
}

# 2. Check GitHub authentication
gh auth status *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Not logged in to GitHub. Run 'gh auth login' first."
}

# 3. Initialize git repository if needed
if (-not (Test-Path -LiteralPath ".git")) {
    git init | Out-Null
}

# 4. Ensure git identity is configured
$name = git config user.name
$email = git config user.email
if (-not $name -or -not $email) {
    throw "Git identity is not configured. Run: git config --global user.name `"Your Name`"; git config --global user.email `"you@example.com`""
}

# 5. Stage and commit changes
git add -A
$pending = git status --porcelain
if ($pending) {
    git commit -m "Initial commit" | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "git commit failed."
    }
    Write-Host "Created initial commit."
} else {
    Write-Host "No new changes to commit."
}

# 6. Make sure there is at least one commit
git rev-parse --verify HEAD *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Repository has no commits to push."
}

$branch = git branch --show-current
if (-not $branch) {
    $branch = "main"
    git checkout -b $branch | Out-Null
}

$owner = (gh api user --jq ".login" | Out-String).Trim()
if (-not $owner) {
    throw "Could not determine the GitHub username from gh."
}

$repoFullName = "$owner/$RepoName"
$existingOrigin = git remote | Where-Object { $_ -eq "origin" }

if ($existingOrigin) {
    # Remote already configured: just push
    Write-Host "Remote 'origin' already exists: $(git remote get-url origin)"
    git push -u origin $branch
    if ($LASTEXITCODE -ne 0) {
        throw "git push failed."
    }
} else {
    # If the GitHub repo already exists, point origin at it; otherwise create it
    gh repo view $repoFullName *> $null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "GitHub repo $repoFullName already exists; adding remote 'origin'."
        git remote add origin "https://github.com/$repoFullName.git"
        git push -u origin $branch
        if ($LASTEXITCODE -ne 0) {
            throw "git push failed."
        }
    } else {
        Write-Host "Creating GitHub repo $repoFullName ($Visibility)..."
        gh repo create $repoFullName "--$Visibility" --description $Description --source=. --remote=origin --push
        if ($LASTEXITCODE -ne 0) {
            throw "gh repo create failed."
        }
    }
}

Write-Host ""
Write-Host "Uploaded successfully: https://github.com/$repoFullName"
