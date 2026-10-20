$ErrorActionPreference = 'Stop'

$exePath = Join-Path $PSScriptRoot 'dist\YouTubeDownloaderPro.exe'
if (-not (Test-Path -LiteralPath $exePath)) {
    throw "Application introuvable : $exePath"
}

$desktopPath = [Environment]::GetFolderPath('Desktop')
$shortcutPath = Join-Path $desktopPath 'YouTube Downloader Pro.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $exePath
$shortcut.WorkingDirectory = Split-Path -Parent $exePath
$shortcut.IconLocation = "$exePath,0"
$shortcut.Description = 'Lancer YouTube Downloader Pro'
$shortcut.Save()

Write-Output $shortcutPath
