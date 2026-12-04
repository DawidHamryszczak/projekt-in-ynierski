@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "START_DEMO=0"
if /i "%~1"=="--testowe" set "START_DEMO=1"
if /i "%~1"=="--demo" set "START_DEMO=1"

echo [1/3] Sprawdzanie Dockera...
set "DOCKER_EXE="
set "DOCKER_DESKTOP_EXE="
set "DOCKER_DESKTOP_LNK="

REM 1. Szukaj docker.exe w PATH (najpierw jawnie .exe, bo "where docker" zwraca najpierw skrypt bez rozszerzenia)
for /f "delims=" %%I in ('where docker.exe 2^>nul') do if not defined DOCKER_EXE set "DOCKER_EXE=%%~I"
if not defined DOCKER_EXE for /f "delims=" %%I in ('where docker 2^>nul') do if not defined DOCKER_EXE set "DOCKER_EXE=%%~I"

REM 2. Szukaj Docker Desktop.exe w standardowych folderach Windows
if exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" set "DOCKER_DESKTOP_EXE=%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
if not defined DOCKER_DESKTOP_EXE if defined ProgramW6432 if exist "%ProgramW6432%\Docker\Docker\Docker Desktop.exe" set "DOCKER_DESKTOP_EXE=%ProgramW6432%\Docker\Docker\Docker Desktop.exe"
if not defined DOCKER_DESKTOP_EXE if defined LOCALAPPDATA if exist "%LOCALAPPDATA%\Docker\Docker Desktop.exe" set "DOCKER_DESKTOP_EXE=%LOCALAPPDATA%\Docker\Docker Desktop.exe"
if not defined DOCKER_DESKTOP_EXE if defined LOCALAPPDATA if exist "%LOCALAPPDATA%\Programs\Docker\Docker\Docker Desktop.exe" set "DOCKER_DESKTOP_EXE=%LOCALAPPDATA%\Programs\Docker\Docker\Docker Desktop.exe"
if not defined DOCKER_DESKTOP_EXE if exist "C:\Program Files\Docker\Docker\Docker Desktop.exe" set "DOCKER_DESKTOP_EXE=C:\Program Files\Docker\Docker\Docker Desktop.exe"

REM 3. Szukaj Docker Desktop w rejestrze Windows (np. instalacja na innym dysku)
if defined DOCKER_DESKTOP_EXE goto after_registry
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\Docker Inc.\Docker\1.0" /v AppPath 2^>nul ^| find /i "AppPath"') do if not defined DOCKER_DESKTOP_EXE if exist "%%~B\Docker Desktop.exe" for %%P in ("%%~B\Docker Desktop.exe") do set "DOCKER_DESKTOP_EXE=%%~fP"
if defined DOCKER_DESKTOP_EXE goto after_registry
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\Docker Desktop.exe" /ve 2^>nul ^| find /i "REG_"') do if not defined DOCKER_DESKTOP_EXE if exist "%%~B" for %%P in ("%%~B") do set "DOCKER_DESKTOP_EXE=%%~fP"
if defined DOCKER_DESKTOP_EXE goto after_registry
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Docker Desktop" /v InstallLocation 2^>nul ^| find /i "InstallLocation"') do if not defined DOCKER_DESKTOP_EXE if exist "%%~B\Docker Desktop.exe" for %%P in ("%%~B\Docker Desktop.exe") do set "DOCKER_DESKTOP_EXE=%%~fP"
if defined DOCKER_DESKTOP_EXE goto after_registry
for /f "tokens=2,*" %%A in ('reg query "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Docker Desktop" /v InstallLocation 2^>nul ^| find /i "InstallLocation"') do if not defined DOCKER_DESKTOP_EXE if exist "%%~B\Docker Desktop.exe" for %%P in ("%%~B\Docker Desktop.exe") do set "DOCKER_DESKTOP_EXE=%%~fP"
:after_registry

REM 4. Jesli znaleziono docker.exe, wyprowadz sciezke Docker Desktop.exe wzgledem niego
if not defined DOCKER_DESKTOP_EXE if defined DOCKER_EXE for %%D in ("%DOCKER_EXE%") do if exist "%%~dpD..\..\Docker Desktop.exe" for %%P in ("%%~dpD..\..\Docker Desktop.exe") do set "DOCKER_DESKTOP_EXE=%%~fP"

REM 5. Szukaj skrotu w Menu Start jako zapasowej metody
if not defined DOCKER_DESKTOP_EXE if defined ProgramData if exist "%ProgramData%\Microsoft\Windows\Start Menu\Programs\Docker Desktop.lnk" set "DOCKER_DESKTOP_LNK=%ProgramData%\Microsoft\Windows\Start Menu\Programs\Docker Desktop.lnk"
if not defined DOCKER_DESKTOP_EXE if not defined DOCKER_DESKTOP_LNK if defined APPDATA if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Docker Desktop.lnk" set "DOCKER_DESKTOP_LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Docker Desktop.lnk"

