@echo off
echo ========================================
echo 🔌 USB対応システム 管理者実行
echo ========================================

REM 管理者権限チェック
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ 管理者権限確認済み
) else (
    echo ❌ 管理者権限が必要です
    echo 📝 このファイルを右クリック → "管理者として実行" を選択してください
    pause
    exit /b 1
)

echo.
echo 🚀 USB対応・動的パス検出システム実行中...
python usb_dynamic_system.py

echo.
echo ✅ 実行完了
pause
