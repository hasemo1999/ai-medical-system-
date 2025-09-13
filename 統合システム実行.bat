@echo off
chcp 65001 > nul
echo ========================================
echo 🏥 AI Medical System 統合実行
echo ========================================

REM システムパス確認
set AI_MEDICAL_SYSTEM=C:\Users\bnr39\OneDrive\AI_Medical_System
echo 📍 ベースディレクトリ: %AI_MEDICAL_SYSTEM%

if not exist "%AI_MEDICAL_SYSTEM%" (
    echo ❌ AI_Medical_System フォルダが見つかりません
    echo 📍 パス: %AI_MEDICAL_SYSTEM%
    pause
    exit /b 1
)

REM フォルダ構成確認
echo.
echo 📂 フォルダ構成確認:
if exist "%AI_MEDICAL_SYSTEM%\OCR_Engine" (
    echo ✅ OCR_Engine
) else (
    echo ❌ OCR_Engine
)

if exist "%AI_MEDICAL_SYSTEM%\AI_Learning" (
    echo ✅ AI_Learning
) else (
    echo ❌ AI_Learning
)

if exist "%AI_MEDICAL_SYSTEM%\Data" (
    echo ✅ Data
) else (
    echo ❌ Data
)

if exist "%AI_MEDICAL_SYSTEM%\Diagnosis" (
    echo ✅ Diagnosis
) else (
    echo ❌ Diagnosis
)

REM 重要ファイル確認
echo.
echo 🔑 重要ファイル確認:
if exist "%AI_MEDICAL_SYSTEM%\OCR_Engine\medical_ocr_ai_v4.0.py" (
    echo ✅ medical_ocr_ai_v4.0.py
) else (
    echo ❌ medical_ocr_ai_v4.0.py
)

if exist "%AI_MEDICAL_SYSTEM%\OCR_Engine\oct_topcon_disc_hybrid.py" (
    echo ✅ oct_topcon_disc_hybrid.py
) else (
    echo ❌ oct_topcon_disc_hybrid.py
)

REM 統合pipeline_integrator.pyの場所を確認
echo.
echo 🔍 pipeline_integrator.py 検索:
set PIPELINE_FOUND=0

for /r "%AI_MEDICAL_SYSTEM%" %%f in (pipeline_integrator*.py) do (
    echo ✅ 発見: %%f
    set PIPELINE_FOUND=1
    set PIPELINE_PATH=%%f
)

if %PIPELINE_FOUND%==0 (
    echo ❌ pipeline_integrator.py が見つかりません
    echo 📝 統合システム用を作成中...
    
    REM 統合システム用pipeline_integrator.pyを作成
    cd /d "%AI_MEDICAL_SYSTEM%"
    echo 統合システム用_pipeline_integrator.py を使用してください
)

echo.
echo 🚀 統合システム診断実行:
cd /d "%AI_MEDICAL_SYSTEM%"

REM 統合システム用ファイルがある場合は実行
if exist "統合システム用_pipeline_integrator.py" (
    echo ▶️ 統合システム用_pipeline_integrator.py を実行...
    python "統合システム用_pipeline_integrator.py"
) else if %PIPELINE_FOUND%==1 (
    echo ▶️ 発見されたpipeline_integrator.pyを実行...
    python "%PIPELINE_PATH%"
) else (
    echo ❌ 実行可能なpipeline_integrator.pyが見つかりません
    echo.
    echo 📝 解決策:
    echo 1. 統合システム用_pipeline_integrator.py をダウンロード
    echo 2. %AI_MEDICAL_SYSTEM% に保存
    echo 3. 再実行
)

echo.
echo 📊 システム情報表示:
echo ベースフォルダ: %AI_MEDICAL_SYSTEM%
dir "%AI_MEDICAL_SYSTEM%" /w

echo.
echo 📋 フォルダサイズ確認:
powershell -Command "Get-ChildItem '%AI_MEDICAL_SYSTEM%' | ForEach-Object { $size = (Get-ChildItem $_.FullName -Recurse -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1GB; Write-Output ('{0}: {1:N2} GB' -f $_.Name, $size) }"

echo.
echo ✅ 診断完了
pause
