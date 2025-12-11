@echo off
setlocal ENABLEDELAYEDEXPANSION
chcp 65001 >nul

REM 根目錄 (本批次檔所在資料夾)
set "ROOT=%~dp0"
set "SERVER_DIR=%ROOT%server"
set "JOBCLIMBER_DIR=%SERVER_DIR%\jobclimber"

REM 僅使用 vue-demo\server 及其子目錄內的檔案
if not exist "%SERVER_DIR%" (
  echo [ERROR] 找不到資料夾: %SERVER_DIR%
  pause
  exit /b 1
)

REM 偵測 Python 執行檔 (擷取實際路徑，避免 PATH 問題)
set "PYTHON_CMD="
for /f "delims=" %%i in ('where python 2^>nul') do if not defined PYTHON_CMD set "PYTHON_CMD=%%i"
if not defined PYTHON_CMD for /f "delims=" %%i in ('where py 2^>nul') do if not defined PYTHON_CMD set "PYTHON_CMD=%%i"

if not defined PYTHON_CMD (
  echo [ERROR] 未找到 Python，請安裝 Python 或將其加入 PATH。
  echo 將開啟一個視窗展示如何安裝或檢查環境。
  start "環境檢查" powershell -NoExit -ExecutionPolicy Bypass -Command ^
    "$host.ui.RawUI.WindowTitle='環境檢查'; Write-Host '未找到 Python，請先安裝 Python 並確保 where python 能找到。' -ForegroundColor Yellow; ^
     Write-Host '建議：到 https://www.python.org/ 下載，安裝時勾選 Add to PATH。' -ForegroundColor Cyan; ^
     Write-Host '安裝後請重新執行本批次檔。'; Read-Host '按 Enter 關閉'"
  goto :EOF
)

REM 啟動 職缺確認.py (AI 職缺需求分析服務，預設 5002)
if exist "%JOBCLIMBER_DIR%\職缺確認.py" (
  start "職缺確認 (5002)" powershell -NoExit -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Set-Location -LiteralPath '%JOBCLIMBER_DIR%'; ^
    & '%PYTHON_CMD%' -u '.\職缺確認.py' 2^>^&1 ^| Tee-Object -FilePath '.\職缺確認.log' -Append"
) else (
  echo [WARN] 缺少檔案: %JOBCLIMBER_DIR%\職缺確認.py
)

REM 啟動 104_scroll_api.py (104 爬蟲 API 服務，預設 5003)
if exist "%JOBCLIMBER_DIR%\104_scroll_api.py" (
  start "104_scroll_api (5003)" powershell -NoExit -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Set-Location -LiteralPath '%JOBCLIMBER_DIR%'; ^
    & '%PYTHON_CMD%' -u '.\104_scroll_api.py' 2^>^&1 ^| Tee-Object -FilePath '.\104_scroll_api.log' -Append"
) else (
  echo [WARN] 缺少檔案: %JOBCLIMBER_DIR%\104_scroll_api.py
)

REM 啟動 email_agent.py (履歷投遞服務，預設 5004)
set "MAIL_SYSTEM_DIR=%SERVER_DIR%\mail_system"
if exist "%MAIL_SYSTEM_DIR%\email_agent.py" (
  start "Email Agent (5004)" powershell -NoExit -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Set-Location -LiteralPath '%MAIL_SYSTEM_DIR%'; ^
    & '%PYTHON_CMD%' -u '.\email_agent.py' 2^>^&1 ^| Tee-Object -FilePath '.\email_agent.log' -Append"
) else (
  echo [WARN] 缺少檔案: %MAIL_SYSTEM_DIR%\email_agent.py
)

REM 啟動 app.py (壓力風險分析服務，預設 5001)
if exist "%SERVER_DIR%\app.py" (
  start "Stress App (5001)" powershell -NoExit -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Set-Location -LiteralPath '%SERVER_DIR%'; ^
    & '%PYTHON_CMD%' -u '.\app.py' 2^>^&1 ^| Tee-Object -FilePath '.\app.log' -Append"
) else (
  echo [WARN] 缺少檔案: %SERVER_DIR%\app.py
)

REM 直接啟動 chat_server.py (預設 5000) - 不再詢問
if exist "%SERVER_DIR%\chat_server.py" (
  start "Chat Server (5000)" powershell -NoExit -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Set-Location -LiteralPath '%SERVER_DIR%'; ^
    & '%PYTHON_CMD%' -u '.\chat_server.py' 2^>^&1 ^| Tee-Object -FilePath '.\chat_server.log' -Append"
) else (
  echo [INFO] 未偵測到 chat_server.py，跳過。
)

echo.
echo 已嘗試啟動本地服務，請檢查新開啟的視窗日誌。
echo - 職缺確認.py 應在 http://localhost:5002/ 提供服務
echo - 104_scroll_api.py 應在 http://localhost:5003/ 提供服務
echo - email_agent.py 應在 http://localhost:5004/ 提供服務
echo - app.py (如有) 應在 http://localhost:5001/ 提供服務
echo - chat_server.py 應在 http://localhost:5000/ 提供服務
echo.
pause
