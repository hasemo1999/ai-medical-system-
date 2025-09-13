@echo off
chcp 65001 > nul
echo ========================================
echo ⚡ 高速USBスキャンシステム
echo ========================================

REM ディレクトリ移動
cd /d "C:\Users\bnr39\OneDrive\AI_Medical_System"
echo 📍 実行ディレクトリ: %CD%

REM ファイル存在確認
if not exist "usb_fast_scanner.py" (
    echo ❌ usb_fast_scanner.py が見つかりません
    echo 📁 現在のファイル一覧:
    dir *.py /w
    pause
    exit /b 1
)

echo ✅ usb_fast_scanner.py 確認完了

REM Python実行（高速版）
echo.
echo ⚡ 高速USBスキャン実行中...
echo 💡 タイムアウト: 10秒以内で完了

py usb_fast_scanner.py
if %errorlevel% neq 0 (
    echo.
    echo 🔄 代替実行方法を試行中...
    python usb_fast_scanner.py
)

echo.
echo ✅ 高速スキャン完了
pause
