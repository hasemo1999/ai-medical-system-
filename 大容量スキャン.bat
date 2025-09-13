@echo off
chcp 65001 > nul
echo ========================================
echo 🗂️ 大容量対応・段階的スキャンシステム
echo ========================================

REM ディレクトリ移動
cd /d "C:\Users\bnr39\OneDrive\AI_Medical_System"
echo 📍 実行ディレクトリ: %CD%

REM ファイル存在確認
if not exist "large_scale_scan.py" (
    echo ❌ large_scale_scan.py が見つかりません
    pause
    exit /b 1
)

echo ✅ large_scale_scan.py 確認完了
echo.

REM 大容量スキャン実行
echo 🗂️ 大容量スキャンシステム実行中...
echo 💾 500GB画像ファイル対応版
echo ⚠️ 初回実行時はデータベース作成に時間がかかります

py large_scale_scan.py
if %errorlevel% neq 0 (
    echo.
    echo 🔄 代替実行方法を試行中...
    python large_scale_scan.py
)

echo.
echo ✅ 大容量スキャン完了
pause
