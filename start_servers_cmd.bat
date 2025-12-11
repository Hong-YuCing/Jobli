@echo off
setlocal ENABLEDELAYEDEXPANSION
chcp 65001 >nul

REM 根目錄 (本批次檔所在資料夾)
set "ROOT=%~dp0"
set "SERVER_DIR=%ROOT%server"
set "JOBCLIMBER_DIR=%SERVER_DIR%\jobclimber"

if not exist "%SERVER_DIR%" (
  echo [ERROR] 找不到資料夾: %SERVER_DIR%
  pause
  exit /b 1
)

REM 關閉現有的服務進程
echo [CLEANUP] 正在關閉現有的服務進程...
taskkill /FI "WINDOWTITLE eq 職缺確認 (5002)*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq 104_scroll_api (5003)*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Email Agent (5004)*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Stress App (5001)*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Chat Server (5000)*" /F >nul 2>&1
echo [CLEANUP] 清理完成，等待 2 秒後重新啟動...
timeout /t 2 /nobreak >nul

REM 偵測 Python (擷取實際路徑)
set "PYTHON_CMD=C:\Users\user\AppData\Local\Programs\Python\Python314\python.exe"
if not exist "%PYTHON_CMD%" (
  echo [WARN] 找不到 Python 3.14，嘗試從 PATH 尋找...
  set "PYTHON_CMD="
  for /f "delims=" %%i in ('where python 2^>nul') do if not defined PYTHON_CMD set "PYTHON_CMD=%%i"
  if not defined PYTHON_CMD for /f "delims=" %%i in ('where py 2^>nul') do if not defined PYTHON_CMD set "PYTHON_CMD=%%i"
  if not defined PYTHON_CMD (
    echo [ERROR] 未找到 Python，請先安裝或加入 PATH 後重試。
    pause
    exit /b 1
  )
)

echo [INFO] Python 路徑: %PYTHON_CMD%

REM 檢查 pip 是否可用
echo [SETUP] 檢查 pip...
"%PYTHON_CMD%" -m pip --version >nul 2>&1
if errorlevel 1 (
  echo [WARN] pip 不可用，嘗試使用 ensurepip 安裝...
  "%PYTHON_CMD%" -m ensurepip --default-pip >nul 2>&1
  if errorlevel 1 (
    echo [ERROR] 無法安裝 pip。請確認：
    echo   1. 您有管理員權限
    echo   2. Python 安裝時勾選了 "Install pip"
    echo   3. 或手動下載 get-pip.py: https://bootstrap.pypa.io/get-pip.py
    echo   4. 然後執行: python get-pip.py
    pause
    exit /b 1
  )
) else (
  echo [SETUP] pip 可用。
)

REM 檢查並安裝必要套件
echo [SETUP] 檢查 Python 套件...

set "PACKAGES=flask flask-cors selenium openai pymupdf pillow pytesseract requests pandas xgboost scikit-learn numpy scipy joblib"
set "MISSING_PACKAGES="

for %%p in (%PACKAGES%) do (
  echo [檢查] %%p
  "%PYTHON_CMD%" -c "import %%p" >nul 2>&1
  if errorlevel 1 (
    if "%%p"=="flask-cors" (
      "%PYTHON_CMD%" -c "import flask_cors" >nul 2>&1
      if errorlevel 1 set "MISSING_PACKAGES=!MISSING_PACKAGES! %%p"
    ) else if "%%p"=="pymupdf" (
      "%PYTHON_CMD%" -c "import fitz" >nul 2>&1
      if errorlevel 1 set "MISSING_PACKAGES=!MISSING_PACKAGES! %%p"
    ) else if "%%p"=="scikit-learn" (
      "%PYTHON_CMD%" -c "import sklearn" >nul 2>&1
      if errorlevel 1 set "MISSING_PACKAGES=!MISSING_PACKAGES! %%p"
    ) else (
      set "MISSING_PACKAGES=!MISSING_PACKAGES! %%p"
    )
  )
)

if not "!MISSING_PACKAGES!"=="" (
  echo [SETUP] 未偵測到以下套件：!MISSING_PACKAGES!
  echo [SETUP] 正在安裝...
  "%PYTHON_CMD%" -m pip install --upgrade pip
  "%PYTHON_CMD%" -m pip install !MISSING_PACKAGES!
  if errorlevel 1 (
    echo [ERROR] 安裝套件失敗，請確認網路或手動執行：pip install !MISSING_PACKAGES!
    pause
  ) else (
    echo [SETUP] 套件安裝完成。
  )
) else (
  echo [SETUP] 所有必要套件已安裝。
)

echo.
echo [提醒] pytesseract 需要系統安裝 Tesseract-OCR 引擎
echo        下載位置: https://github.com/UB-Mannheim/tesseract/wiki
echo.

call :start_cmd "職缺確認 (5002)" "%JOBCLIMBER_DIR%" "%PYTHON_CMD%" "職缺確認.py"
call :start_cmd "104_scroll_api (5003)" "%JOBCLIMBER_DIR%" "%PYTHON_CMD%" "104_scroll_api.py"
call :start_cmd "Email Agent (5004)" "%SERVER_DIR%\mail_system" "%PYTHON_CMD%" "email_agent.py"
call :start_cmd "Stress App (5001)" "%SERVER_DIR%" "%PYTHON_CMD%" "app.py"
call :start_cmd "Chat Server (5000)" "%SERVER_DIR%" "%PYTHON_CMD%" "chat_server.py"

echo 已嘗試啟動各服務（cmd 視窗會保留輸出）。
exit /b 0

:start_cmd
set "TITLE=%~1"
set "WORKDIR=%~2"
set "PY=%~3"
set "SCRIPT=%~4"
if not exist "%WORKDIR%\%SCRIPT%" (
  echo [INFO] 跳過：找不到檔案 "%WORKDIR%\%SCRIPT%"。
  goto :eof
)
start "%TITLE%" cmd /k chcp 65001 ^>nul ^& cd /d "%WORKDIR%" ^& "%PY%" -u "%SCRIPT%"
goto :eof
