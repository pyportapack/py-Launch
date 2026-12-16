@echo off
rem ---------------------------------------------------------------------------
rem  py-Launch - compilazione in un unico .exe (bytecoded, PyInstaller)
rem
rem  Uso:
rem    build.bat                      icona predefinita  icon\default.ico
rem    build.bat NomeIcona            icona alternativa  alternative-icons\NomeIcona.ico
rem    build.bat NomeIcona NomeExe    come sopra, ed exe chiamato NomeExe.exe
rem    build.bat "" NomeExe           icona predefinita, exe chiamato NomeExe.exe
rem
rem  Esempi:
rem    build.bat pen py-Firefox       ->  py-Firefox.exe con alternative-icons\pen.ico
rem
rem  Requisiti: Windows 10 o 11 a 64 bit e Python 3.14 a 64 bit (launcher "py"
rem  di python.org). L'exe prodotto e' a 64 bit e funziona solo su Windows
rem  10 e 11 a 64 bit.
rem
rem  L'exe va in py-Launch\ della cartella del progetto, fuori dal repository
rem  (N:\py-PortaPack Project o la variabile PYPORTAPACK_PROJECT), se esiste;
rem  altrimenti in dist\ del repository.
rem ---------------------------------------------------------------------------
setlocal EnableExtensions
cd /d "%~dp0"

set "ICON=%CD%\icon\default.ico"
if not "%~1"=="" set "ICON=%CD%\alternative-icons\%~n1.ico"
if not exist "%ICON%" (
    echo [ERRORE] Icona non trovata: "%ICON%"
    echo Icone disponibili in alternative-icons:
    dir /b "%CD%\alternative-icons\*.ico" 2>nul
    exit /b 1
)

set "EXENAME=py-Launch"
if not "%~2"=="" set "EXENAME=%~n2"

set "PY=py -3.14"
rem PY_BUILD_PYTHON: interprete alternativo (es. "python" nella GitHub Action)
if defined PY_BUILD_PYTHON set "PY=%PY_BUILD_PYTHON%"
%PY% -c "import sys" >nul 2>&1 || (
    echo [ERRORE] Python 3.14 non trovato ^(serve il launcher "py" di python.org^).
    exit /b 1
)
for /f "delims=" %%A in ('%PY% -c "import struct;print(struct.calcsize('P')*8)"') do set "BITS=%%A"
if not "%BITS%"=="64" (
    echo [ERRORE] Serve Python 3.14 a 64 bit: py-Launch non supporta i 32 bit.
    exit /b 1
)
echo Python: %PY%  ^(64 bit^)

set "PROJECT=N:\py-PortaPack Project"
if defined PYPORTAPACK_PROJECT set "PROJECT=%PYPORTAPACK_PROJECT%"
set "OUT=%CD%\dist"
if exist "%PROJECT%\" set "OUT=%PROJECT%\py-Launch"

set "VENV=.venv-build"
if not exist "%VENV%\Scripts\python.exe" (
    %PY% -m venv "%VENV%" || exit /b 1
)
"%VENV%\Scripts\python.exe" -m pip install --quiet --upgrade pip
"%VENV%\Scripts\python.exe" -m pip install --quiet -r requirements-build.txt || exit /b 1

echo.
echo Test...
"%VENV%\Scripts\python.exe" -m unittest discover -s tests -q || (
    echo [ERRORE] Test falliti: compilazione annullata.
    exit /b 1
)

echo.
echo Compilazione di %EXENAME%.exe con icona "%ICON%"...
"%VENV%\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --noupx ^
    --name "%EXENAME%" --icon "%ICON%" --version-file "%CD%\version_info.txt" ^
    --distpath "%OUT%" --workpath "%CD%\build" --specpath "%CD%\build" ^
    pylaunch.py || exit /b 1

echo.
echo Fatto: "%OUT%\%EXENAME%.exe"
endlocal
