@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "SETUP_RESULT=1"
set "NEWS_BOT_PYTHON=.venv\Scripts\python.exe"

if exist "%NEWS_BOT_PYTHON%" (
    "%NEWS_BOT_PYTHON%" -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>&1
    if not errorlevel 1 goto install
)

py -3 -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>&1
if not errorlevel 1 goto create_with_py

py -3.12 -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>&1
if not errorlevel 1 goto create_with_py312

python -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>&1
if not errorlevel 1 goto create_with_python

echo Please install Python 3.12 or newer, then run setup.bat again.
echo https://www.python.org/downloads/windows/
goto done

:create_with_py
echo Creating the Python environment...
py -3 -m venv .venv
if errorlevel 1 goto create_failed
goto install

:create_with_py312
echo Creating the Python environment...
py -3.12 -m venv .venv
if errorlevel 1 goto create_failed
goto install

:create_with_python
echo Creating the Python environment...
python -m venv .venv
if errorlevel 1 goto create_failed
goto install

:create_failed
echo Could not create the Python environment.
goto done

:install
"%NEWS_BOT_PYTHON%" -m pip --version >nul 2>&1
if errorlevel 1 (
    echo Preparing pip...
    "%NEWS_BOT_PYTHON%" -m ensurepip --upgrade >nul
    if errorlevel 1 goto done
)
echo Installing or checking project dependencies...
"%NEWS_BOT_PYTHON%" -m pip --disable-pip-version-check --no-input install -q -r requirements.txt
if errorlevel 1 goto done
"%NEWS_BOT_PYTHON%" -X utf8 setup_config.py
set "SETUP_RESULT=%ERRORLEVEL%"

:done
popd
pause
exit /b %SETUP_RESULT%
