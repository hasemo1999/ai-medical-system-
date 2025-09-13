@echo off
chcp 65001 > nul
echo  USB動的システム起動

cd /d "C:\Users\bnr39\OneDrive\AI_Medical_System"

echo  Python実行中...

REM 方法1: py.exe
py usb_dynamic_system.py
if %errorlevel% equ 0 goto success

REM 方法2: python.exe  
python usb_dynamic_system.py
if %errorlevel% equ 0 goto success

echo  実行失敗
pause
exit /b 1

:success
echo  実行完了
pause
