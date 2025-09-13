@echo off
chcp 65001 > nul
echo ========================================
echo 🏥 USB動的システム 簡単実行版
echo ========================================

REM ディレクトリ移動
cd /d "C:\Users\bnr39\OneDrive\AI_Medical_System"
echo 📍 実行ディレクトリ: %CD%

REM ファイル存在確認
if not exist "usb_dynamic_system.py" (
    echo ❌ usb_dynamic_system.py が見つかりません
    echo 📁 現在のファイル一覧:
    dir *.py /w
    pause
    exit /b 1
)

echo ✅ usb_dynamic_system.py 確認完了

REM Python実行方法を順番に試行
echo.
echo 🐍 Python実行試行中...

echo 方法1: py.exe
py --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ py.exe 利用可能
    echo 🚀 py.exe で実行開始...
    py usb_dynamic_system.py
    goto end
) else (
    echo ❌ py.exe 利用不可
)

echo.
echo 方法2: python.exe
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ python.exe 利用可能
    echo 🚀 python.exe で実行開始...
    python usb_dynamic_system.py
    goto end
) else (
    echo ❌ python.exe 利用不可
)

echo.
echo 方法3: フルパス検索
for /f "tokens=*" %%i in ('where python 2^>nul') do (
    echo ✅ Python発見: %%i
    echo 🚀 フルパスで実行開始...
    "%%i" usb_dynamic_system.py
    goto end
)

echo.
echo 💥 Pythonが見つかりません
echo.
echo 📞 解決方法:
echo 1. Python がインストールされているか確認
echo 2. 環境変数 PATH にPythonが追加されているか確認
echo 3. Microsoft Store から Python をインストール
echo.
echo 🔍 Python検索中...
dir "C:\Users\%USERNAME%\AppData\Local\Programs\Python*" /w 2>nul
dir "C:\Program Files\Python*" /w 2>nul

:end
echo.
echo ✅ 実行完了
pause
