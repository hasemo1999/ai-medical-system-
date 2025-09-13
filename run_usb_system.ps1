# USB動的システム実行スクリプト
Set-Location "C:\Users\bnr39\OneDrive\AI_Medical_System"

Write-Host " USB動的システム起動中..." -ForegroundColor Green

# Python実行方法を順番に試行
$success = $false

# 方法1: py.exe
try {
    Write-Host " py.exe で実行試行..." -ForegroundColor Cyan
    & py.exe usb_dynamic_system.py
    $success = $true
    Write-Host " py.exe で実行成功" -ForegroundColor Green
} catch {
    Write-Host " py.exe 実行失敗: $($_.Exception.Message)" -ForegroundColor Red
}

# 方法2: python.exe (PATH)
if (-not $success) {
    try {
        Write-Host " python.exe で実行試行..." -ForegroundColor Cyan
        & python.exe usb_dynamic_system.py
        $success = $true
        Write-Host " python.exe で実行成功" -ForegroundColor Green
    } catch {
        Write-Host " python.exe 実行失敗: $($_.Exception.Message)" -ForegroundColor Red
    }
}

if (-not $success) {
    Write-Host " 全ての実行方法が失敗しました" -ForegroundColor Red
    Write-Host " コマンドプロンプトでの実行を試してください" -ForegroundColor Yellow
}

Read-Host "エンターキーで終了..."
