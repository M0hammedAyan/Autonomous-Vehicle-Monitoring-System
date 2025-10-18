# Activate the repo virtualenv and run main.py
Param()

$venvActivate = Join-Path -Path $PSScriptRoot -ChildPath 'chatbot\Scripts\Activate.ps1'
if (Test-Path $venvActivate) {
    Write-Host "Activating virtualenv at $venvActivate"
    . $venvActivate
} else {
    Write-Warning "Virtualenv activate script not found at $venvActivate. Continuing without activation."
}

Write-Host "Running main.py"
Start-Process -FilePath (Join-Path $PSScriptRoot 'chatbot\Scripts\python.exe') -ArgumentList (Join-Path $PSScriptRoot 'main.py') -NoNewWindow -Wait
