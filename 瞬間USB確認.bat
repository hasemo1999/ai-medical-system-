@echo off
chcp 65001 > nul
echo ========================================
echo ⚡ 瞬間USB確認システム
echo ========================================

REM ディレクトリ移動
cd /d "C:\Users\bnr39\OneDrive\AI_Medical_System"
echo 📍 実行ディレクトリ: %CD%

REM ファイル存在確認
if not exist "instant_usb_check.py" (
    echo ❌ instant_usb_check.py が見つかりません
    pause
    exit /b 1
)

echo ✅ instant_usb_check.py 確認完了
echo.

REM 瞬間USB確認実行
echo ⚡ 瞬間USB確認実行中...
echo 💡 処理時間: 数秒で完了

py instant_usb_check.py
if %errorlevel% neq 0 (
    echo.
    echo 🔄 代替実行方法を試行中...
    python instant_usb_check.py
)

echo.
echo ✅ 瞬間確認完了
pause
