@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] 第一次运行，正在创建运行环境...
    python -m venv .venv
)

if not exist ".venv\Scripts\python.exe" (
    echo.
    echo 没有找到可用的 Python。请先安装 Python 3.10 以上版本，
    echo 安装时勾选 "Add Python to PATH"，装完再双击本文件。
    echo.
    if /i not "%~1"=="silent" pause
    exit /b
)

".venv\Scripts\python.exe" -c "import cv2" 2>nul
if errorlevel 1 (
    echo [2/3] 正在安装 opencv-python，需要联网，大约 1 分钟...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)

echo.
echo [3/3] 生成示例图并检测
echo.
".venv\Scripts\python.exe" make_sample.py
echo.
".venv\Scripts\python.exe" detect.py
echo.
echo 全部完成，结果图在 output 文件夹的 05_result.png
echo.
if /i not "%~1"=="silent" pause