REM 6. Jesli nie bylo docker.exe w PATH, sproboj znalezc go obok Docker Desktop.exe
if defined DOCKER_EXE goto check_docker_running
if defined DOCKER_DESKTOP_EXE for %%D in ("%DOCKER_DESKTOP_EXE%") do if exist "%%~dpDresources\bin\docker.exe" set "DOCKER_EXE=%%~dpDresources\bin\docker.exe"
if not defined DOCKER_EXE if exist "%ProgramFiles%\Docker\Docker\resources\bin\docker.exe" set "DOCKER_EXE=%ProgramFiles%\Docker\Docker\resources\bin\docker.exe"
if not defined DOCKER_EXE if defined ProgramW6432 if exist "%ProgramW6432%\Docker\Docker\resources\bin\docker.exe" set "DOCKER_EXE=%ProgramW6432%\Docker\Docker\resources\bin\docker.exe"
if defined DOCKER_EXE for %%D in ("%DOCKER_EXE%") do set "PATH=%%~dpD;%PATH%"

:check_docker_running
if not defined DOCKER_EXE (
    echo [OSTRZEZENIE] Nie znaleziono polecenia "docker". Skanowanie na zywo nie bedzie dostepne.
    goto start_app
)

"%DOCKER_EXE%" info >nul 2>&1
if not errorlevel 1 goto docker_ready

tasklist /FI "IMAGENAME eq Docker Desktop.exe" /NH 2>nul | find /i "Docker Desktop.exe" >nul
if not errorlevel 1 (
    echo Docker Desktop juz jest uruchomiony - wybudzam silnik i czekam na gotowosc...
    start "" /B "%DOCKER_EXE%" desktop start >nul 2>&1
    goto wait_docker_init
)

if not defined DOCKER_DESKTOP_EXE goto try_start_lnk
echo Uruchamianie Docker Desktop...
start "" "%DOCKER_DESKTOP_EXE%" >nul 2>&1
if errorlevel 1 powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '%DOCKER_DESKTOP_EXE%'" >nul 2>&1
start "" /B "%DOCKER_EXE%" desktop start >nul 2>&1
goto wait_docker_init

:try_start_lnk
if not defined DOCKER_DESKTOP_LNK goto try_start_cli
echo Uruchamianie Docker Desktop ze skrotu Menu Start...
start "" "%DOCKER_DESKTOP_LNK%" >nul 2>&1
start "" /B "%DOCKER_EXE%" desktop start >nul 2>&1
goto wait_docker_init

:try_start_cli
echo Proba uruchomienia przez "docker desktop start"...
start "" /B "%DOCKER_EXE%" desktop start >nul 2>&1

:wait_docker_init
echo Oczekiwanie na uruchomienie silnika Docker (do 120 s)...
set /a tries=0
:wait_docker
timeout /t 2 /nobreak >nul
"%DOCKER_EXE%" info >nul 2>&1
if not errorlevel 1 goto docker_ready
set /a tries+=1
if %tries% equ 5 start "" /B "%DOCKER_EXE%" desktop start >nul 2>&1
if %tries% equ 15 echo ...wciaz uruchamiam Docker Desktop (30 s)...
if %tries% equ 20 start "" /B "%DOCKER_EXE%" desktop start >nul 2>&1
if %tries% equ 30 echo ...wciaz uruchamiam Docker Desktop (60 s)...
if %tries% equ 45 echo ...wciaz uruchamiam Docker Desktop (90 s)...
if %tries% lss 60 goto wait_docker

echo [OSTRZEZENIE] Docker nie uruchomil sie w ciagu 120 s. Kontynuuje uruchomienie panelu...
goto start_app

:docker_ready
echo [2/3] Sprawdzanie obrazu silnika skanujacego...
"%DOCKER_EXE%" image inspect ghcr.io/zaproxy/zaproxy:stable >nul 2>&1
if errorlevel 1 (
    echo Pobieranie obrazu silnika skanujacego...
    "%DOCKER_EXE%" pull ghcr.io/zaproxy/zaproxy:stable
) else (
    echo Obraz silnika skanujacego jest gotowy.
)

if "%START_DEMO%"=="0" if exist "docker-compose.yml" (
    "%DOCKER_EXE%" image inspect bkimminich/juice-shop:latest >nul 2>&1 && "%DOCKER_EXE%" image inspect ghcr.io/digininja/dvwa:latest >nul 2>&1 && "%DOCKER_EXE%" image inspect webgoat/webgoat:latest >nul 2>&1 && "%DOCKER_EXE%" image inspect raesene/bwapp:latest >nul 2>&1
    if not errorlevel 1 (
        echo Aplikacje testowe sa juz pobrane.
        goto start_app
    )
    choice /c TN /n /t 20 /d N /m "Czy pobrac/uruchomic tez testowe aplikacje (Juice Shop, DVWA, WebGoat, bWAPP)? [T/N - domyslnie N za 20s]: "
    if errorlevel 2 goto start_app
    set "START_DEMO=1"
)

if "%START_DEMO%"=="1" if exist "docker-compose.yml" (
    echo Uruchamianie dodatkowych aplikacji testowych ^(docker compose up -d^)...
    "%DOCKER_EXE%" compose up -d
)

:start_app
echo [3/3] Uruchamianie panelu aplikacji...
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run.py
    goto end_script
)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 run.py
    goto end_script
)
python run.py

:end_script
if errorlevel 1 pause
