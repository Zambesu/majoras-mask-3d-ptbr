@echo off
rem Abre o instalador grafico da traducao (de dois cliques neste arquivo).
cd /d "%~dp0"

if not exist instalador.py (
    echo.
    echo  Extraia todos os arquivos do ZIP antes de abrir o instalador.
    echo.
    pause
    exit /b 1
)

py -3 -c "import sys, tkinter; sys.exit(sys.version_info < (3, 8))" >nul 2>&1 && (
    start "" pyw -3 instalador.py
    exit /b 0
)
python -c "import sys, tkinter; sys.exit(sys.version_info < (3, 8))" >nul 2>&1 && (
    start "" pythonw instalador.py
    exit /b 0
)

echo.
echo  Nao encontrei o Python neste computador.
echo.
echo   1. Baixe em https://www.python.org/downloads/
echo   2. Na instalacao, marque a opcao "Add python.exe to PATH".
echo   3. De dois cliques neste arquivo de novo.
echo.
pause
