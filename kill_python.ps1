# Script para detener procesos de Python
# Uso: .\kill_python.ps1

Write-Host "Buscando procesos de Python..." -ForegroundColor Yellow

$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue

if ($pythonProcesses) {
    Write-Host "`nProcesos de Python encontrados:" -ForegroundColor Cyan
    $pythonProcesses | Format-Table Id, ProcessName, StartTime -AutoSize
    
    $confirmation = Read-Host "`n¿Deseas detener TODOS estos procesos? (S/N)"
    
    if ($confirmation -eq 'S' -or $confirmation -eq 's') {
        $pythonProcesses | Stop-Process -Force
        Write-Host "`n✓ Todos los procesos de Python han sido detenidos." -ForegroundColor Green
    } else {
        Write-Host "`nOperación cancelada." -ForegroundColor Yellow
    }
} else {
    Write-Host "`n✓ No hay procesos de Python activos." -ForegroundColor Green
}
