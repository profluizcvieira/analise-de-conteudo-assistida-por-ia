$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\bardin-analise-conteudo"

Write-Host "Instalando plugin 'Guia de Análise de Conteúdo (Bardin)' em:"
Write-Host "  $TargetDir"

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null

foreach ($Folder in @("assets", "skills")) {
    $DestFolder = Join-Path $TargetDir $Folder
    if (Test-Path $DestFolder) {
        Remove-Item -Recurse -Force $DestFolder
    }
    Copy-Item -Recurse -Force (Join-Path $ScriptDir $Folder) $DestFolder
}

Copy-Item -Force (Join-Path $ScriptDir "plugin.json") (Join-Path $TargetDir "plugin.json")
Copy-Item -Force (Join-Path $ScriptDir "README.md") (Join-Path $TargetDir "README.md")

Write-Host ""
Write-Host "Instalação concluída com sucesso!" -ForegroundColor Green
Write-Host 'Abra o Antigravity e inicie uma conversa dizendo:'
Write-Host '  "Quero iniciar uma Análise de Conteúdo de Bardin no Modo Aluno."'
