@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    python -m venv .venv
)

call ".venv\Scripts\activate.bat"

if exist "vendor\wheels" (
    dir /b "vendor\wheels\*.whl" >nul 2>nul
    if not errorlevel 1 (
        echo Instalando dependencias desde vendor\wheels sin internet...
        python -m pip install --no-index --find-links=vendor\wheels -r requirements.txt
    ) else (
        echo No hay wheels locales. Instalando dependencias desde internet...
        python -m pip install --upgrade pip
        python -m pip install -r requirements.txt
    )
) else (
    echo No existe vendor\wheels. Instalando dependencias desde internet...
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
)

streamlit run app.py

endlocal
