param(
    [string]$RemoteUrl = ''
)

if (-not (Test-Path .git)) {
    git init
}

git add .

git commit -m "Initial commit" -q

if ($RemoteUrl -ne '') {
    git branch -M main
    git remote add origin $RemoteUrl
    git push -u origin main
    Write-Host "Pushed to $RemoteUrl"
} else {
    Write-Host "Repository initialized locally."
    Write-Host "Run 'git remote add origin <repo-url>' and 'git push -u origin main' to upload."
}
