$ErrorActionPreference = 'Stop'

$exePath = Join-Path $PSScriptRoot 'dist\Convertisseur-YouTube.exe'
if (-not (Test-Path -LiteralPath $exePath)) {
    throw "Application introuvable : $exePath"
}

$desktopPath = [Environment]::GetFolderPath('Desktop')
$shortcutPath = Join-Path $desktopPath 'Convertisseur YouTube.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $exePath
$shortcut.WorkingDirectory = Split-Path -Parent $exePath
$shortcut.IconLocation = "$exePath,0"
$shortcut.Description = 'Lancer Convertisseur YouTube'
$shortcut.Save()

Write-Output $shortcutPath
