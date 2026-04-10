@echo off
setlocal
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set SCRIPT_DIR=%~dp0
set REQUIREMENTS=%SCRIPT_DIR%requirements.txt

echo [us-stock-report-agent] 检查 Python 依赖...
py -3 -c "import yfinance, pandas, numpy, plotly, requests, dateutil" >nul 2>&1
if errorlevel 1 (
  echo [us-stock-report-agent] 检测到依赖缺失，正在自动安装...
  py -3 -m pip install --user -r "%REQUIREMENTS%"
  if errorlevel 1 (
    echo [us-stock-report-agent] 依赖安装失败。
    echo 请手动执行：
    echo py -3 -m pip install --user -r "%REQUIREMENTS%"
    pause
    exit /b 1
  )
)

py -3 "%SCRIPT_DIR%scripts\frontend_server.py" --open-browser
