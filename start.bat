@echo off
setlocal
set "NEWS_BOT_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%NEWS_BOT_PYTHON%" (
    echo Python environment is missing. See README.md for setup. 1>&2
    exit /b 1
)
"%NEWS_BOT_PYTHON%" -X utf8 "%~dp0wt_news_bot.py" %*
exit /b %ERRORLEVEL%
