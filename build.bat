@echo off
setlocal
cd /d "%~dp0" || exit /b 1

set "APP_NAME=Pocket Video Converter"
if not defined PYTHON set "PYTHON=python"
if not defined PYINSTALLER_CONFIG_DIR set "PYINSTALLER_CONFIG_DIR=%CD%\build\pyinstaller-cache"

if not defined ISCC if exist "build\tools\innosetup\compiler\ISCC.exe" set "ISCC=%CD%\build\tools\innosetup\compiler\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not defined ISCC for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"

if not defined ISCC (
    echo Inno Setup compiler not found. Set ISCC to the full path of ISCC.exe.
    exit /b 1
)

"%PYTHON%" -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo PyInstaller is unavailable in the selected Python installation.
    echo Install the project requirements and PyInstaller, or set PYTHON to a different Python executable.
    exit /b 1
)

echo Building %APP_NAME%...
"%PYTHON%" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onedir ^
    --windowed ^
    --icon "%CD%\assets\video-loop.ico" ^
    --add-data "%CD%\assets\video-loop.ico;assets" ^
    --name "%APP_NAME%" ^
    --contents-directory _internal ^
    --distpath dist ^
    --workpath build ^
    --specpath build ^
    main.py
if errorlevel 1 goto :failed

echo Staging license notices and corresponding application source...
xcopy "packaging\licenses\*" "dist\%APP_NAME%\licenses\" /S /I /Y >nul
if errorlevel 1 goto :failed
"%PYTHON%" packaging\create_source_archive.py
if errorlevel 1 goto :failed

echo Compiling Windows installer...
"%ISCC%" installer.iss
if errorlevel 1 goto :failed

echo.
echo Build complete: dist\Pocket-Video-Converter-Setup.exe
exit /b 0

:failed
echo Build failed. Review the output above.
exit /b 1
