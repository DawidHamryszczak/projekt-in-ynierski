@echo off
setlocal
cd /d "%~dp0"

set "START_DEMO=0"
if /i "%~1"=="--testowe" set "START_DEMO=1"
if /i "%~1"=="--demo" set "START_DEMO=1"

echo [1/3] Sprawdzanie Dockera...
set "DOCKER_EXE=docker"
where docker >nul 2>&1
if errorlevel 1 (
    if exist "%ProgramFiles%\Docker\Docker\resources\bin\docker.exe" (
        set "PATH=%ProgramFiles%\Docker\Docker\resources\bin;%PATH%"
    ) else (
        echo [OSTRZEZENIE] Nie znaleziono polecenia "docker". Skanowanie na zywo nie bedzie dostepne.
        goto start_app
    )
)

"%DOCKER_EXE%" info >nul 2>&1
if not errorlevel 1 goto docker_ready

if exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" (
    echo Uruchamianie Docker Desktop...
    start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
) else (
    echo [OSTRZEZENIE] Docker nie dziala i nie znaleziono Docker Desktop.
    goto start_app
)

echo Oczekiwanie na uruchomienie silnika Docker...
set /a tries=0
:wait_docker
timeout /t 2 /nobreak >nul
"%DOCKER_EXE%" info >nul 2>&1
if not errorlevel 1 goto docker_ready
set /a tries+=1
if %tries% lss 30 goto wait_docker

echo [OSTRZEZENIE] Docker nie uruchomil sie w oczekiwanym czasie. Kontynuuje uruchomienie panelu...
goto start_app

:docker_ready
echo [2/3] Sprawdzanie obrazu silnika skanujacego OWASP ZAP...
"%DOCKER_EXE%" image inspect ghcr.io/zaproxy/zaproxy:stable >nul 2>&1
if errorlevel 1 (
    echo Pobieranie obrazu silnika skanujacego OWASP ZAP ^(ghcr.io/zaproxy/zaproxy:stable^)...
    "%DOCKER_EXE%" pull ghcr.io/zaproxy/zaproxy:stable
) else (
    echo Obraz silnika skanujacego OWASP ZAP jest gotowy.
)

if "%START_DEMO%"=="0" (
    if exist "docker-compose.yml" (
        choice /c TN /n /t 20 /d N /m "Czy pobrac/uruchomic tez testowe aplikacje (Juice Shop, DVWA, WebGoat, bWAPP)? [T/N - domyslnie N za 20s]: "
        if errorlevel 2 goto start_app
        set "START_DEMO=1"
    )
)

if "%START_DEMO%"=="1" (
    if exist "docker-compose.yml" (
        echo Uruchamianie dodatkowych aplikacji testowych ^(docker compose up -d^)...
        "%DOCKER_EXE%" compose up -d
    )
)

:start_app
echo [3/3] Uruchamianie panelu aplikacji...
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run.py
) else (
    where py >nul 2>&1
    if %errorlevel%==0 (
        py -3 run.py
    ) else (
        python run.py
    )
)
if errorlevel 1 pause
