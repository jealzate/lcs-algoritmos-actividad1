@echo off
REM Script para preparar el entorno virtual (.venv) y ejecutar la Actividad 1 con un unico comando en Windows

IF NOT EXIST ".venv\Scripts\python.exe" (
    echo -^> Creando entorno virtual en .venv...
    python -m venv .venv
)

IF EXIST ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe -c "import matplotlib" >nul 2>&1
    IF ERRORLEVEL 1 (
        echo -^> Instalando dependencias desde requirements.txt en .venv...
        .venv\Scripts\python.exe -m pip install -r requirements.txt
    )
    .venv\Scripts\python.exe main.py
) ELSE (
    python main.py
)
